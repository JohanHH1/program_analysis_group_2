"""Summarize per-input array bounds evaluation results."""

import csv
import sys
from collections import Counter
from pathlib import Path

if len(sys.argv) > 2:
    raise SystemExit("Usage: python summarize_bounds_cases.py [results.csv]")
path = Path(
    sys.argv[1]
    if len(sys.argv) == 2
    else "evidence/proposal/results/bounds-case-evaluation.csv"
)
with path.open(newline="") as source:
    rows = list(csv.DictReader(source))
categories = (
    "correct detection",
    "false alarm",
    "missed error",
    "correct no-warning",
    "timeout",
)
print(f"Concrete cases: {len(rows) // 4}, evaluated across four domains")
for domain in ("sign", "interval", "sign+interval", "sign+interval+list"):
    counts = Counter(
        row["bounds_classification"] for row in rows if row["domain"] == domain
    )
    print(
        f"{domain}: "
        + ", ".join(f"{category}={counts[category]}" for category in categories)
    )
    for row in rows:
        if row["domain"] == domain and (
            row["bounds_classification"] == "timeout"
            or row["bounds_classification"].startswith("error")
        ):
            print(f"  {row['method']} {row['input']}: {row['bounds_classification']}")
    unexpected = set(counts) - set(categories)
    if unexpected:
        raise SystemExit(f"Unexpected results for {domain}: {sorted(unexpected)}")
