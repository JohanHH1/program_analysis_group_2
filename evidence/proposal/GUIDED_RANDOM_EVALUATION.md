# Guided versus random boundary testing

This is a first comparison on four Java methods, not a general effectiveness result. It addresses the proposal's comparison under an explicit input scope. The raw campaign records and reproduction information are in [guided-vs-random](results/guided-vs-random/).

## Programs and input scope

The methods are `varOutOfBounds`, `getElement`, `getElementAtInputIndex`, and `getElementAtDoubledIndex` in [Arrays.java](../../cases/jpamb/cases/Arrays.java). Both approaches use integer inputs from **−10 through 10 inclusive**. For `getElement`, both use the same non-null five-element array of zeroes. The other three methods allocate their arrays in the program.

The sign+interval+list analysis finds a single array-access warning for each method. For `getElement`, it is given the non-null length-five scenario. It generates boundary candidates from the finding, filters them to the common input range, and tries them in sorted order. Its abstract integer input itself remains unknown rather than being restricted to the finite range.

The random baseline in [guided_random_comparison.py](guided_random_comparison.py) samples integers uniformly without replacement from the same range. It supplies the same fixed array where needed. This experimental baseline is separate from the project's general `dynamic-analysis` fuzzer. The latter now also generates integer-array arguments, with lengths from 0 to 10 and random element values. Its integer scalar range is the signed Java `int` range. It uses different sampling settings from this comparison.

## Procedure and timing

Each method and approach has **30 runs**, using seeds 0–29 for random sampling. Guided generation is deterministic, so its 30 runs repeat the same candidates. The same random seeds are reused across methods, so the method results are paired and should not be treated as independent samples across methods. Guided runs first on even seeds and random runs first on odd seeds.

Each run executes at most four distinct candidates and stops when the concrete interpreter reports an out-of-bounds error at the targeted access. The interpreter limit is 100 steps per input. A random run that finds no error would be recorded as a non-detection at the budget limit, not given a time-to-error value. A guided run with fewer than four supported candidates would run only those candidates.

Both approaches run in the same Python process. `preparation_ns` includes method loading and either abstract analysis plus candidate generation or random sampling. `execution_ns` sums measured interpreter calls. `total_ns` includes preparation, executions, and harness overhead up to the stopping point. These are wall-clock measurements for this experiment, including the analyzer's diagnostic-printing work. They exclude Python process startup, the separate Java verification, and JPAMB's timing harness. They are not EOP or JPAMB relative-time measurements.

Before timing campaigns, the script compares the Python concrete interpreter with Java for all **84 method/input combinations** in the range using a pinned course Docker image. It stops on a mismatch, unsupported outcome, failure to reach the target, or mismatched error location. This check is outside the campaign timings. Exact arguments, Java outcomes, interpreter outcomes, target reachability, and interpreter step counts are saved in [oracle.csv](results/guided-vs-random/oracle.csv).

## Reproduce

From the repository root, with Docker available and the recorded image digest accessible:

```sh
uv sync --directory solutions/static
source solutions/static/.venv/bin/activate
export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=solutions/dynamic/src:solutions/static/src:src
python evidence/proposal/guided_random_comparison.py --output /tmp/guided-random-reproduction
python evidence/proposal/summarize_guided_random.py /tmp/guided-random-reproduction
python -m pytest solutions/dynamic/tests -q
```

The script runs Java using `ghcr.io/kalhauge/jvm2json@sha256:86c333ed74caf4459a17b05cd03b7b32f3bd5814b7826aa0da7f9a260562b377`. The saved [metadata](results/guided-vs-random/metadata.json) records the Python version, platform, Git revision, seed range, budget and timing scope. Apply [dynamic-fuzzer.patch](results/guided-vs-random/dynamic-fuzzer.patch) to that revision to reproduce the current general fuzzer. The comparison script itself is in the evidence folder and uses its own fixed-scope random sampler.

The [run log](results/guided-vs-random/run.log) confirms Java/interpreter agreement for 84 inputs and records 240 campaigns. The [validation and summary](results/guided-vs-random/summary.log) checks the seeds, sample order, budget, outcomes, target reachability and stopping conditions. The [fuzzer test output](results/guided-vs-random/fuzzer-tests.log) checks integer-array generation and Java integer bounds. The [full-suite output](results/guided-vs-random/full-suite.log) records 490 passed and three skipped optional executables. That full run also included the separately uncommitted syntactic changes documented in the [syntactic analysis guide](SYNTACTIC_ARRAY_ANALYSIS.md).

## Results from this run

All 30 runs of each method and approach found an error. Each guided run found one with its first input. Random used these total numbers of tests across its 30 runs:

| Method | Guided tests | Random tests | Guided median time | Random median time |
| --- | ---: | ---: | ---: | ---: |
| `varOutOfBounds` | 30 | 33 | 5.150 ms | 2.348 ms |
| `getElement` | 30 | 37 | 3.938 ms | 2.347 ms |
| `getElementAtInputIndex` | 30 | 38 | 5.108 ms | 2.283 ms |
| `getElementAtDoubledIndex` | 30 | 32 | 4.839 ms | 2.321 ms |

The guided method used fewer concrete tests in this selected corpus. The measured median in-process time to the first error was higher because guided preparation includes static analysis. Timing varies with machine load and should be repeated on the evaluation machine.

Errors are common in this scope: 16, 18, or 19 of the 21 integer inputs fail, depending on the method. All four methods are unsafe and have a single relevant array access. The experiment therefore does not test safe programs, rare failing paths, unknown array lengths, or larger programs. It does not establish a general advantage or statistical significance. The paired repeated runs and raw timings provide material for a broader evaluation.

## Raw results

- [runs.csv](results/guided-vs-random/runs.csv) contains one row per method, seed and approach, including candidates available, tests run, first error, run order, preparation, execution and total time.
- [executions.csv](results/guided-vs-random/executions.csv) contains every attempted input and its outcome, target reachability, confirmation, steps and execution time.
- [oracle.csv](results/guided-vs-random/oracle.csv) contains Java and interpreter outcomes for the complete 84-input scope.
- [summary.log](results/guided-vs-random/summary.log) contains the validated detection counts, test-count distribution and median timings.

To repeat the complete test suite with both solution packages installed:

```sh
uv sync --directory solutions/syntactic
source solutions/syntactic/.venv/bin/activate
export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=solutions/dynamic/src:solutions/static/src:solutions/syntactic/src:src
python -m pytest tests solutions/dynamic/tests solutions/static/tests solutions/syntactic/tests -q -rs
```
