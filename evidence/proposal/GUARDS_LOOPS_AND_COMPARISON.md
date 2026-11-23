# Bounds guards, loop termination, and domain comparison

This evaluation addresses the three checklist items on protected accesses, loop termination, and the relationship between syntactic, sign, and interval analysis. It uses the source in [GuardCases.java](fixtures/GuardCases.java), eight existing JPAMB loop methods, and the saved outputs in [guards-loops](results/guards-loops/). The revision is in [revision.txt](results/guards-loops/revision.txt), and the uncommitted tracked source changes used for the results are in [working-tree.patch](results/guards-loops/working-tree.patch).

## Guarded array accesses

The fixture has three safe methods and three unsafe methods. Each allocates an integer array of length five and takes one integer input.

| Method | Reason for label |
| --- | --- |
| `guardedBoth` | A read occurs only when `0 <= input < length`. |
| `guardedEarlyReturn` | Negative and too-large inputs return before the read. |
| `guardedOffset` | The guard limits input to 0–3, so `input + 1` is 1–4 and does not overflow. |
| `inclusiveUpper` | Input 5 passes the inclusive upper guard and reads index 5. |
| `lowerBoundOnly` | Input 5 passes the lower guard and reads index 5. |
| `upperBoundOnly` | Input −1 passes the upper guard and reads index −1. |

These method labels follow from the source and, for the unsafe cases, an explicit witness. Java executed each method on every input from −10 to 10, for **126 executions**. The concrete outcomes are in [java-oracle.csv](results/guards-loops/guarded/java-oracle.csv). This finite execution range is not an exhaustive check of Java integers. The labels also rely on the guard reasoning above.

Each analyzer then ran once on each method with **unknown integer input**. The classification is method-level: `maybe` or `found` counts as a possible warning, and `no` or `not-found` as no warning. The exact predictions, status, method labels, concrete outcomes, and timings are in [analysis.csv](results/guards-loops/guarded/analysis.csv). Individual stdout and stderr files are in the same directory.

| Analysis | Warnings on 3 safe methods | Warnings on 3 unsafe methods |
| --- | ---: | ---: |
| Syntactic | 3 | 3 |
| Sign | 3 | 3 |
| Interval | 0 | 3 |
| Sign+interval | 0 | 3 |
| Sign+interval+list | 0 | 3 |

The interval-based configurations distinguish these six cases. The syntactic analyzer does not follow the guards, and sign alone cannot express the relevant precise numeric bounds. These are results for this small, deliberately constructed corpus. They do not measure precision over all Java programs or establish a statistically representative false-alarm rate.

## What this says about the proposal's combination hypothesis

The syntactic analyzer is a separate executable. It imports the interval class to classify some source patterns, but its output is not passed to the abstract analyzer. The sign+interval configuration combines those two abstract domains. It does not automatically consume syntactic findings. This evaluation compares their outputs; it does not measure an integrated three-analysis pipeline.

On these examples, sign+interval agrees with interval on all six methods, and both avoid the three warnings made by syntactic and sign analysis. The results show that interval-based path refinement helps on these examples. They do not demonstrate an additional benefit from combining syntactic analysis with sign and interval, or from combining sign with interval compared with interval alone on this corpus.

## Loop termination

The [loop results](results/guards-loops/loops/results.csv) cover eight existing JPAMB methods across all seven domains, **56 analyzer runs**. Each completed within the 10-second limit in this run. Per-run stdout and stderr are saved next to the CSV. A completed static analysis indicates that its worklist stopped for that invocation; it does not prove that the Java program itself terminates.

A separate `lengthGrowth` method repeatedly allocates an array one element longer than the preceding one. Before the latest fix, interval and sign+interval analysis each hit the five-second limit, while the other five configurations completed. The separate local and stack array-length metadata grew without widening. [Before](results/guards-loops/length-growth-before.csv) · [After](results/guards-loops/guarded/length-growth.csv)

`State.widen` now widens known local and stack array lengths at backward edges, in addition to scalar and list-heap values. It retains unknown lengths as unknown. The sign and interval domain implementations were not changed. After this fix, the analyzer completed the selected `lengthGrowth` invocation in all seven domains. The 56 original loop runs also completed after the fix and produced the same stdout predictions as the earlier runs. Full JPAMB runs for interval and sign+interval+list each matched the pre-fix predictions on all 53 benchmark methods: [interval parity](results/guards-loops/guards-loop-interval-parity.log), [list parity](results/guards-loops/guards-loop-list-parity.log).

This is **not a general proof of termination**. The domain and state representations, supported bytecode, calls, allocation sites, and precision loss all affect convergence. In particular, widening can produce extra possible outcomes. The list-only run for `lengthGrowth` completed but emitted `no` for all six JPAMB queries; that completion is not evidence of a useful or complete result for that method. The Java `lengthGrowth` method was not executed because it repeatedly allocates memory and can fail due to resource exhaustion or integer overflow.

## Reproduction

Run from the repository root on a POSIX system with Docker and the course image available. The image digest is pinned in the guarded-evaluation script. The script compiles the fixture in a temporary directory and runs the container with the invoking user's UID and GID.

```sh
uv sync --directory solutions/syntactic
source solutions/syntactic/.venv/bin/activate
export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=solutions/dynamic/src:solutions/static/src:solutions/syntactic/src:src
python evidence/proposal/evaluate_guarded_accesses.py --output /tmp/guarded-access-evaluation
python evidence/proposal/evaluate_loop_termination.py --output /tmp/loop-termination-evaluation
python -m pytest solutions/static/tests solutions/syntactic/tests solutions/dynamic/tests -q
```

To reproduce the pre-fix length-growth comparison, use a separate checkout with the same fixture and syntactic changes. After applying the recorded working-tree patch, reverse only [length-widening.patch](results/guards-loops/length-widening.patch), then run the guarded-evaluation command above. The prior output is [length-growth-before.csv](results/guards-loops/length-growth-before.csv).

The full test run completed with **491 passed and 3 skipped** before the final unknown-length widening regression test was added. The subsequent focused run includes that test and has **364 passed**. The skipped tests require optional executables. [Full test output](results/guards-loops/full-suite-before-final-test.log) · [Focused test output](results/guards-loops/focused-tests-final.log).

The saved [guard run](results/guards-loops/guarded-after.log), [loop run](results/guards-loops/loops-after.log), [summary](results/guards-loops/summary.log), and [focused test output](results/guards-loops/focused-tests-final.log) record this evaluation. The exact fixture and scripts are part of the evidence, as are the [revision](results/guards-loops/revision.txt) and [working-tree patch](results/guards-loops/working-tree.patch).
