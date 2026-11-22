# Supported Java subset for the Python analyzer

This document describes the Python `static-analysis` and `static-interpreter` code on the revision in [supported-subset-revision.txt](results/supported-subset-revision.txt), together with the uncommitted source changes in [supported-subset-working-tree.patch](results/supported-subset-working-tree.patch). It defines the scope used for the proposal. Behavior is limited to the bytecode paths and domain operations implemented by the tool, and it is not a guarantee of correctness for every Java program in this scope. The standalone C executable has different capabilities and limits, described in the [static README](../../solutions/static/README.md).

## Entry points and inputs

The analyzer reads the repository's decompiled JVM bytecode for a method. The normal `static-analysis` command analyzes unknown inputs. It initializes each method parameter to the selected scalar domain's top value. For unknown references, null remains possible. The initialization and command entry points are `initialstate` and `analyse` in [static.py](../../solutions/static/src/static.py).

The abstract interpreter entry point `static-interpreter` can also initialize concrete boolean and integer arguments, one-dimensional integer or character arrays, and strings through `jpamb.Input`. With list tracking, concrete integer and character array elements and their length are represented in the list heap. This does not imply full Java string or object semantics.

For unknown `(int[], int)` input, `static-analysis --array-length N` sets the first argument to a non-null integer array of length `N`, leaving the integer unknown. The CLI requires a static method of that shape and a nonnegative length.

## Abstract analysis

Seven domain configurations are available: `sign`, `interval`, `list-only`, `sign+interval`, `sign+list`, `interval+list`, and `sign+interval+list`. `combined` aliases `sign+interval`, and `list` aliases `sign+interval+list`. The scalar representations and selector are in [abstractions.py](../../solutions/static/src/abstractions.py) and `selected_domain` in [static.py](../../solutions/static/src/static.py).

The implemented transfers in `manystep` cover the following, subject to the operand and domain restrictions in that function:

- Integer constants, local loads and stores, increment, negation, and the arithmetic operations implemented by each scalar domain.
- Integer comparisons, conditional branches, jumps, and worklist joins. Backward edges use widening.
- One-dimensional integer array allocation, reads, writes, and length; list-enabled modes also allocate and store character arrays. Array loads accept integer or character types, though the concrete boundary executor has narrower support.
- Null checks associated with supported array operations and virtual calls.
- Returns, the assertion-disabled static field, creation of an assertion error, single-word duplication, and the implemented cast transfer.
- Static and virtual calls through approximate transfer rules. Static calls analyze a callee and use an unknown integer result or a void continuation. Virtual calls use a null check and approximate results. Heap contents are forgotten after calls where applicable.

List-enabled modes track a length interval, an interval summarizing element values, and up to 64 indexed slots for arrays of known exact length. Stores are weak updates. Allocation sites summarize repeated allocations. Widening and joins can lose relationships between variables, indices, and array contents.

These transfers are not a complete JVM implementation. Unsupported instructions raise an error. The analyzer assumes assertions are enabled and models creation of `AssertionError` as an assertion outcome. Casts and calls use the approximations above. Multidimensional arrays, `java.util.List`, arbitrary fields, object construction, and general exception behavior are outside the implemented array model.

## Boundary generation and concrete execution

The finding and generator code is `ArrayLoadFinding`, `integer_input_slot`, `index_input_transform`, `boundary_inputs`, and `run_boundary_tests` in [static.py](../../solutions/static/src/static.py). Supported method shapes are a static method with one integer parameter, or one integer-array parameter followed by one integer parameter. Concrete array-argument tests need a supplied array length. The generated array is filled with zeroes.

The recognized index forms are the integer input directly, `input + 1`, and multiplication of the input by an integer constant in either operand order. The code also recognizes a single assignment to an index local under its conservative write and branch checks. An exact supported array length is required. Multiplication by zero has no input-dependent boundary. Candidates and their calculated indices must fit Java's signed 32-bit integer range, so wraparound-driven boundary cases are not generated.

The concrete execution used to check candidates is `initial` and `step` in [dynamic.py](../../solutions/dynamic/src/dynamic.py). It supports a subset of the abstract analyzer's instructions, including the integer array operations used in the proposal examples. Unsupported instructions are reported in the individual test outcome. The default concrete test limit is 100 steps. A confirmed bounds error requires the concrete execution to reach the reported instruction and fail there.

Integer arithmetic is a material limitation. The abstract interval arithmetic uses mathematical integers. Concrete `dynamic.binary` uses Python integer arithmetic and Python division/remainder, which can differ from Java for overflow and negative operands. Consequently, generated concrete results that rely on those differences are not established Java results. The multiplication candidate filter only avoids overflow in its recognized expression; it does not prove that every earlier program operation avoids overflow.

## Reproduction and evidence

From the repository root, install the static environment and run:

```sh
uv sync --directory solutions/static
source solutions/static/.venv/bin/activate
export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=solutions/static/src:src
python -m pytest solutions/static/tests/test_static.py \
  solutions/static/tests/test_sign_interval.py solutions/static/tests/test_lists.py \
  solutions/static/tests/test_arrays_integration.py -q
JPAMB_DOMAIN=sign+interval+list static-analysis --array-length 5 \
  'jpamb.cases.Arrays.getElement:([II)I'
```

The saved [focused test output](results/supported-subset-tests.log) reports 284 passing tests. The [domain run output](results/supported-subset-domains.log) shows the five-element example completed in all seven configurations. The saved [stdout](results/supported-subset-example.stdout) and [stderr](results/supported-subset-example.stderr) show the all-three-domains findings and concrete boundary results. These tests demonstrate the exercised cases; they do not cover all combinations of bytecodes or prove termination or soundness.

The broader [proposal evidence guide](README.md) records previous domain comparisons, timeouts, finding audits, and commands.
