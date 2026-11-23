"""Compare syntactic and abstract out-of-bounds predictions on array methods."""

import csv
import sys
from collections import defaultdict
from pathlib import Path

import jpamb
import sexpr
from jpamb.analyse import Summary

if len(sys.argv) != 5:
    raise SystemExit(
        "Usage: python compare_syntactic_domains.py syntactic.sexp sign.sexp "
        "interval.sexp combined.sexp"
    )

cases = defaultdict(set)
for line in Path("target/stats/cases.txt").read_text().splitlines():
    case = jpamb.case.Case.decode(line)
    if str(case.methodid).startswith("jpamb.cases.Arrays."):
        cases[str(case.methodid)].add(case.result)

reports = {}
for domain, path in zip(
    ("syntactic", "sign", "interval", "sign+interval"), sys.argv[1:]
):
    report = Summary.from_sexpr(sexpr.from_string(Path(path).read_text())[0])
    reports[domain] = {
        str(method): results for method, results in report.results.items()
    }

writer = csv.writer(sys.stdout, lineterminator="\n")
writer.writerow(["method", "declared_outcomes", *reports])
for method, outcomes in sorted(cases.items()):
    predictions = []
    for report in reports.values():
        results = report.get(method, [])
        if len(results) != 3:
            predictions.append(f"missing ({len(results)}/3)")
            continue
        values = {
            str(result.response.predictions["out of bounds"]) for result in results
        }
        predictions.append("/".join(sorted(values)))
    writer.writerow([method, " | ".join(sorted(outcomes)), *predictions])
