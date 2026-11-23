# Proposal evidence

This folder supports the [implementation checklist](../../PROPOSAL_IMPLEMENTATION_CHECKLIST.md). It records the code locations, commands, results, and outstanding evidence for each checklist area. The source is the [project proposal](../../Detecting_Unsafe_Input_Handling_in_Java_Through_Static_Analysis_and_Automated_Test_Generation.pdf).

The saved results were collected on 22 November 2026 on the revision in [revision.txt](results/revision.txt). The five-element test and a lazy-import change to `src/jpamb/__init__.py` were uncommitted when these results were collected. The latter affects startup and therefore timing comparisons. Its exact diff is saved in [five-element-test.patch](results/five-element-test.patch). Results may vary with the platform, installed dependencies, benchmark inputs, and time limits. Times collected while other jobs were running are not controlled performance measurements.

## Setup

Run commands from the repository root. Install `uv`, Python 3.13, and the Java benchmark artifacts in `target/`. The repository's [setup guide](../../docs/setup.md) describes the project environment.

```sh
uv sync --directory solutions/static
source solutions/static/.venv/bin/activate
export PYTHONDONTWRITEBYTECODE=1
```

For the syntactic tests, install Tree-sitter dependencies in the environment and make both solution source directories available:

```sh
uv pip install --python solutions/static/.venv/bin/python 'tree-sitter>=0.26.0' 'tree-sitter-java>=0.23.5'
export PYTHONPATH=solutions/static/src:solutions/syntactic/src:src
```

This modifies the chosen virtual environment. Alternatively, install the syntactic solution into a separate environment and use its package there.

## Analysis implementation

- **Scope.** [Supported Java subset](SUPPORTED_JAVA_SUBSET.md) describes the Python analyzer and concrete boundary executor, their input and bytecode restrictions, and their limitations. The scope is not a proof of soundness for all programs within it.
- **Syntactic array analysis.** [syntactic_treesitterB.py](../../solutions/syntactic/src/syntactic_treesitterB.py) contains `extract_array_accesses`, `extract_array_lengths`, `index_to_interval`, and `classify_array_access`. [Its tests](../../solutions/syntactic/tests/test_treesitterB.py) cover individual operations. Coverage and connection to the static pipeline remain to be evaluated. The output now preserves a `maybe` classification. See the [syntactic scope and comparison](SYNTACTIC_ARRAY_ANALYSIS.md) for results and limitations.
- **Sign, interval, and their product.** The classes `SignSet`, `Interval`, and `SignInterval` are in [abstractions.py](../../solutions/static/src/abstractions.py). `selected_domain` in [static.py](../../solutions/static/src/static.py) selects the requested configuration. The test modules `test_abstractions.py`, `test_sign_interval.py`, and `test_static.py` cover their operations and integration.
- **Input and bounds tracking.** `initialstate`, `State.assume`, `State.check_bounds`, and the array cases in `manystep` in [static.py](../../solutions/static/src/static.py) implement the analysis. [Array integration tests](../../solutions/static/tests/test_arrays_integration.py) exercise concrete examples and branch behavior. This is evidence of supported cases, not a measured false-positive rate.
- **Fixed point and loops.** `AbstractInterpreter.step` and `analyse` in [static.py](../../solutions/static/src/static.py) maintain the worklist. List-enabled interval domains widen on backward edges. See the full benchmark logs below for observed timeouts. A termination guarantee for all supported inputs is pending.
- **Combined syntactic and abstract evaluation.** [Offline comparison](SYNTACTIC_COMBINATION_EVALUATION.md) evaluates union and intersection of warnings for selected methods. The tools still run separately; an actual integrated pipeline has not been evaluated.

Run the domain and array tests:

```sh
python -m pytest solutions/static/tests/test_abstractions.py \
  solutions/static/tests/test_sign_interval.py solutions/static/tests/test_lists.py \
  solutions/static/tests/test_static.py -q
python -m pytest solutions/static/tests/test_arrays_integration.py -q
python -m pytest solutions/syntactic/tests/test_treesitterB.py -q
```

The saved focused results are [domain-tests.log](results/domain-tests.log) with 102 passed, [syntactic-tests.log](results/syntactic-tests.log) with 26 passed, and [array-integration.log](results/array-integration.log) with 189 passed.

## Findings and boundary tests

The finding is created in `manystep` and printed by `analyse` in [static.py](../../solutions/static/src/static.py). `index_input_offset` recognizes direct integer input, `input + 1`, and `input * constant`. `boundary_inputs` computes candidates, and `run_boundary_tests` executes them with [dynamic.py](../../solutions/dynamic/src/dynamic.py). The implementation reports whether the target access was reached and whether the bounds error was confirmed.

Reproduce the five-element proposal example:

```sh
JPAMB_DOMAIN=list static-analysis --array-length 5 \
  'jpamb.cases.Arrays.getElement:([II)I' > boundary.stdout 2> boundary.stderr
cat boundary.stdout
rg 'Candidate boundary inputs|Boundary test input' boundary.stderr
```

Saved output is in [boundary-five.stdout](results/boundary-five.stdout) and [boundary-five.stderr](results/boundary-five.stderr). Inputs -2 and 4 reach the access and produce out-of-bounds errors. Inputs -1 and 3 reach the access and complete successfully. The same case is checked in all four list-enabled domains by `test_known_array_length_confirms_offset_boundaries` in [test_arrays_integration.py](../../solutions/static/tests/test_arrays_integration.py).

Recorded array-read and array-write findings now include a possible cause and a generic bounds-check suggestion. Input shapes, index expressions, and executable bytecodes are limited. Sign-only loses exact positive lengths and does not generate candidates for the length-five example. Unavailable candidate generation is explained in the finding output. Unsupported instructions and step limits appear in individual execution outcomes.

## Test corpus and interpreter

[Arrays.java](../../cases/jpamb/cases/Arrays.java) contains the safe, unsafe, guarded, and input-dependent examples. The compiled cases and benchmark data are under `target/`. [test_arrays_integration.py](../../solutions/static/tests/test_arrays_integration.py) checks the declared outcomes and selected precision properties.

Reproduce the full repository and solution test run:

```sh
python -m pytest tests solutions/static/tests solutions/syntactic/tests -q -rs
jpamb checkhealth
```

Saved results are [pytest.log](results/pytest.log) with 454 passed and four skipped optional-executable tests, and [checkhealth.log](results/checkhealth.log) with a passing health check. The saved full-suite run predates the additional five-element test. The later focused run includes it.

Reproduce representative abstract interpreter checks:

```sh
for domain in sign interval list-only sign+interval sign+list interval+list sign+interval+list; do
  JPAMB_DOMAIN="$domain" jpamb interpret --abstract \
    -f 'getElementAtInputIndex|arrayContentAboveMinus13' static-interpreter
done
```

The [saved interpreter logs](results/) contain one `list-interp-<domain>.log` per configuration. Interval and sign+interval reached the default 100-step limit on both `arrayContentAboveMinus13` experiments. They passed in 106 steps when rerun with `--max-steps 1000`, as shown in [list-long-interval.log](results/list-long-interval.log) and [list-long-product.log](results/list-long-product.log). Reproduce those two checks with:

```sh
for domain in interval sign+interval; do
  JPAMB_DOMAIN="$domain" jpamb interpret --abstract --max-steps 1000 \
    -f arrayContentAboveMinus13 static-interpreter
done
```

## Full analysis and planned evaluation

```sh
for domain in sign interval list-only sign+interval sign+list interval+list sign+interval+list; do
  JPAMB_DOMAIN="$domain" jpamb analyse --report "analysis-$domain.sexp" static-analysis
done
```

The [results directory](results/) has the corresponding `list-analysis-<domain>.log` and `.sexp` reports. Interval and sign+interval each timed out on three loop-heavy methods in all three iterations. Their scores therefore omit those timed-out results and should not be compared as though they cover the same completed methods.

These runs establish that the configurations were exercised. They do not establish the proposed comparison of detection accuracy and false alarms. The evaluation still needs an agreed corpus with expected outcomes, matched runs, counts of correct detections, false alarms and missed errors, and a comparison with random testing. The random generator is `fuzz_input` in [dynamic.py](../../solutions/dynamic/src/dynamic.py). It supports integer and boolean parameters and now integer-array parameters. Time to error, test counts, usefulness, and statistical analysis are also pending.

## C analyzer and performance

The optional implementations and their limits are documented in the [static README](../../solutions/static/README.md). Their sources are in [native](../../solutions/static/native). The standalone C implementation does not provide the newer Python concrete boundary-testing feature.

For an analysis-prediction comparison, install a C compiler, Make and the json-c development package, then run:

```sh
make -C solutions/static/native
JPAMB_DOMAIN=list jpamb analyse --report python.sexp static-analysis
JPAMB_DOMAIN=list jpamb analyse --report c.sexp solutions/static/build/static-analysis-c
JPAMB_DOMAIN=list jpamb analyse --report hybrid.sexp solutions/static/build/static-analysis-native
python evidence/proposal/compare_predictions.py python.sexp c.sexp hybrid.sexp
```

The saved [Python reference](results/python-reference.sexp), [C report](results/list-c-analysis.sexp), and [hybrid report](results/list-hybrid-analysis.sexp) contain matching predictions for the 53 methods and three iterations checked. The [prediction comparison output](results/prediction-comparison.log) and C and hybrid logs are alongside them. This checks analysis predictions, not equality of concrete boundary-test output. Earlier timings showed a speed improvement, but a reproducible, controlled optimization evaluation with an agreed baseline is still needed.

## Evidence for every checked item

Each row refers to the wording of a checked item in the checklist. Tests show behavior for the exercised inputs and domains.

| Checked item | Evidence |
| --- | --- |
| Select sign and interval independently | `selected_domain` in [static.py](../../solutions/static/src/static.py); `test_domain_selection` and [domain test output](results/domain-tests.log). |
| Integrate sign and interval | `SignInterval` in [abstractions.py](../../solutions/static/src/abstractions.py); [domain test output](results/domain-tests.log). |
| Track integer inputs and indices | `initialstate`, `State.assume`, and `manystep` in [static.py](../../solutions/static/src/static.py); [array test output](results/array-integration.log). |
| Detect lower and upper bounds errors | `State.check_bounds` and `manystep` in [static.py](../../solutions/static/src/static.py); [five-element execution](results/boundary-five.stderr). |
| Use a worklist until fixed point | `AbstractInterpreter.step` and `analyse` in [static.py](../../solutions/static/src/static.py); [domain tests](results/domain-tests.log). Termination for every input is not established. |
| Report recorded array-read findings | `ArrayLoadFinding` and `analyse` in [static.py](../../solutions/static/src/static.py); [example stderr](results/boundary-five.stderr). |
| Explain the suspected cause | `analyse` in [static.py](../../solutions/static/src/static.py); [known-length output](results/finding-five.stderr) and [static test log](results/finding-and-static-tests.log). |
| Recommend a bounds check | `analyse` in [static.py](../../solutions/static/src/static.py); [known-length output](results/finding-five.stderr). |
| Explain unavailable boundary tests | `analyse` and `run_boundary_tests` in [static.py](../../solutions/static/src/static.py); [unknown length](results/finding-unknown.stderr), [unsupported expression](results/finding-unsupported.stderr), and [static test log](results/finding-and-static-tests.log). |
| Generate boundary candidates | `boundary_inputs` in [static.py](../../solutions/static/src/static.py); [example stderr](results/boundary-five.stderr). |
| Translate direct and offset indices | `index_input_offset` and `boundary_inputs` in [static.py](../../solutions/static/src/static.py); [array tests](results/array-integration.log). |
| Execute and confirm candidates | `run_boundary_tests` in [static.py](../../solutions/static/src/static.py); [example stderr](results/boundary-five.stderr) and [array tests](results/array-integration.log). |
| Five-element proposal example | `test_known_array_length_confirms_offset_boundaries` in [array tests](../../solutions/static/tests/test_arrays_integration.py); [saved output](results/array-integration.log) and [example stderr](results/boundary-five.stderr). |
| JPAMB and custom examples | [Arrays.java](../../cases/jpamb/cases/Arrays.java), [cases.txt](../../target/stats/cases.txt), and [array tests](results/array-integration.log). |
| Negative, upper, guarded, and input-dependent cases | [Arrays.java](../../cases/jpamb/cases/Arrays.java); `test_built_array_case` and other cases in [array tests](../../solutions/static/tests/test_arrays_integration.py); [saved output](results/array-integration.log). |
| Test sign, interval, and combination | [Domain test output](results/domain-tests.log) and [array test output](results/array-integration.log). |
| Test boundary candidates and access | `test_known_array_length_confirms_offset_boundaries` in [array tests](../../solutions/static/tests/test_arrays_integration.py); [saved output](results/array-integration.log). |
| Compare domains on the same array cases | [Comparison CSV](results/array-domain-comparison.csv), [script](compare_array_domains.py), and source analysis reports in [results](results/). |
| Runnable examples | [Static README](../../solutions/static/README.md) and [five-element execution](results/boundary-five.stderr). |

## Finding messages and array-domain comparison

The output samples below were collected with uncommitted changes captured in [current-working-tree.patch](results/current-working-tree.patch). Apply the patch to the revision in [revision.txt](results/revision.txt) in a clean checkout before reproducing these results.

```sh
PYTHONPATH=solutions/static/src:src python -m pytest solutions/static/tests -q
JPAMB_DOMAIN=list static-analysis --array-length 5 'jpamb.cases.Arrays.getElement:([II)I'
JPAMB_DOMAIN=list static-analysis 'jpamb.cases.Arrays.getElement:([II)I'
JPAMB_DOMAIN=list static-analysis 'jpamb.cases.Arrays.getElementAtDoubledIndex:(I)I'
python evidence/proposal/compare_array_domains.py \
  evidence/proposal/results/list-analysis-sign.sexp \
  evidence/proposal/results/list-analysis-interval.sexp \
  evidence/proposal/results/list-analysis-sign+interval.sexp \
  evidence/proposal/results/list-analysis-sign+interval+list.sexp
```

The [static test log](results/finding-and-static-tests.log) shows 308 passed. The [known-length output](results/finding-five.stderr), [unknown-length output](results/finding-unknown.stderr), and [unsupported-expression output](results/finding-unsupported.stderr) show the messages and concrete results.

The [comparison CSV](results/array-domain-comparison.csv) lists declared outcomes for the same array methods and each domain's out-of-bounds prediction. `maybe` is a possible error, not a confirmed error. Cases with no declared out-of-bounds result are not necessarily safe for all inputs. Missing interval results are explicitly shown; JPAMB timed out for those methods. This is a descriptive comparison, not a complete false-alarm or missed-error evaluation.

## Four added array methods

Run the existing parameterized tests for the four methods in `Arrays.java`:

```sh
PYTHONPATH=solutions/static/src:src python -m pytest \
  solutions/static/tests/test_arrays_integration.py -q -k 'varOutOfBounds or getElement'
```

The [saved test output](results/added-array-cases-tests.log) shows 71 passed. This selection includes the 17 declared cases across four list-enabled domains and three related diagnostic tests.

With `JPAMB_DOMAIN=list`, run `static-analysis` on the method IDs `jpamb.cases.Arrays.varOutOfBounds:(I)I`, `jpamb.cases.Arrays.getElementAtInputIndex:(I)I`, and `jpamb.cases.Arrays.getElementAtDoubledIndex:(I)I`. For `getElement`, pass `--array-length 5` with `jpamb.cases.Arrays.getElement:([II)I`. The saved `added-<method>.stdout` and `.stderr` files contain each result. The first three supported index patterns produce concrete boundary results for `varOutOfBounds`, `getElement`, and `getElementAtInputIndex`. The saved doubled-index output in this earlier run predates multiplication support. See the newer multiplication evidence below. For the array parameter example the generated array has five zero elements; its contents differ from the annotated case and its length is the same.

## Multiplication boundary tests

The current implementation recognizes a local index assigned from `input * constant`, as well as a direct multiplication at the array read. It accepts either operand order. Candidate calculations avoid overflowing a Java 32-bit integer; they do not explore wraparound-driven errors. A zero multiplier makes the index constant, so there are no input-dependent boundaries. The existing abstract and concrete arithmetic implementations have separate Java integer-overflow limitations.

```sh
PYTHONPATH=solutions/static/src:src python -m pytest solutions/static/tests -q
JPAMB_DOMAIN=list static-analysis 'jpamb.cases.Arrays.getElementAtDoubledIndex:(I)I'
```

The [test log](results/multiplication-tests.log) records 315 passing static tests, including multipliers 2, 3, -2, and 0 and overflow filtering. The [example output](results/multiplication-example.stderr) shows -1 and 2 produce out-of-bounds errors while 0 and 1 return successfully. These results use the uncommitted changes in [multiplication-working-tree.patch](results/multiplication-working-tree.patch), applied to [revision.txt](results/revision.txt). The earlier [unsupported-expression output](results/finding-unsupported.stderr) is retained as a historical result.

## Multiplication regression run

The following checks were run after adding multiplication support. The previous Python reference report contains the same 53 benchmark methods.

```sh
PYTHONPATH=solutions/static/src:src python evidence/proposal/check_multiplication_candidates.py
JPAMB_DOMAIN=list jpamb analyse --report multiplication-after.sexp static-analysis
python evidence/proposal/compare_predictions.py \
  evidence/proposal/results/python-reference.sexp multiplication-after.sexp multiplication-after.sexp
PYTHONPATH=solutions/static/src:solutions/syntactic/src:src \
  python -m pytest tests solutions/static/tests solutions/syntactic/tests -q -rs
```

The [candidate coverage output](results/multiplication-candidate-coverage.log) covers 20 positive lengths and 20 positive or negative multipliers, with valid, below-bound, and above-bound candidates. It checks the generated mathematical candidates and Java integer range, not every concrete program. The [analysis report](results/multiplication-regression-analysis.sexp) and [comparison output](results/multiplication-regression-comparison.log) show no changed predictions for all 53 methods over three runs. Individual `regression-<method>.stdout` and `.stderr` files show the four array examples. The saved [full test output](results/multiplication-regression-suite.log) includes the additional multiplication tests. The implementation still excludes candidates requiring Java integer wraparound.

## Concrete bounds evaluation and finding audit

The selected corpus contains all 33 annotated inputs from `safeExample`, `unsafeExample`, the four added input-dependent array methods, `binarySearch`, `arraySumIsLarge`, and `allPrimesArePositive`. [evaluate_bounds_cases.py](evaluate_bounds_cases.py) executes each input using Java in the course Docker image, verifies its declared outcome, then analyzes the same concrete input in four domains. The analysis timeout is three seconds per case and domain. This script requires Docker and the course image:

```sh
source solutions/static/.venv/bin/activate
export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=solutions/static/src:src
python evidence/proposal/evaluate_bounds_cases.py > evidence/proposal/results/bounds-case-evaluation.csv
python evidence/proposal/summarize_bounds_cases.py
python evidence/proposal/audit_findings.py
python -m pytest solutions/static/tests -q
```

The [per-input results](results/bounds-case-evaluation.csv), [summary](results/bounds-case-summary.log), and [finding audit](results/finding-audit.log) are saved. Each domain detected all 10 concrete executions that produced an out-of-bounds error. Sign produced 17 warnings for executions that did not produce that error. Interval and sign+interval produced no such warnings among 30 completed cases, with three timeouts each. Sign+interval+list produced two such warnings, both on binary search. No completed case missed an observed bounds error.

These counts classify predictions against **the selected concrete executions**. Sign and interval domains may represent additional values when abstracting a concrete input, so a warning on a safe selected execution can reflect an unsafe value in the abstract set. These figures do not establish method-level false-positive rates, correctness for all inputs, or equivalence to JPAMB's unknown-input analysis. Timeouts are excluded from the completed-case counts. Java executions used the course Docker image `ghcr.io/kalhauge/jvm2json:jdk-latest`; the [image digest](results/bounds-evaluation-image.txt) records the version used.

The finding audit checks representative direct, offset, multiplied, array-input, unknown-length, guarded, write, and safe cases. It found that writes previously emitted a bounds prediction without a detailed finding. The implementation now records and reports supported array-write findings with the same fields as array reads. The [write output](results/finding-write.stderr) and [317-test log](results/finding-audit-tests-final.log) include a concrete input-dependent write test. The [analysis report](results/finding-audit-analysis.sexp) and [comparison](results/finding-audit-predictions.log) show identical predictions to the saved pre-change Python report on 53 methods.

The evidence uses the uncommitted source changes in [finding-audit-working-tree.patch](results/finding-audit-working-tree.patch) and the pre-existing [lazy-import patch](results/lazy-import-working-tree.patch), relative to [revision.txt](results/revision.txt). These checks establish the output fields for the supported findings exercised; unsupported bytecodes and failures outside those checks remain limitations.

## Main merge and updated widening checks

The latest `main` commit `60818ff` was merged into `list` at revision [revision.txt](results/main-60818/revision.txt). The local uncommitted changes used in these runs are saved in [working-tree.patch](results/main-60818/working-tree.patch). Main adds widening to interval and sign+interval. The merge retains list heap widening and adds constant-domain widening as a join.

The [full test output](results/main-60818/main-60818-tests.log) shows 474 passed and four optional executables skipped. A later [focused run](results/main-60818/main-60818-merge-tests.log) shows 284 passed, including the two merge-specific widening tests. [Health](results/main-60818/main-60818-health.log), [lint](results/main-60818/main-60818-ruff-check-final.log), [format](results/main-60818/main-60818-ruff-format-final.log), and the [finding audit](results/main-60818/main-60818-findings.log) passed.

Reproduce the 33-input comparison using the setup and Docker requirements in the concrete bounds evaluation above:

```sh
python evidence/proposal/evaluate_bounds_cases.py > bounds-after-main.csv
python evidence/proposal/summarize_bounds_cases.py bounds-after-main.csv
```

The [new results](results/main-60818/bounds-case-evaluation.csv) and [summary](results/main-60818/bounds-summary.log) have no timeouts on the selected 33 inputs. Each domain detected all 10 observed out-of-bounds executions. Sign reported warnings on 17 safe selected executions. Interval, sign+interval, and sign+interval+list each reported warnings on two safe binary-search executions. These counts compare each abstract result with a specific concrete execution and do not establish method-level accuracy for all inputs.

After the merge, interval and sign+interval pass both selected interpreter cases in 57 steps each, and sign+interval+list passes them in 53 steps each. The saved output is in the `main-60818-interp-*.log` files in [main-60818](results/main-60818/).

The earlier evidence in this folder remains a historical record of the pre-merge revision. It should not be used as the latest test, timeout, or precision result.

All seven full JPAMB domain runs completed after the merge with no reported timeouts. Their logs and reports are saved as `main-60818-<domain>.log` and `.sexp` in [main-60818](results/main-60818/). Run the domain loop in the full analysis section above to reproduce them.

The standalone C analyzer was also rerun with all three domains. Its predictions matched the merged Python analyzer on all 53 methods and three iterations, as recorded in [parity output](results/main-60818/main-60818-parity.log). The hybrid was not rerun after the merge.

The [syntactic array analysis guide](SYNTACTIC_ARRAY_ANALYSIS.md) records the supported patterns, updated tests and JPAMB comparison. It remains a separate entry point from the abstract analysis.

The [guided versus random evaluation](GUIDED_RANDOM_EVALUATION.md) records a first four-method comparison with seeds, test counts, Java oracle results, and in-process timings. Broader cases and statistical analysis remain open.

The [guard, loop, and domain comparison](GUARDS_LOOPS_AND_COMPARISON.md) records six guarded methods, 126 Java executions, a growing-length termination regression, and 56 existing loop runs.

The [warning funnel and test cost evaluation](WARNING_FUNNEL_AND_TEST_COST.md) counts findings, generated candidates, reached accesses, and confirmed errors for eight scenarios, and evaluates the saved guided-versus-random costs on four methods.

The [combined evaluation summary](EVALUATION_SUMMARY.md) brings together the existing detection counts, generation results, and paired descriptive statistics, with reproduction commands and limitations.
