"""Evaluate guarded array methods against finite Java executions."""

import argparse
import csv
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
IMAGE = "ghcr.io/kalhauge/jvm2json@sha256:86c333ed74caf4459a17b05cd03b7b32f3bd5814b7826aa0da7f9a260562b377"
METHODS = {
    "guardedBoth": "safe",
    "guardedEarlyReturn": "safe",
    "guardedOffset": "safe",
    "inclusiveUpper": "unsafe",
    "lowerBoundOnly": "unsafe",
    "upperBoundOnly": "unsafe",
}
DOMAINS = ("sign", "interval", "sign+interval", "sign+interval+list")
TIMEOUT = 10


def run(command, **kwargs):
    return subprocess.run(command, capture_output=True, text=True, check=True, **kwargs)


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    fixture = ROOT / "evidence/proposal/fixtures/GuardCases.java"
    pythonpath = os.pathsep.join(
        str(ROOT / path)
        for path in ("solutions/static/src", "solutions/syntactic/src", "src")
    )
    env = {**os.environ, "PYTHONPATH": pythonpath, "PYTHONDONTWRITEBYTECODE": "1"}

    with tempfile.TemporaryDirectory(prefix="jpamb-guard-evaluation-") as tmp:
        workdir = Path(tmp)
        (workdir / "cases/guardcheck").mkdir(parents=True)
        (workdir / "cases/guardcheck/GuardCases.java").write_text(fixture.read_text())
        (workdir / "target/classes").mkdir(parents=True)
        (workdir / "target/decompiled/guardcheck").mkdir(parents=True)
        base = [
            "docker",
            "run",
            "--rm",
            "-i",
            "--user",
            f"{os.getuid()}:{os.getgid()}",
            "-v",
            f"{workdir}:/workspace",
            "-w",
            "/workspace",
            IMAGE,
        ]
        build = run(
            base
            + [
                "sh",
                "-c",
                "javac -g -d target/classes cases/guardcheck/GuardCases.java && jvm2json -s target/classes/guardcheck/GuardCases.class > target/decompiled/guardcheck/GuardCases.json",
            ],
            timeout=60,
        )
        (output / "build.stderr").write_text(build.stderr)

        cases = [(method, value) for method in METHODS for value in range(-10, 11)]
        lines = "".join(f"{method}|{value}\n" for method, value in cases)
        shell = r"""while IFS='|' read -r method value; do
            java -cp target/classes guardcheck.GuardCases "$method" "$value" || exit 1
        done"""
        oracle = run(base + ["sh", "-c", shell], input=lines, timeout=120)
        outcomes = oracle.stdout.splitlines()
        if len(outcomes) != len(cases) or any(
            x not in {"ok", "out of bounds"} for x in outcomes
        ):
            raise RuntimeError(
                f"Unexpected Java oracle output: {len(outcomes)} results"
            )
        concrete = [
            {"method": method, "input": value, "java_outcome": result}
            for (method, value), result in zip(cases, outcomes)
        ]
        write_csv(output / "java-oracle.csv", concrete)

        rows = []
        for method, label in METHODS.items():
            observed = {r["java_outcome"] for r in concrete if r["method"] == method}
            if (label == "safe" and observed != {"ok"}) or (
                label == "unsafe" and "out of bounds" not in observed
            ):
                raise AssertionError(
                    f"Unexpected oracle behavior for {method}: {observed}"
                )
            methodid = f"guardcheck.GuardCases.{method}:(I)I"
            variants = [("syntactic", "syntactic_treesitterB", "main", None)] + [
                (name, "static", "analyse", name) for name in DOMAINS
            ]
            for name, module, func, domain in variants:
                started = time.perf_counter()
                try:
                    completed = subprocess.run(
                        [
                            sys.executable,
                            "-c",
                            f"from {module} import {func}; {func}()",
                            methodid,
                        ],
                        cwd=workdir,
                        env={**env, **({"JPAMB_DOMAIN": domain} if domain else {})},
                        capture_output=True,
                        text=True,
                        timeout=TIMEOUT,
                        check=False,
                    )
                except subprocess.TimeoutExpired:
                    status, prediction, stdout, stderr = "timeout", "", "", ""
                else:
                    stdout, stderr = completed.stdout, completed.stderr
                    status = (
                        "ok"
                        if completed.returncode == 0
                        else f"exit {completed.returncode}"
                    )
                    predictions = [
                        line.split(";", 1)[1]
                        for line in stdout.splitlines()
                        if line.startswith("out of bounds;")
                    ]
                    prediction = predictions[0] if len(predictions) == 1 else ""
                    if status == "ok" and prediction not in {
                        "maybe",
                        "found",
                        "not-found",
                        "no",
                    }:
                        status = "invalid output"
                (output / f"{method}-{name}.stdout").write_text(stdout)
                (output / f"{method}-{name}.stderr").write_text(stderr)
                result = "unavailable"
                if status == "ok":
                    warning = prediction in {"maybe", "found"}
                    result = {
                        ("safe", True): "warning on safe method",
                        ("safe", False): "no warning on safe method",
                        ("unsafe", True): "warning on unsafe method",
                        ("unsafe", False): "missed unsafe method",
                    }[(label, warning)]
                rows.append(
                    {
                        "method": method,
                        "scope_label": label,
                        "concrete_outcomes": " | ".join(sorted(observed)),
                        "analysis": name,
                        "status": status,
                        "prediction": prediction,
                        "classification": result,
                        "elapsed_seconds": f"{time.perf_counter() - started:.6f}",
                    }
                )
        write_csv(output / "analysis.csv", rows)
        loop_rows = []
        loop_method = "guardcheck.GuardCases.lengthGrowth:()V"
        for domain in (
            "sign",
            "interval",
            "list-only",
            "sign+interval",
            "sign+list",
            "interval+list",
            "sign+interval+list",
        ):
            started = time.perf_counter()
            try:
                completed = subprocess.run(
                    [
                        sys.executable,
                        "-c",
                        "from static import analyse; analyse()",
                        loop_method,
                    ],
                    cwd=workdir,
                    env={**env, "JPAMB_DOMAIN": domain},
                    stdout=subprocess.PIPE,
                    stderr=subprocess.DEVNULL,
                    text=True,
                    timeout=5,
                    check=False,
                )
            except subprocess.TimeoutExpired:
                status, stdout = "timeout", ""
            else:
                status = (
                    "completed"
                    if completed.returncode == 0
                    else f"exit {completed.returncode}"
                )
                stdout = completed.stdout
            (output / f"lengthGrowth-{domain}.stdout").write_text(stdout)
            loop_rows.append(
                {
                    "domain": domain,
                    "method": loop_method,
                    "status": status,
                    "elapsed_seconds": f"{time.perf_counter() - started:.6f}",
                }
            )
            print(f"lengthGrowth {domain}: {status}", flush=True)
        write_csv(output / "length-growth.csv", loop_rows)
        (output / "metadata.json").write_text(
            json.dumps(
                {
                    "fixture": str(fixture.relative_to(ROOT)),
                    "java_image": IMAGE,
                    "input_range": [-10, 10],
                    "concrete_executions": len(concrete),
                    "analyzer_timeout_seconds": TIMEOUT,
                    "analyses": list(DOMAINS) + ["syntactic"],
                    "scope": "six static methods, one integer input, locally allocated length-five integer array; plus a separate length-growth loop",
                    "working_tree_revision": run(
                        ["git", "rev-parse", "HEAD"], cwd=ROOT
                    ).stdout.strip(),
                },
                indent=2,
            )
            + "\n"
        )
        for row in rows:
            print(
                f"{row['method']} {row['analysis']}: {row['status']} {row['prediction']} - {row['classification']}"
            )
        print(
            f"Verified {len(concrete)} Java executions and {len(rows)} analyzer runs."
        )


if __name__ == "__main__":
    main()
