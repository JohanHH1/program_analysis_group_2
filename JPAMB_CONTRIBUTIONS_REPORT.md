# What Group 2 Added to JPAMB

## Scope and comparison

This report compares the current group checkout (`main`, commit `7746788`, 21 November 2026) with the `main` branch of the original [JPAMB repository](https://github.com/kalhauge/jpamb) as checked on the same date (commit `79bbc8c`). JPAMB is the Java Program Analysis Micro Benchmarks framework: it supplies the Java cases, bytecode format and interpreter interface, benchmark annotations, CLI, and scoring/evaluation harness. Those existing facilities are the starting point for this work, not contributions by Group 2.

The group's main addition is a prototype for analyzing array-index bounds using numeric abstract interpretation, with a separate Java source-analysis prototype and a beginning of boundary input generation. The work is spread across the static and syntactic solution packages and a small set of additional benchmark cases.

## Implemented contributions

### 1. Interval and combined sign–interval domains

The original static solution used sign information. Group 2 extended the abstraction code with an interval domain and a reduced product of sign and interval information. The interval domain represents finite or unbounded ranges and implements lattice operations, comparisons, branch assumptions, and arithmetic. The reduced product shares information between components; for example, a positive sign can remove zero from an interval, and an interval entirely above zero can remove non-positive signs.

The static interpreter can select `sign`, `interval`, or `combined` through `JPAMB_DOMAIN`, defaulting to the combined domain. The interpreter uses the same selection for its trace and analysis interfaces. This gives the project a way to compare the sign-only, interval-only, and combined abstractions within JPAMB. See [abstractions.py](solutions/static/src/abstractions.py) and [static.py](solutions/static/src/static.py).

### 2. Branch refinement in the bytecode abstract interpreter

The interpreter now refines abstract values along feasible conditional branches. It tracks which local a loaded stack value came from, so a condition can narrow the matching local and its live stack aliases. Provenance is discarded when values merge incompatibly or a local is overwritten. This makes branch checks such as `input >= 0` useful to later analysis, instead of simply exploring both edges with the original range.

The `analyse()` worklist is processed until it becomes empty. This is a fixed-point iteration for executions that converge; the implementation does not include a general interval widening operator, so the code does not guarantee termination for every loop.

### 3. Abstract array lengths and bytecode bounds findings

The abstract state now carries array-length information alongside array references in locals and on the operand stack. The bytecode transfers retain lengths through array creation, local loads/stores, `arraylength`, and method arguments where a concrete array input supplies its length. Array reads and integer-array writes compare the index range against zero and the known length. The analysis can report possible null-pointer and out-of-bounds outcomes; array-read findings also retain the instruction location, abstract index, and known length.

This work is in [static.py](solutions/static/src/static.py). It supports a useful subset of bytecode cases; it is not a general Java heap or alias analysis. For an unknown array length, the interpreter uses only a nonnegative length fact, which limits upper-bound precision.

### 4. A separate Tree-sitter array-access analyzer

Group 2 added a Tree-sitter Java pass that locates array accesses and records their source positions. It extracts lengths from array initializer literals and intervals for integer parameters and constant local declarations. It recognizes constant indexes, known variables, and a narrow `variable + constant` expression, then classifies accesses as `safe`, `unsafe`, `maybe`, or `unknown` against the extracted length.

The analyzer is exposed as `syntactic-treesitter-b`. It is a separate source-level pass: its facts are not currently shared with the bytecode abstract interpreter. Its limited expression and length extraction means it does not establish safety for arbitrary Java code. See [syntactic_treesitterB.py](solutions/syntactic/src/syntactic_treesitterB.py) and [test_treesitterB.py](solutions/syntactic/tests/test_treesitterB.py).

The regex-based syntactic solution was also extended with pattern checks for array accesses and other behaviors. It is a coarse text heuristic and should be treated as an exploratory solution, not as the main bounds analyzer or as a reliable Java parser. The Tree-sitter pass is the stronger source-level contribution.

### 5. Expanded concrete interpreter support

The dynamic solution was extended beyond its earlier small instruction subset. It now handles additional arithmetic and comparisons, branches, local loads and stores, increments, duplicate stack values, integer arrays, array length and accesses, and integer-to-short casts. This allows more of the array and control-flow examples to execute through the JPAMB interpreter protocol. This is concrete execution support; it does not make the runner a coverage-guided fuzzer or generate analysis-directed tests. See [dynamic.py](solutions/dynamic/src/dynamic.py).

### 6. Array-bound benchmark examples

The group added six annotated methods in [Arrays.java](cases/jpamb/cases/Arrays.java):

- `safeExample` and `unsafeExample` contrast a `< length` guard with a `<= length` off-by-one error.
- `varOutOfBounds` indexes a literal array through `i + 1`.
- `getElement` indexes a supplied array through `input + 1`.
- `getElementAtInputIndex` indexes a literal array directly with an input.
- `getElementAtDoubledIndex` indexes through `input * 2`.

These annotated cases provide concrete examples for safe and unsafe accesses and for a few simple index expressions. They are hand-written benchmark cases, not a broad or independently validated benchmark suite. The checkout also changes annotations in `Dependent.java`; those changes are unrelated to the array-analysis contribution and should be documented separately if they remain in the final submission.

### 7. Abstraction and analyzer tests

The solution adds interval lattice and arithmetic tests, tests for the reduced product, and tests for branch-refinement provenance and domain selection. Tree-sitter tests cover access and length extraction, source locations, supported index expressions, and the safe/unsafe/maybe/unknown classifications. These tests provide implementation checks; they do not by themselves establish soundness for all Java programs or measure analysis quality on a representative corpus.

## Early boundary-input prototype

The latest commit adds an `ArrayLoadFinding` record and a `boundary_inputs()` helper. When the analysis finds an array-read bounds issue, `analyse()` can print the access evidence and candidate boundary values. The helper currently only handles the hard-coded `unsafeExample` method with a known fixed length; it returns the canonical candidates `-1`, `0`, `length - 1`, and `length`.

This is an initial prototype, not a completed analysis-guided testing pipeline. The candidates are printed as “not executed”; the code does not derive inputs by inverting the index expression, run the candidates, or report whether execution reproduces the exception. The candidate set is not yet filtered by the method's branch conditions. Therefore the proposal's broader claim of automatically generating and concretely confirming boundary tests should be presented as planned work unless later code adds and demonstrates those steps.

## What should not be attributed to the project

Group 2 builds on JPAMB's existing benchmark framework, command-line tools, bytecode/ JVM support, annotations, baseline cases, and evaluation protocol. The original repository already contained dynamic and syntactic solution packages; the group's contribution is the extensions described above, not those packages themselves.

The current dynamic random-analysis routine makes a small fixed set of deterministic random attempts. It has no coverage feedback and is not a coverage-guided fuzzer. The project has not implemented concolic execution, an SMT solver, a general relational numeric domain, or a general Java array heap model. These are possible comparisons or future extensions, not current accomplishments.

The checkout also contains JPAMB framework/version changes from the `5c50d81` “Apply jpamb PR 72 staging 0.9.0” sync, as well as small local differences in framework files such as `src/jpamb/__init__.py` and `src/jpamb/case.py`. They should be reviewed as framework maintenance or synchronization, not presented as the array-analysis research contribution without separate evidence of authorship and intent.

## Important limitations for the final paper

- The interval operations explicitly use mathematical integers; JVM 32-bit integer overflow is not modeled in interval arithmetic.
- The worklist has no general widening, so fixed-point termination is not guaranteed for arbitrary interval loops.
- The Tree-sitter analyzer supports only a narrow set of source forms and does not consume the bytecode analyzer's branch-refined states.
- Array information is limited; unknown lengths reduce the precision of upper-bound checks, and array-read findings are the ones retained for reporting.
- Boundary candidates are currently hard-coded to one method and are not executed.
- The added methods are a small, constructed evaluation set. They demonstrate targeted examples but do not support general accuracy or scalability claims.

## Evidence files

- Abstract domains and bytecode analysis: [abstractions.py](solutions/static/src/abstractions.py), [static.py](solutions/static/src/static.py), [static tests](solutions/static/tests/)
- Source-level analyzer: [syntactic_treesitterB.py](solutions/syntactic/src/syntactic_treesitterB.py), [Tree-sitter tests](solutions/syntactic/tests/test_treesitterB.py)
- Concrete execution: [dynamic.py](solutions/dynamic/src/dynamic.py)
- Added array cases: [Arrays.java](cases/jpamb/cases/Arrays.java)
- Project's stated goal: [current proposal](Detecting_Unsafe_Input_Handling_in_Java_Through_Static_Analysis_and_Automated_Test_Generation.pdf)

