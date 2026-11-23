# Syntactic and abstract warning comparison

This is an offline comparison of saved, method-level out-of-bounds predictions. It evaluates two simple ways a future pipeline might combine warnings; it does not implement or run an integrated pipeline. `maybe` and `found` are treated as warnings, and `no` and `not-found` as no warning. A union warns if either analyzer warns; an intersection warns only if both do. These are whole-method decisions, so they do not establish that the same array access was identified or that a generated test could be passed between tools.

The first corpus is the six guarded methods in [GuardCases.java](fixtures/GuardCases.java), with three safe methods supported by reasoning about their guards and three unsafe methods with concrete witnesses. See [guard methodology and raw results](GUARDS_LOOPS_AND_COMPARISON.md). The second is the 18 JPAMB array methods in the [saved comparison](results/syntactic-domain-comparison.csv). Eight have at least one declared out-of-bounds case; the other ten merely have no such declared case. They are **not established to be safe for all inputs**. The two corpora differ in how their expected outcomes are established; do not combine their counts.

| Corpus and rule | Safe or no declared error: warnings | Unsafe or declared error: warnings |
| --- | ---: | ---: |
| Guards: syntactic | 3/3 safe | 3/3 unsafe |
| Guards: sign+interval | 0/3 safe | 3/3 unsafe |
| Guards: union | 3/3 safe | 3/3 unsafe |
| Guards: intersection | 0/3 safe | 3/3 unsafe |
| JPAMB: syntactic | 6/10 no declared error | 8/8 declared error |
| JPAMB: sign+interval | 2/10 no declared error | 8/8 declared error |
| JPAMB: union | 6/10 no declared error | 8/8 declared error |
| JPAMB: intersection | 2/10 no declared error | 8/8 declared error |

The syntactic analyzer warned on every method where sign+interval warned in both corpora. Therefore union reproduces the syntactic warnings and intersection reproduces the abstract warnings. On the guarded corpus, union adds three false alarms without identifying an additional unsafe method. On the JPAMB corpus, it adds four warnings on methods without a declared bounds error, but their actual all-input safety is not established. There was no additional detection of the eight declared error methods. Intersection yields no observed improvement either. This is evidence against these two simple method-level combinations on these cases, not evidence that all forms of integration are useless. In particular, intersection could suppress a real warning on other programs; neither analyzer's soundness is established here.

The saved JPAMB syntactic report and abstract reports were collected separately; the abstract reports predate the later array-length widening fix. Their exact source and command provenance are recorded in [syntactic analysis evidence](SYNTACTIC_ARRAY_ANALYSIS.md), [syntactic-working-tree.patch](results/syntactic-working-tree.patch), and [main-60818](results/main-60818/). The guarded results were collected together after the fix, with revision and patch recorded in [guard evidence](GUARDS_LOOPS_AND_COMPARISON.md). Consequently this is a comparison of those saved runs, not a fresh controlled timing benchmark or a guarantee about all current predictions.

## Reproduce the comparison

From the repository root, with Python 3:

```sh
python3 evidence/proposal/compare_syntactic_combination.py
solutions/syntactic/.venv/bin/python -m pytest solutions/syntactic/tests -q
```

The first command recomputes the comparison from the saved predictions, checks for incomplete or unexpected prediction values, and prints each method and totals. Its saved [output](results/syntactic-combination/comparison.log) contains all 24 rows. To regenerate the underlying analyzer results, follow the commands and dependencies in the two linked evidence documents. The [test output](results/syntactic-combination/syntactic-tests.log) records 36 passing syntactic tests. The [revision](results/syntactic-combination/revision.txt) is the checkout used for this comparison; the raw analyzer runs have their own revision and patch records as described above.
