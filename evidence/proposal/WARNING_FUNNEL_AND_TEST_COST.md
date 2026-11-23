# Warning-to-error path and test cost

## Warning-to-error path

The [measurement script](evaluate_warning_funnel.py) runs the actual `static-analysis` CLI in the list-enabled configuration on eight explicitly selected scenarios. It saves complete stdout and stderr and counts individual recorded array findings, findings with one or more candidate inputs, candidate tests, tests that reached the intended access, and tests that confirmed an error at that access. Counts of findings and counts of tests use different units. A method-level `maybe` prediction alone is not counted as a recorded finding.

| Scenario | Findings | Findings with candidates | Tests generated | Reached access | Confirmed error |
| --- | ---: | ---: | ---: | ---: | ---: |
| Offset index | 1 | 1 | 4 | 4 | 2 |
| Direct index | 1 | 1 | 4 | 4 | 2 |
| Multiplied index | 1 | 1 | 4 | 4 | 2 |
| Array input, supplied length five | 1 | 1 | 4 | 4 | 2 |
| Same array input, unknown length | 1 | 0 | 0 | 0 | 0 |
| Guarded unsafe access | 1 | 1 | 4 | 3 | 1 |
| Constant unsafe array write | 1 | 0 | 0 | 0 | 0 |
| Guarded safe access | 0 | 0 | 0 | 0 | 0 |
| **Total** | **7** | **5** | **20** | **19** | **9** |

All five findings with candidates had at least one confirmed error. Other generated tests intentionally include nearby in-bounds inputs, so they need not confirm an error to be useful. The guarded unsafe method returns before reaching the access for input −1; input 5 reaches and confirms its error. The unknown-length finding cannot produce a boundary because its array length is unknown. The constant-index write has no supported input shape or expression for boundary generation. These cases demonstrate limitations, not errors in the counts. The safe method has no finding in this configuration.

The [CSV and summary](results/warning-funnel/) and the individual CLI output files contain the exact values and diagnostics. Concrete outcomes here are from the project's dynamic interpreter, not a fresh Java run. The four shared methods were separately checked against Java for inputs −10 through 10 in the earlier [guided-versus-random evaluation](GUIDED_RANDOM_EVALUATION.md); this does not independently validate all eight scenarios. The selected scenarios are deliberately small and cannot establish overall rates.

## Usefulness and cost on four methods

The saved guided-versus-random experiment covers four unsafe methods, 30 paired seeds each, with a four-test budget and inputs from −10 through 10. The guided analysis supplies a known length of five for the array-parameter example; the random campaign uses the same non-null five-zero array. Both methods detected an error in all 120 campaigns per strategy. Guided testing executed **120 tests**, and random executed **140 tests**. Guided found an error on its first test in every campaign. These observations concern time to the first error, not all generated candidates or errors.

| Method | Guided tests / 30 runs | Random tests / 30 runs | Guided median | Random median |
| --- | ---: | ---: | ---: | ---: |
| `varOutOfBounds` | 30 | 33 | 5.150 ms | 2.348 ms |
| `getElement` | 30 | 37 | 3.938 ms | 2.347 ms |
| `getElementAtInputIndex` | 30 | 38 | 5.108 ms | 2.283 ms |
| `getElementAtDoubledIndex` | 30 | 32 | 4.839 ms | 2.321 ms |

For this corpus, guided testing used fewer concrete executions but had higher median in-process time, including method loading, static analysis or random preparation, concrete execution, and harness overhead. These measurements exclude process startup, independent Java verification, and JPAMB relative timing; they are not optimization-benchmark scores. The 30 guided campaigns repeat the same deterministic candidate order; random seeds are paired across methods. Errors are common in the chosen input range (16–19 of 21 values), and all methods are unsafe. The data therefore do not establish general usefulness, rare-error performance, safe-program performance, or statistical significance. See the [original protocol](GUIDED_RANDOM_EVALUATION.md), [raw campaign and execution records](results/guided-vs-random/), and the [revalidated summary](results/warning-funnel/guided-random-validation.log).

## Reproduction

From the repository root, set up the syntactic environment, which also installs the static package:

```sh
uv sync --directory solutions/syntactic
source solutions/syntactic/.venv/bin/activate
export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=solutions/dynamic/src:solutions/static/src:solutions/syntactic/src:src
python evidence/proposal/evaluate_warning_funnel.py --output /tmp/warning-funnel
python evidence/proposal/summarize_guided_random.py evidence/proposal/results/guided-vs-random
python -m pytest solutions/static/tests/test_arrays_integration.py -q
```

The funnel script checks exit status, bounds-test statuses, and candidate/result counts and fails on a 20-second timeout. The summarizer validates the saved experiment; to rerun it rather than summarize its data, follow the Docker, environment and command instructions in [guided-versus-random](GUIDED_RANDOM_EVALUATION.md). The saved [array-integration test output](results/warning-funnel/array-integration-tests.log) records 201 passed. The funnel's [revision](results/warning-funnel/revision.txt) and [tracked source patch](results/warning-funnel/source.patch) record the code used; the script and results themselves are separate files. Reproduction also depends on the project's compiled benchmark artifacts under `target/`.
