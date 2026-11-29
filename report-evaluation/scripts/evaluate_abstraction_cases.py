#!/usr/bin/env python3
"""Compare static array-bounds warnings on selected JPAMB methods."""
import csv
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOMAINS = ("sign", "interval", "list-only", "sign+list", "sign+interval", "interval+list", "sign+interval+list")
# Method-level reference labels: whether any input can cause an out-of-bounds error.
# Labels use the benchmark annotations plus manual review of the simple loops.
CASES = {
    "safeExample:(I)I": False,
    "unsafeExample:(I)I": True,
    "varOutOfBounds:(I)I": True,
    "getElementAtInputIndex:(I)I": True,
    "getElementAtDoubledIndex:(I)I": True,
    "safeIndexFromArray:(I)I": False,
    "unsafeIndexFromArray:(I)I": True,
    "arrayInBounds:()V": False,
    "arrayContent:()V": False,
    "arrayContentAboveMinus13:()V": False,
    "binarySearch:(I)V": False,
    "arraySumIsLarge:([I)V": False,
    "arrayOutOfBounds:()V": True,
    "arraySometimesNull:(I)V": True,
    "arraySpellsHello:([C)V": True,
    "getElement:([II)I": True,
}


def predict(domain, method):
    env = {**os.environ, "JPAMB_DOMAIN": domain}
    command = [sys.executable, "-c", "from static import analyse; analyse()",
               "--no-boundary-tests", f"jpamb.cases.Arrays.{method}"]
    try:
        result = subprocess.run(command, cwd=ROOT, env=env, capture_output=True,
                                text=True, timeout=10)
    except subprocess.TimeoutExpired:
        return "timeout"
    if result.returncode:
        return "failed"
    return next((line.split(";", 1)[1] for line in result.stdout.splitlines()
                 if line.startswith("out of bounds;")), "missing")


def main():
    rows = []
    for domain in DOMAINS:
        for method, unsafe in CASES.items():
            rows.append({"domain": domain, "method": method,
                         "known_error": unsafe, "prediction": predict(domain, method)})
        group = [row for row in rows if row["domain"] == domain]
        warned = lambda r: r["prediction"] in {"maybe", "confirmed", "yes"}
        failures = sum(r["prediction"] not in {"no", "maybe", "confirmed", "yes"} for r in group)
        print(f"{domain}: unsafe warned={sum(r['known_error'] and warned(r) for r in group)}, "
              f"safe warned={sum(not r['known_error'] and warned(r) for r in group)}, "
              f"no result={failures}", flush=True)
    path = ROOT / "report-evaluation/results/abstraction-comparison.csv"
    path.parent.mkdir(exist_ok=True)
    with path.open("w", newline="") as fp:
        writer = csv.DictWriter(fp, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Saved {path}")


if __name__ == "__main__":
    main()
