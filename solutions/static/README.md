# Static analysis with sign, interval, and array domains

Run from the repository root with the static solution's environment on your path.

```sh
source solutions/static/.venv/bin/activate
jpamb analyse static-analysis
JPAMB_DOMAIN=list jpamb analyse static-analysis
```

Set `JPAMB_DOMAIN` for either `jpamb analyse` or `jpamb interpret --abstract`.
Each row selects a distinct analysis.

| Selector | Integer locals and stack | Array tracking |
| --- | --- | --- |
| `sign` | Signs | Existing length tracking |
| `interval` | Intervals | Existing length tracking |
| `list-only` | Exact constants or unknown | List heap |
| `sign+interval` (also `combined`, the default) | Reduced sign/interval product | Existing length tracking |
| `sign+list` | Signs | List heap |
| `interval+list` | Intervals | List heap |
| `sign+interval+list` (also `list`) | Reduced sign/interval product | List heap |

To run the same analysis and interpreter benchmarks for each subset:

```sh
for domain in sign interval list-only sign+interval sign+list interval+list sign+interval+list; do
  JPAMB_DOMAIN="$domain" jpamb analyse static-analysis
  JPAMB_DOMAIN="$domain" jpamb interpret --abstract static-interpreter
done
```

For a quick comparison on one method, run

```sh
JPAMB_DOMAIN=combined static-analysis 'jpamb.cases.Arrays.arrayContentAboveMinus13:()V'
JPAMB_DOMAIN=list static-analysis 'jpamb.cases.Arrays.arrayContentAboveMinus13:()V'
```

Both report `ok;maybe`. The assertion checks that each element is at least
−13. Tracking the stored values changes `assertion error;maybe` to
`assertion error;no`.

## What the list heap tracks

`ListValue` models one-dimensional Java integer and character arrays.
It records a length interval and an interval covering all element values.
For an exact length up to 64 it also tracks each slot. Each list-enabled
domain pairs its selected scalar representation with possible array identities.
Concrete input arrays have identities by parameter position. Allocations use the
bytecode instruction as their identity, so repeated allocations there share
one summary. Aliases read and write that summary. Stores join the new value
with previous contents. Calls forget element contents on the caller's
continuation and retain lengths.

The heap uses intervals for lengths and elements in every list-enabled mode.
Stores convert the selected scalar to an interval. Bounds checks compare the
index with the heap length. Loads and `arraylength` convert a heap interval
back into the selected scalar representation. For example, loading an element
in `[2, 5]` gives unknown in `list-only`, positive in `sign+list`, and
`[2, 5]` in `interval+list`. List-only keeps an opaque non-null value for
references and uses constant propagation for integer bytecode. Joining
different integer constants produces unknown.

A trace shows the current heap summary alongside each known reference, e.g.

```sh
JPAMB_DOMAIN=list static-interpreter 'jpamb.cases.Arrays.arraySpellsHello:([C)V' "([C:'h','e','l','l','o'])" 100
```

With unknown inputs, references can be null and array contents and lengths
can be unknown. The analysis widens scalar values and known array-length bounds on backward edges, and list-enabled modes also widen heap summaries. Weak
stores, widening, and loss of relationships between indices and elements
can leave extra outcomes in loops such as `binarySearch`. Multidimensional
arrays and `java.util.List` operations are outside this model. Scalar
arithmetic inherits the existing domain's integer overflow limitations.

Run the static solution tests from the repository root with

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=solutions/static/src:src .venv/bin/python -m pytest solutions/static/tests -q
```

To run the compiled array corpus tests for a single list-enabled mode, use its
pytest parameter name (one of `ListOnly`, `SignList`, `IntervalList`, or
`SignIntervalList`). For list-only mode, run

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=solutions/static/src:src .venv/bin/python -m pytest \
  solutions/static/tests/test_arrays_integration.py -k 'test_built_array_case and ListOnly' -q
```

## Optional native fast path

From the repository root, with a C compiler, Make, and the json-c development
package installed (on Ubuntu, `libjson-c-dev`), run:

```sh
source solutions/static/.venv/bin/activate
make -C solutions/static/native
JPAMB_DOMAIN=sign+interval+list jpamb analyse solutions/static/build/static-analysis-native
```

Each invocation reads the requested class's decompiled bytecode. The C executable
handles a subset of the reduced sign/interval analysis, with or without the list
domain. It can track exact integers, unknown integer parameters, zero checks,
known array lengths and indices, and simple same-class static calls. It delegates
methods requiring array element values, general state joins or widening, and
unsupported instructions to the existing `static-analysis` on PATH. Other domain
selections also use Python. No service or precomputed predictions are needed.
Native methods print the six analysis predictions and omit Python's per-step
debug logging. Array reads needing bounds diagnostics use Python.

## Standalone C analysis

```sh
source solutions/static/.venv/bin/activate
make -C solutions/static/native
JPAMB_DOMAIN=sign+interval+list jpamb analyse solutions/static/build/static-analysis-c
```

The `static-analysis-c` executable reads decompiled class JSON, follows method
calls, and computes a fixed point in C. All seven domain combinations and the
`info` command run in a fresh process without Python. JPAMB still runs the
benchmark driver. For a single method:

```sh
JPAMB_DOMAIN=list solutions/static/build/static-analysis-c 'jpamb.cases.Arrays.arrayContentAboveMinus13:()V'
```

The C analyzer accepts unknown method inputs. For concrete inputs and
step-by-step traces, use the existing `static-interpreter`. C tracks up to 64
array slots per allocation, as in the Python list domain. Resource limits are
96 local and stack slots each, 24 allocation sites, and one million worklist
steps. Finite arithmetic endpoints must have magnitude below 2^52. Exceeding
a limit exits with an error. In interval modes without list tracking, the C
implementation widens after 16 back-edge joins to terminate ascending loops.
This can lose precision on longer bounded loops.

## Testing array boundaries

Install the static solution and its dynamic interpreter dependency with
`uv sync --directory solutions/static`. To analyze an unknown integer input
against a non-null array of a chosen length and execute the boundary candidates:

```sh
source solutions/static/.venv/bin/activate
JPAMB_DOMAIN=list static-analysis --array-length 3 'jpamb.cases.Arrays.getElement:([II)I'
```

The analysis predictions appear on stdout. Candidate inputs and their concrete
execution results appear on stderr. The supported input shapes are one integer
or an integer array followed by an integer. The analyzer recognizes an index
that is the integer input, that input plus one, or the input multiplied by an integer constant. Multiplication candidates that overflow a Java integer are excluded. A zero multiplier makes the index constant.

For a possible array-read or array-write error, stderr includes the index and array length,
a description of the possible cause, and a suggested bounds check. It also
explains when the input shape, index expression, or unknown array length prevents
boundary test generation. Concrete tests report their outcome, whether they
reached the access, and whether they confirmed an out-of-bounds error. An
unsupported instruction or a step limit appears as the concrete test outcome.

The documented Python analysis and boundary-testing scope, including supported
inputs, bytecode operations, and limitations, is in
[Supported Java subset](../../evidence/proposal/SUPPORTED_JAVA_SUBSET.md).
