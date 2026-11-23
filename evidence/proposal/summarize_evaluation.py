"""Summarize the saved concrete-case and paired campaign evidence."""

import csv
import statistics
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent / "results"

with (ROOT / "main-60818/bounds-case-evaluation.csv").open(newline="") as source:
    cases = list(csv.DictReader(source))
print("Selected concrete-input classifications (33 per domain)")
for domain in ("sign", "interval", "sign+interval", "sign+interval+list"):
    rows = [row for row in cases if row["domain"] == domain]
    assert len(rows) == 33
    counts = Counter(row["bounds_classification"] for row in rows)
    print(domain, dict(sorted(counts.items())))

with (ROOT / "guided-vs-random/runs.csv").open(newline="") as source:
    runs = list(csv.DictReader(source))
print("\nPaired campaigns: 30 seeds per method; differences are guided minus random")
for method in sorted({row["method"] for row in runs}):
    selected = [row for row in runs if row["method"] == method]
    paired = {(int(row["seed"]), row["strategy"]): row for row in selected}
    assert len(selected) == len(paired) == 60
    assert set(paired) == {(seed, strategy) for seed in range(30) for strategy in ("guided", "random")}
    test_diffs, time_diffs = [], []
    for seed in range(30):
        guided, random = paired[seed, "guided"], paired[seed, "random"]
        assert guided["found_error"] == random["found_error"] == "True"
        test_diffs.append(int(guided["tests_run"]) - int(random["tests_run"]))
        time_diffs.append((int(guided["total_ns"]) - int(random["total_ns"])) / 1e6)
    print(f"{method}: tests guided fewer/tie/more="
          f"{sum(v < 0 for v in test_diffs)}/{sum(v == 0 for v in test_diffs)}/{sum(v > 0 for v in test_diffs)}, "
          f"mean paired test difference={statistics.mean(test_diffs):.3f}; "
          f"median paired time difference={statistics.median(time_diffs):.3f} ms, "
          f"guided faster/tie/slower={sum(v < 0 for v in time_diffs)}/"
          f"{sum(v == 0 for v in time_diffs)}/{sum(v > 0 for v in time_diffs)}")
