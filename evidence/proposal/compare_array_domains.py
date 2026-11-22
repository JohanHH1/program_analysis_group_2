"""Compare out-of-bounds predictions with declared JPAMB array cases."""

import csv
import sys
from collections import defaultdict
from pathlib import Path

import jpamb
import sexpr
from jpamb.analyse import Summary

if len(sys.argv) != 5:
    raise SystemExit(
        "Usage: python compare_array_domains.py sign.sexp interval.sexp "
        "sign-interval.sexp sign-interval-list.sexp"
    )

cases = defaultdict(set)
for line in Path("target/stats/cases.txt").read_text().splitlines():
    case = jpamb.case.Case.decode(line)
    if str(case.methodid).startswith("jpamb.cases.Arrays."):
        cases[str(case.methodid)].add(case.result)

reports = {}
for domain, path in zip(
    ("sign", "interval", "sign+interval", "sign+interval+list"), sys.argv[1:]
):
    report = Summary.from_sexpr(sexpr.from_string(Path(path).read_text())[0])
    reports[domain] = {
        str(method): results for method, results in report.results.items()
    }

writer = csv.writer(sys.stdout)
writer.writerow(["method", "declared_outcomes", *reports])
for method, outcomes in sorted(cases.items()):
    predictions = []
    for results in reports.values():
        iterations = results.get(method, [])
        if len(iterations) != 3:
            predictions.append(f"missing ({len(iterations)}/3)")
            continue
        values = {
            result.response.predictions["out of bounds"].name for result in iterations
        }
        predictions.append("/".join(sorted(values)))
    writer.writerow([method, " | ".join(sorted(outcomes)), *predictions])
