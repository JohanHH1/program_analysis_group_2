"""Run the real CLI and count recorded findings and boundary-test outcomes."""

import argparse
import ast
import csv
import os
import re
import subprocess
import sys
from pathlib import Path

CASES = (
    ("offset", "varOutOfBounds:(I)I", ()),
    ("direct", "getElementAtInputIndex:(I)I", ()),
    ("multiplied", "getElementAtDoubledIndex:(I)I", ()),
    ("known-length", "getElement:([II)I", ("--array-length", "5")),
    ("unknown-length", "getElement:([II)I", ()),
    ("guarded-unsafe", "unsafeExample:(I)I", ()),
    ("constant-write", "arrayOutOfBounds:()V", ()),
    ("guarded-safe", "safeExample:(I)I", ()),
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    executable = Path(sys.executable).with_name("static-analysis")
    rows = []
    for name, method, options in CASES:
        command = [str(executable), *options, "jpamb.cases.Arrays." + method]
        proc = subprocess.run(
            command, capture_output=True, text=True, timeout=20,
            env={**os.environ, "JPAMB_DOMAIN": "list", "PYTHONDONTWRITEBYTECODE": "1"},
            check=True,
        )
        (args.output / f"{name}.stdout").write_text(proc.stdout)
        (args.output / f"{name}.stderr").write_text(proc.stderr)
        sections = re.split(r"(?=^Possible array-(?:read|write) bounds error at )", proc.stderr, flags=re.M)[1:]
        test_lines = re.findall(r"^Boundary test input=.*$", proc.stderr, re.M)
        generated = 0
        candidates = 0
        for section in sections:
            matches = re.findall(r"^Candidate boundary inputs: (\[.*\])$", section, re.M)
            unavailable = re.findall(r"^Boundary tests unavailable:.*$", section, re.M)
            if len(matches) + len(unavailable) != 1:
                raise ValueError(f"{name}: unexpected candidate status")
            if matches:
                values = ast.literal_eval(matches[0])
                generated += bool(values)
                candidates += len(values)
        if candidates != len(test_lines):
            raise ValueError(f"{name}: {candidates} candidates but {len(test_lines)} test results")
        if any("reached access=" not in line or "confirmed bounds error=" not in line for line in test_lines):
            raise ValueError(f"{name}: unexpected test output")
        rows.append({"case": name, "findings": len(sections),
                     "findings_with_candidates": generated, "candidates": candidates,
                     "tests_reached": sum("reached access=True" in line for line in test_lines),
                     "tests_confirmed": sum("confirmed bounds error=True" in line for line in test_lines)})
    with (args.output / "funnel.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    print((args.output / "funnel.csv").read_text(), end="")
    print("totals: " + ", ".join(f"{key}={sum(row[key] for row in rows)}" for key in list(rows[0])[1:]))


if __name__ == "__main__":
    main()
