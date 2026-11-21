# Static analysis with sign, interval, and array domains

Run from the repository root with the static solution's environment on your path.

```sh
source solutions/static/.venv/bin/activate
jpamb analyse static-analysis
JPAMB_DOMAIN=list jpamb analyse static-analysis
```

The default is `combined`, the existing sign/interval reduced product.
Set `JPAMB_DOMAIN` to `sign`, `interval`, `combined`, or `list` for analysis
or traces. To compare the outcomes for one method, run

```sh
JPAMB_DOMAIN=combined static-analysis 'jpamb.cases.Arrays.arrayContentAboveMinus13:()V'
JPAMB_DOMAIN=list static-analysis 'jpamb.cases.Arrays.arrayContentAboveMinus13:()V'
```

Both report `ok;maybe`. The assertion checks that each element is at least
−13. Tracking the stored values changes `assertion error;maybe` to
`assertion error;no`.

## What list mode tracks

`ListValue` models one-dimensional Java integer and character arrays.
It records a length interval and an interval covering all element values.
For an exact length up to 64 it also tracks each slot. `SignIntervalList`
wraps the existing scalar domain with possible array identities. Concrete
input arrays have identities by parameter position. Allocations use the
bytecode instruction as their identity, so repeated allocations there share
one summary. Aliases read and write that summary. Stores join the new value
with previous contents. Calls forget element contents on the caller's
continuation and retain lengths.

The analyzer checks the scalar index against the array length. Stores copy
the scalar value's interval into the heap. Loads and array lengths turn the
resulting interval back into a sign/interval value for arithmetic and branches.
A trace shows the current heap summary alongside each known reference, e.g.

```sh
JPAMB_DOMAIN=list static-interpreter 'jpamb.cases.Arrays.arraySpellsHello:([C)V' "([C:'h','e','l','l','o'])" 100
```

With unknown inputs, references can be null and array contents and lengths
can be unknown. List mode widens growing bounds on backward edges. Weak
stores, widening, and loss of relationships between indices and elements
can leave extra outcomes in loops such as `binarySearch`. Multidimensional
arrays and `java.util.List` operations are outside this model. Scalar
arithmetic inherits the existing domain's integer overflow limitations.

Run the static solution tests from the repository root with

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=solutions/static/src:src .venv/bin/python -m pytest solutions/static/tests -q
```
