"""Run representative analyzer loop cases under a per-run time limit."""

import argparse
import csv
import json
import os
import subprocess
import time
from pathlib import Path

DOMAINS = (
    "sign",
    "interval",
    "list-only",
    "sign+interval",
    "sign+list",
    "interval+list",
    "sign+interval+list",
)
METHODS = (
    "jpamb.cases.Loops.forever:()V",
    "jpamb.cases.Loops.neverAsserts:()V",
    "jpamb.cases.Loops.neverDivides:()I",
    "jpamb.cases.Loops.terminates:()V",
    "jpamb.cases.Dependent.divisionLoop:(I)V",
    "jpamb.cases.Arrays.arraySumIsLarge:([I)V",
    "jpamb.cases.Arrays.binarySearch:(I)V",
    "jpamb.cases.Calls.allPrimesArePositive:(I)V",
)
TIMEOUT = 10


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    rows = []
    for domain in DOMAINS:
        for method in METHODS:
            stem = f"{domain}-{method.split('.')[-1].split(':')[0]}"
            start = time.perf_counter()
            try:
                completed = subprocess.run(
                    ["static-analysis", method],
                    env={
                        **os.environ,
                        "JPAMB_DOMAIN": domain,
                        "PYTHONDONTWRITEBYTECODE": "1",
                    },
                    capture_output=True,
                    text=True,
                    timeout=TIMEOUT,
                    check=False,
                )
            except subprocess.TimeoutExpired as error:
                status = "timeout"
                stdout = (
                    error.stdout.decode()
                    if isinstance(error.stdout, bytes)
                    else error.stdout or ""
                )
                stderr = (
                    error.stderr.decode()
                    if isinstance(error.stderr, bytes)
                    else error.stderr or ""
                )
            else:
                status = (
                    "completed"
                    if completed.returncode == 0
                    else f"exit {completed.returncode}"
                )
                stdout, stderr = completed.stdout, completed.stderr
            elapsed = time.perf_counter() - start
            (args.output / f"{stem}.stdout").write_text(stdout)
            (args.output / f"{stem}.stderr").write_text(stderr)
            rows.append(
                {
                    "domain": domain,
                    "method": method,
                    "status": status,
                    "elapsed_seconds": f"{elapsed:.6f}",
                }
            )
            print(f"{domain} {method}: {status} ({elapsed:.3f}s)", flush=True)
    with (args.output / "results.csv").open(
        "w", newline="", encoding="utf-8"
    ) as output:
        writer = csv.DictWriter(output, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    (args.output / "metadata.json").write_text(
        json.dumps(
            {
                "domains": DOMAINS,
                "methods": METHODS,
                "timeout_seconds": TIMEOUT,
                "interpretation": "A completed analysis does not prove the analyzed Java program terminates.",
            },
            indent=2,
        )
        + "\n"
    )
    print(f"Finished {len(rows)} analyzer runs.")


if __name__ == "__main__":
    main()
