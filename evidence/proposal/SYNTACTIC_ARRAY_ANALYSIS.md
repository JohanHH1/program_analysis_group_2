# Syntactic array analysis

The Tree-sitter analyzer in [syntactic_treesitterB.py](../../solutions/syntactic/src/syntactic_treesitterB.py) inspects the source of one requested Java method. It identifies array accesses and writes their locations to stderr. It emits JPAMB predictions on stdout. It is a separate syntactic entry point and does not feed its findings into the abstract analyzer or boundary-test generator.

## Running it

From the repository root:

```sh
uv sync --directory solutions/syntactic
source solutions/syntactic/.venv/bin/activate
export PYTHONDONTWRITEBYTECODE=1
syntactic-treesitter-b 'jpamb.cases.Arrays.getElementAtInputIndex:(I)I'
python -m pytest solutions/syntactic/tests -q
```

The analyzer recognizes array initializers such as `int[] a = {1, 2}` and simple one-dimensional `new int[5]` allocations. It recognizes literal integer indices, unchanged integer locals initialized to constants, integer parameters as unknown intervals, and a recognized variable plus an integer constant. Reassigned or shadowed names are treated conservatively. A possibly out-of-bounds or unknown index produces `out of bounds;maybe`. A known unsafe constant index produces `out of bounds;found`, and known safe accesses or no syntactic accesses produce `out of bounds;not-found`.

This is a source-pattern analysis. It does not follow branch conditions, prove reachability, analyze called methods, track arbitrary assignments or aliases, resolve every scope, or model arbitrary index expressions such as multiplication. An unknown array length or unsupported expression produces `maybe` for an observed access. Consequently, a guarded access may still produce `maybe`, and `found` is a syntactic classification rather than a confirmed concrete execution. Java overflow and general program semantics are not modeled. The output is not a guarantee that a method is safe on every execution.

## Evidence

The saved [syntactic tests](results/syntactic-tests-current.log) show 36 passing tests. They include the four proposal-related array methods, a guarded safe method, unknown expressions, local reassignment, and protection against borrowing array lengths from another method. The [example output](results/syntactic-array-examples.log) shows the four methods and guarded `safeExample` as `maybe`, while known constant safe and unsafe examples report `not-found` and `found`.

The following command compares the syntactic JPAMB report with the previously recorded post-merge sign, interval, and combined reports:

```sh
jpamb analyse --report syntactic.sexp syntactic-treesitter-b
python evidence/proposal/compare_syntactic_domains.py \
  syntactic.sexp \
  evidence/proposal/results/main-60818/main-60818-sign.sexp \
  evidence/proposal/results/main-60818/main-60818-interval.sexp \
  evidence/proposal/results/main-60818/main-60818-sign+interval.sexp
```

The [comparison CSV](results/syntactic-domain-comparison.csv) covers the 18 declared array methods. `maybe` and `found` express JPAMB prediction categories. The case outcomes are observed examples, not proof of all-input safety. The comparison describes the predictions; it does not establish false-positive rates or demonstrate that the syntactic analyzer is integrated into the abstract pipeline.

The current source and tests were uncommitted when the output was recorded. The [patch](results/syntactic-working-tree.patch) records the changes relative to the commit in [revision](results/syntactic-revision.txt). The JPAMB report and log are saved alongside the other proposal results.
