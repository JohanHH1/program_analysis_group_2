"""Compare saved method-level predictions and simple warning combinations."""

import csv
from collections import Counter
from pathlib import Path


def warning(value):
    if value in {"maybe", "found"}:
        return True
    if value in {"no", "not-found"}:
        return False
    raise ValueError(f"Unexpected or incomplete prediction: {value}")


def evaluate(label, rows):
    totals = Counter()
    print(f"\n{label}: {len(rows)} methods")
    print("method,expected_scope,syntactic,sign+interval,union,intersection")
    for method, expected, syn, abstract in rows:
        combined = {"syntactic": syn, "abstract": abstract,
                    "union": syn or abstract, "intersection": syn and abstract}
        for name, value in combined.items():
            totals[name, expected, value] += 1
        print(f"{method},{expected},{int(syn)},{int(abstract)},"
              f"{int(combined['union'])},{int(combined['intersection'])}")
    for name in ("syntactic", "abstract", "union", "intersection"):
        print(f"{name}: " + ", ".join(
            f"{scope} warnings={totals[name, scope, True]}/{sum(totals[name, scope, v] for v in (True, False))}"
            for scope in sorted({row[1] for row in rows})
        ))


root = Path(__file__).resolve().parent / "results"
with (root / "guards-loops/guarded/analysis.csv").open(newline="") as f:
    groups = {}
    for row in csv.DictReader(f):
        if row["status"] != "ok":
            raise ValueError(f"Incomplete analysis: {row}")
        if row["analysis"] in {"syntactic", "sign+interval"}:
            group = groups.setdefault(row["method"], {"scope": row["scope_label"]})
            if group["scope"] != row["scope_label"] or row["analysis"] in group:
                raise ValueError(f"Inconsistent or duplicate result: {row}")
            group[row["analysis"]] = warning(row["prediction"])
    evaluate("Guarded corpus", [(name, d["scope"], d["syntactic"], d["sign+interval"])
                                for name, d in groups.items()])

with (root / "syntactic-domain-comparison.csv").open(newline="") as f:
    rows = []
    for row in csv.DictReader(f):
        scope = "declared-error" if "out of bounds" in row["declared_outcomes"].split(" | ") else "no-declared-error"
        rows.append((row["method"], scope, warning(row["syntactic"]),
                     warning(row["sign+interval"])))
    evaluate("JPAMB declared array methods", rows)
