"""Summarize and validate the four-method guided/random experiment."""

import argparse
import csv
import random
import statistics
from collections import Counter, defaultdict
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("directory", type=Path)
args = parser.parse_args()


def load(name):
    with (args.directory / name).open(newline="", encoding="utf-8") as source:
        return list(csv.DictReader(source))


runs = load("runs.csv")
executions = load("executions.csv")
oracle = load("oracle.csv")
methods = {
    "varOutOfBounds",
    "getElement",
    "getElementAtInputIndex",
    "getElementAtDoubledIndex",
}
guided_candidates = {
    "varOutOfBounds": [-2, -1, 1, 2],
    "getElement": [-2, -1, 3, 4],
    "getElementAtInputIndex": [-1, 0, 4, 5],
    "getElementAtDoubledIndex": [-1, 0, 1, 2],
}
assert len(oracle) == 84
oracle_by_input = {(row["method"], int(row["input"])): row for row in oracle}
assert len(oracle_by_input) == 84
assert all(row["java_outcome"] == row["interpreter_outcome"] for row in oracle)
assert len(runs) == 240
assert {(row["method"], row["strategy"], int(row["seed"])) for row in runs} == {
    (method, strategy, seed)
    for method in methods
    for strategy in ("guided", "random")
    for seed in range(30)
}
by_run = defaultdict(list)
for row in executions:
    by_run[(row["method"], row["strategy"], int(row["seed"]))].append(row)

for run in runs:
    method, strategy, seed = run["method"], run["strategy"], int(run["seed"])
    rows = by_run[(method, strategy, seed)]
    assert len(rows) == int(run["tests_run"]) <= 4
    assert [int(row["ordinal"]) for row in rows] == list(range(1, len(rows) + 1))
    assert all(-10 <= int(row["input"]) <= 10 for row in rows)
    assert all(
        row["outcome"] == oracle_by_input[(method, int(row["input"]))]["java_outcome"]
        for row in rows
    )
    assert all(
        row["arguments"] == oracle_by_input[(method, int(row["input"]))]["arguments"]
        for row in rows
    )
    assert all(row["target_reached"] == "True" for row in rows)
    assert all(row["confirmed_error"] == "False" for row in rows[:-1])
    hit = bool(rows and rows[-1]["confirmed_error"] == "True")
    assert hit == (run["found_error"] == "True")
    assert run["first_error_test"] == (str(len(rows)) if hit else "")
    if strategy == "random":
        sample = random.Random(seed).sample(range(-10, 11), 4)
        assert [int(row["input"]) for row in rows] == sample[: len(rows)]
    else:
        assert [int(row["input"]) for row in rows] == guided_candidates[method][
            : len(rows)
        ]
        assert int(run["candidate_count"]) == len(guided_candidates[method])
    assert int(run["run_order"]) == (
        1 if (seed % 2 == 0) == (strategy == "guided") else 2
    )

print(
    f"Validated {len(oracle)} Java/interpreter cases, {len(runs)} campaigns, {len(executions)} executions."
)
print(
    "Median times include method loading, preparation and execution; times are in-process wall milliseconds."
)
for method in sorted(methods):
    for strategy in ("guided", "random"):
        selected = [
            row
            for row in runs
            if row["method"] == method and row["strategy"] == strategy
        ]
        hits = sum(row["found_error"] == "True" for row in selected)
        counts = Counter(int(row["tests_run"]) for row in selected)
        median_tests = statistics.median(int(row["tests_run"]) for row in selected)
        median_ms = (
            statistics.median(int(row["total_ns"]) for row in selected) / 1_000_000
        )
        print(
            f"{method} {strategy}: found={hits}/30, median tests={median_tests:g}, "
            f"test counts={dict(sorted(counts.items()))}, median time={median_ms:.3f} ms"
        )
