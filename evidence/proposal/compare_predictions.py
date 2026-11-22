"""Compare the predictions in three JPAMB analysis reports."""

import sys
from pathlib import Path

import sexpr
from jpamb.analyse import Summary


def predictions(path):
    summary = Summary.from_sexpr(sexpr.from_string(Path(path).read_text())[0])
    return {
        str(method): [result.response.predictions for result in results]
        for method, results in summary.results.items()
    }


if len(sys.argv) != 4:
    raise SystemExit(
        "Usage: python compare_predictions.py python.sexp c.sexp hybrid.sexp"
    )

reference = predictions(sys.argv[1])
for path in sys.argv[2:]:
    candidate = predictions(path)
    differences = sorted(
        method
        for method in reference.keys() | candidate.keys()
        if reference.get(method) != candidate.get(method)
    )
    print(f"{path}: {len(candidate)} methods, {len(differences)} differences")
    if differences:
        print("\n".join(differences))
        raise SystemExit(1)
print(f"All predictions match across {len(reference)} methods.")
