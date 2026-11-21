# Static analysis: sign, interval, and their reduced product

Run commands from the repository root using its Python environment:

```sh
source .venv/bin/activate
jpamb analyse static-analysis
```

The default domain is `SignIntervalList`, which combines sign, interval, and
array information. Run the full analysis without setting an environment
variable:

```sh
jpamb analyse static-analysis
```

Select a baseline explicitly when you want to compare domains:

```sh
JPAMB_DOMAIN=sign jpamb analyse static-analysis
JPAMB_DOMAIN=interval jpamb analyse static-analysis
JPAMB_DOMAIN=combined jpamb analyse static-analysis
```

The same selection applies to traces. A value such as `{+}@3:3` means that both
components describe the same integer: positive, and exactly 3.

`SignIntervalList` combines the existing sign-interval scalar domain with
allocation-site references and an abstract array heap.
Integer arithmetic and interval notation retain their existing behavior.
For example:

```sh
JPAMB_DOMAIN=list static-interpreter 'jpamb.cases.Arrays.arrayInBounds:()V' '()' 20
```

Array values appear as `{+}@1:inf#list(len=2:2; elem=0:1; items=[0:0, 0:1])`.
Here the reference is non-null, the length is exactly two, and each item is an
interval. Traces read the current heap, so stores are visible through aliases.
Exact lengths up to 64 retain per-index intervals; larger or unknown lengths
use an element summary. Stores join with previous contents because allocation
sites may represent multiple concrete objects. Calls conservatively forget
array contents while preserving lengths.

The list domain widens moving bounds on backward edges to stabilize loops.
It remains nonrelational: `binarySearch` and accumulation loops can report extra
possible outcomes. Java integer overflow is not modeled by the existing scalar
interval arithmetic. Unsupported instructions still raise an error, and an
analysis budget cutoff reports unknown possibilities rather than absence of
errors. This is an experimental Java integer/character array abstraction;
it does not model `java.util.List` operations.


## Tests and limitations

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=solutions/static/src python -m pytest solutions/static/tests -q
```
