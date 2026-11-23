# Combined evaluation and descriptive statistics

This document brings together existing saved experiments; it does not claim a new end-to-end benchmark run. The underlying data, environments, code revisions, oracle, and reproduction procedures are documented in [the 33-input evaluation](README.md#main-merge-and-updated-widening-checks), [guided versus random evaluation](GUIDED_RANDOM_EVALUATION.md), and [warning funnel](WARNING_FUNNEL_AND_TEST_COST.md).

## Detection on 33 selected concrete inputs

Java produced an out-of-bounds error on 10 selected inputs and did not on 23. Every domain completed all 33 cases. Counts below compare each abstract result with the outcome of that particular concrete execution.

| Domain | Observed errors warned on | Observed errors missed | Warnings on 23 non-error executions | Non-error executions without warning |
| --- | ---: | ---: | ---: | ---: |
| Sign | 10 | 0 | 17 | 6 |
| Interval | 10 | 0 | 2 | 21 |
| Sign+interval | 10 | 0 | 2 | 21 |
| Sign+interval+list | 10 | 0 | 2 | 21 |

The source data labels warnings on selected non-error executions as false alarms. An abstract value may represent other inputs as well, however, so such a warning does not necessarily mean the method is safe for all inputs. These are selected cases, not a representative population or an all-input accuracy measurement. In this table the three interval-based configurations have identical counts; it does not show a precision improvement from the list domain.

## Test generation and cost

In a separate experiment, guided and random campaigns each found an error in all 120 runs across four methods. Guided used 120 concrete tests and random used 140. On the warning funnel's separate eight selected scenarios, seven findings produced five sets of candidates; 19 of 20 generated tests reached the access and nine confirmed an error. The five findings with candidates all had at least one confirmation. These experiments have different units, scopes and procedures and should not be combined into a single success rate.

The paired descriptive statistics below compare guided with random for each seed. A negative test or time difference means guided used fewer tests or less time. Each method has 30 paired campaigns; guided is deterministic, the same random seeds are reused across methods, and method results must not be treated as independent samples.

| Method | Guided used fewer / same / more tests | Mean paired difference in test count | Median paired time difference |
| --- | --- | ---: | ---: |
| `getElement` | 6 / 24 / 0 | −0.233 | +1.588 ms |
| `getElementAtDoubledIndex` | 2 / 28 / 0 | −0.067 | +2.526 ms |
| `getElementAtInputIndex` | 7 / 23 / 0 | −0.267 | +2.633 ms |
| `varOutOfBounds` | 3 / 27 / 0 | −0.100 | +2.653 ms |

Guided was slower in each of the 30 measured pairs for every method. These in-process timings include method loading, preparation and execution, but exclude startup and Java verification; they are not JPAMB relative-time scores. Guided candidates were deterministic, order alternated by seed, and execution times can be correlated by run order and machine load. All four methods are unsafe and errors occur for most inputs in the selected range. These statistics describe this experiment; they do not establish a statistically significant or general performance difference. A broader study with suitable independence assumptions, additional safe and hard-to-trigger cases, and an appropriate statistical method remains open.

## Reproduce the summary

```sh
python3 evidence/proposal/summarize_evaluation.py
python3 evidence/proposal/summarize_guided_random.py evidence/proposal/results/guided-vs-random
```

The [saved summary](results/evaluation-summary/summary.log) includes pair counts and the [validation](results/evaluation-summary/validation.log) checks the original campaign records. The scripts read saved data; rerun the underlying experiments using the linked protocols before interpreting them as newly collected measurements.
