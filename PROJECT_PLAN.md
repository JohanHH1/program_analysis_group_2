# Project plan: interval-guided detection and boundary test generation

**Status date:** 2 November 2026  
**Primary source:** [Project proposal](Detecting_Unsafe_Input_Handling_in_Java_Through_Static_Analysis_and_Automated_Test_Generation-1.pdf)  
**Assessment and calendar:** [Official project page](https://courses.compute.dtu.dk/02242/project.html) and [Fall 2026 course schedule](https://courses.compute.dtu.dk/02242/)  
**Scope:** The existing JPAMB project layout and solution packages. This plan does not propose changing the professor's build, package, or CLI setup.

## 1. Project objective and claim

The proposal studies unsafe, input-dependent Java array indexing. The intended tool should identify a potentially invalid index, explain the range and access that caused the finding, generate candidate inputs near the unsafe boundary, and concretely check whether those inputs reproduce the exception. The evaluation compares interval analysis with sign analysis and unguided random testing.

Use a claim narrow enough for the implementation and corpus:

> For a defined subset of Java bytecode and a defined set of array examples, interval information combined with array-length and branch information can identify some input-dependent out-of-bounds accesses and generate concrete boundary inputs. We measure the detection, false-alarm, reproduction, and runtime tradeoffs against sign analysis and random testing.

Do not claim that array bounds analysis or static-analysis-guided test generation is generally new. Existing work directly addresses both. The contribution is the specific prototype, supported subset, and measured comparison.

## 2. Assessment and schedule constraints

The proposal allocates s235483 15 planned points over eight contributions: ISY 1, IBA 2, NAB 2, EST 2, EOP 1, PWP 3, PEX 1, and PRW 3. The planned total is 15, with eight nonzero contribution categories. The allocation is a planning target, not a guarantee of marks.

The full proposal split is:

| Student | ISY | IBA | NAB | EST | EOP | PWP | PEX | PDI | PRW | PMG | Total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| s235271 | 1 | 2 | 3 | 1 | 1 | 2 | 1 | 1 | 3 | 0 | 15 |
| s235225 | 1 | 2 | 3 | 1 | 1 | 3 | 1 | 1 | 2 | 0 | 15 |
| s235483 | 1 | 2 | 2 | 2 | 1 | 3 | 1 | 0 | 3 | 0 | 15 |
| s226898 | 2 | 1 | 2 | 1 | 2 | 2 | 1 | 1 | 0 | 3 | 15 |
| **Group allocation** | **5** | **7** | **10** | **5** | **5** | **10** | **4** | **3** | **8** | **3** | **60** |

This matrix gives useful coordination clues but does not name implementation owners. The proposal gives the largest ISY share to s226898; largest IBA shares are shared by s235271, s235225, and s235483; largest NAB shares are s235271 and s235225; EST and PWP are strongest for s235483/s235225; EOP and PMG are strongest for s226898; PRW is strongest for s235271/s235483. Confirm actual ownership rather than inferring it solely from point allocation.

The current Fall 2026 course page lists benchmark-suite freeze on **16 November**, paper due **30 November**, video and contribution table on **7 December**, and exams on 9–14 December. The contribution table is advisory. The page's suggested grade thresholds are 15 points across four contributions for Grade 10 and 20 across five for Grade 12; the proposal assigns each group member 15 and labels the suggested maximum Grade 10. Do not silently assume that more raw work changes that allocation: any redistribution belongs in the contribution sheet and should match actual evidence.

The proposal Gantt chart scheduled sign and interval analysis in October, abstraction integration and syntax analysis around late October/November, then unbounded analysis, examples, statistics, related work, and writing through November/December. On 2 November the implementation phase is already compressed. Parallelize writing, literature, corpus design, and evaluation preparation with code integration.

Separate course requirements from project points. The course page says the syntactic, dynamic, and static assignments are mandatory and each student needs an individual report. Confirm in Autolab now that all required submissions are accepted; the group project does not replace those requirements.

## 3. System map: what the components do

### Java cases and JPAMB benchmark

`@Case` annotations describe concrete inputs and expected behaviors. `uv run --active jpamb build` compiles the Java cases, extracts case data, documents the bytecode, and checks cases against Java. `uv run --active jpamb build --benchmark` is a separate step: it invokes `solution-dynamic-interpreter` on annotated cases and writes `target/stats/benchmark.sexp`, including observed outcomes and coverage. The benchmark file is what the later interpreter evaluation reads. Rebuild it after adding or changing cases.

The case annotations are finite examples and ground truth for those inputs. They do not themselves establish behavior for all possible inputs. For a generated input, run concrete execution to confirm the result.

### Concrete dynamic interpreter and random analysis

`solutions/dynamic/src/dynamic.py` has two interfaces:

- `interpret()` parses one method, one concrete input, and a step budget, then simulates JVM bytecode with a concrete stack, locals, and heap. This is the interpreter protocol used by JPAMB.
- `analyse()` is a simple randomized analysis. It currently tries ten deterministic inputs selected uniformly from a 32-bit integer range and reports observed behaviors. It is not a coverage-guided fuzzer and does not by itself provide repeated statistical runs or a per-input result log.

The dynamic interpreter is also used by benchmark generation, but benchmark generation and random analysis are different jobs. The random input helper currently calls `rand.randint(-(1 << 31), 1 << 31)`, whose upper endpoint is inclusive and therefore admits `2^31`, one value outside Java's signed `int` range. It only creates integer and Boolean arguments; it cannot currently generate array inputs for the existing two-argument `getElement(int[], int)` method. Either compare on the new single-integer methods or add array generation to the evaluation harness.

More generally, the dynamic helper uses Python arithmetic, so division/remainder and overflow semantics need checking before it is treated as a complete Java oracle. For the project corpus, keep arithmetic away from overflow unless it is the subject of a test, and confirm generated witnesses against the JVM when possible.

### Static abstract interpreter

`solutions/static/src/static.py` is currently sign-based. Its state maps bytecode program counters to abstract states containing locals and operand-stack values. Its worklist applies abstract transfers and joins states at the same program counter.

- `interpret()` emits a sequence of abstract-state steps. JPAMB's `interpret --abstract` adds the benchmark's `ALL` experiment. The flag selects that experiment; the supplied program still has to treat missing concrete values as unknown and run abstractly.
- `analyse()` runs the abstract analysis and answers JPAMB behavior queries. In the current file it has a 300-step cap; that is not evidence of a true fixed-point computation.

JPAMB `interpret` validates a trace against the benchmark's results and reached bytecode points. JPAMB `analyse` evaluates behavior predictions. These protocols should not be conflated with the project's richer warning and test-generation report.

### Current implementation gaps

`solutions/static/src/abstractions.py` defines `SignSet` and a skeletal `Interval`. The interval implementation is not used in `static.py`, whose state and transfers are hardcoded to `SignSet`. Interval `top`, join, meet, order, and membership remain TODOs. In addition, `abstract([])` currently returns `Interval(None, None)`, which would also be the natural top interval if `None` endpoints denote infinities. A distinct bottom representation is required.

The existing property-test helper `st_interval` has branches for unbounded intervals, but then unconditionally overwrites both endpoints with finite generated values. Consequently, the currently skipped interval poset/lattice tests would not exercise infinities even if unskipped. Replace or repair that strategy when the interval implementation is handed off, and include canonical bottom as a generated value.

The abstract state has no abstract heap or array-length map. Array allocation is reduced to a positive reference sign. Array length is currently approximated by a sign, and an array load can report `out of bounds` without a precise index/length relation. Scalar intervals alone therefore cannot establish whether an access is in bounds.

Branch transfers currently fork based on abstract comparison results; they do not refine the local interval along a branch. The current syntactic tree-sitter example locates a method and finds assertions; it does not yet report array accesses. The bytecode syntactic example also searches for assertions.

The existing array cases cover direct indexing, `input + 1`, and `input * 2`. Keep these as small sanity tests. Add at least one rare-path off-by-one defect and a guarded safe control for a credible precision and random-testing comparison.

## 4. Technical design and minimum vertical slice

### 4.1 Define the finding contract

The first end-to-end result should contain:

1. Method and access location (bytecode PC is acceptable for the first cut; source line is better when the syntax result can be mapped).
2. Index expression and abstract index interval.
3. Array length information and nullability when modeled.
4. Classification: safe, may be out of bounds, or definitely out of bounds.
5. Candidate method inputs and the concrete result of executing them.

For an array of length `L`, valid indexes satisfy `0 <= index < L`. Classify an interval `[lo, hi]` as safe if it is contained in `[0, L-1]`; definitely unsafe if `hi < 0` or `lo >= L`; otherwise possibly unsafe. Handle empty intervals separately.

### 4.2 Complete the scalar interval lattice

Agree on endpoint semantics before implementation: `None` as lower endpoint means negative infinity; `None` as upper endpoint means positive infinity. Choose and test a distinct canonical bottom. Implement membership, top, join, meet, and subset order, including bottom, top, equal, disjoint, nested, and one-sided-unbounded intervals.

Then implement the numeric operations needed by the bytecode subset. JVM `int` arithmetic wraps at 32 bits; treating it as unbounded mathematical integer arithmetic can be unsound near `Integer.MIN_VALUE` and `Integer.MAX_VALUE`. Until wraparound is modeled, either conservatively widen overflow cases to top or explicitly exclude them from the supported subset and corpus.

### 4.3 Integrate sign and interval information (NAB)

Use one product value, conceptually `SignSet × Interval`, in each local and stack slot. A join joins both components; a meet intersects both. Add a reduction step so one component can refine the other: interval `[1, 4]` implies positive, while a known positive sign can trim `[-4, 2]` to `[1, 2]`. This is integration; independently running both analyses and printing two outputs is not.

Update the abstract interpreter transfers to use the product. Do not try to rewrite the professor-owned JPAMB core; keep implementation changes in `solutions/static` and `solutions/syntactic`.

### 4.4 Model enough array information

The minimal useful model is an abstract array reference that carries nullability and an abstract length, plus an abstract heap that maps references to array metadata. At allocation, record the length; at array load/store, compare the index interval to that length. For the first slice, prioritize arrays allocated at a known fixed size in the method. External arrays require a declared or inferred length range; an unknown length cannot support precise boundary generation.

At branch edges, refine values from conditions such as `input >= 0`, `input < length`, and their negations. This lets a safe guard act as a negative control rather than a proposed fix. It also exposes the precision contribution in the proposal.

### 4.5 Make the analysis unbounded (IBA)

The current static analysis is capped at 300 worklist steps. Intervals admit long or infinite ascending chains, so simply removing the cap can fail to terminate on loops. Identify loop heads/back edges and apply widening there; consider a narrowing pass if widening loses a useful array bound. Record convergence and iteration counts. Include a loop that terminates at `array.length` and its `<=` off-by-one variant.

### 4.6 Generate boundary inputs from findings

An interval warning alone does not yield a method input. Preserve enough expression/provenance information to invert simple index expressions, or implement a backward constraint for the supported expression subset.

For `index = input + c`, solve the two unsafe conditions:

```text
input + c < 0       -> largest failing lower-side input is -c - 1
input + c >= L      -> first failing upper-side input is L - c
```

Also generate the adjacent valid inputs. For `L = 5`, `index = input + 1`, the valid input interval is `[-1, 3]`; boundary probes are `-2, -1, 3, 4`. Execute each candidate concretely and retain only confirmed witnesses in the result.

Start with direct and affine indexes. Multiplication and general expressions can follow if the transfer and inverse mapping are reliable. Do not claim general synthesis from an interval alone.

## 5. Corpus and fair evaluation

Use method-level labels for detection/false-alarm counts and input-level labels for reproduction. Do not count every annotation as an independent method when calculating precision.

### Corpus tiers

1. **Basic boundaries:** direct `array[input]`, offset `array[input + 1]`, and scaled `array[input * 2]` with known array lengths and explicit failing/valid endpoints.
2. **Control-flow precision:** a method guarded by valid bounds checks. It must not be flagged on the guarded access path.
3. **Off-by-one pair:** a safe `< length` loop and an otherwise identical `<= length` loop.
4. **Rare-path bug:** for an array of length five, enter a narrow branch for inputs `1_000_000..1_000_002` and access `array[input - 999_997]`. The first two inputs select indexes 3 and 4; the upper endpoint selects index 5. A boundary-guided analysis should identify the upper endpoint; a random sampler is unlikely to enter this branch.
5. **Easy bug:** retain a direct unguarded access. This is an honest case where full-range random input may find an error immediately.
6. **Optional infeasible path:** add only if branch refinement can establish the bad access is unreachable.

Use constructs the analyzer actually supports: integer values, integer arrays, small arithmetic, branches, array allocation/access, and simple loops. Defer complex calls and unsupported language features. Prefer single-integer-input methods for the initial random comparison because the current dynamic random harness cannot create array arguments.

### Baselines and controls

Compare sign analysis, interval analysis, reduced sign+interval, and random testing on the same methods and the same concrete execution budgets. Run random sampling under fixed documented input ranges and multiple seeds. The existing ten samples from all 32-bit integers are a starter baseline, not a statistically strong result. For short arrays they make an unguarded failure nearly certain; behind a narrow branch they make it nearly impossible. Show both types of case and report the sampling domain.

For each method, use a common budget ladder such as 10, 100, and 1,000 inputs, with repeated seeds (for example 30 campaigns if runtime permits). Store seed, budget, number of executions, elapsed time, candidate inputs, warning, and concrete behavior. Use median and interquartile range for time-to-failure; report hit rate over campaigns. Avoid claiming superiority from one random seed.

### Measures

- Detection: true-positive and false-negative unsafe methods.
- Precision: safe methods falsely flagged and precision among flagged methods.
- Reproduction: generated candidates that actually trigger `out of bounds`.
- Efficiency: tests and elapsed time until first reproduced failure.
- Analysis cost: static-analysis time and iterations, separate from concrete confirmation time.

Keep raw results in a small CSV and generate one summary table and one plot from it. Discuss corpus size, hand-built examples, input-domain choice, supported bytecode, and oracle limitations as threats to validity.

## 6. Related-work set (eight papers)

Divide the eight papers among the group; for each paper record its approach, evidence, limitation, and explicit difference from this project. Do not submit a bibliography-only list.

1. Étienne Payet and Fausto Spoto (2018), “Checking Array Bounds by Abstract Interpretation and Symbolic Expressions.” Closest static-analysis reference; uses richer constraints and symbolic expressions for array bounds. [Paper PDF](https://lim.univ-reunion.fr/staff/epayet/Research/Resources/ijcar18.pdf)
2. Martin Kellogg, Vlastimil Dort, Suzanne Millstein, and Michael D. Ernst (2018), “Lightweight Verification of Array Indexing.” Java array-safety type system; contrast certification/annotations with warning plus generated witness. [Paper and abstract](https://homes.cs.washington.edu/~mernst/pubs/array-indexing-issta2018-abstract.html)
3. Robert Feldt and Felix Dobslaw (2019), “Towards Automated Boundary Value Testing with Program Derivatives and Search.” Related boundary testing approach; compare search-based black-box boundary discovery with static range-guided generation. [Paper](https://arxiv.org/abs/1905.11198)
4. Domagoj Babić, Lorenzo Martignoni, Stephen McCamant, and Dawn Song (2011), “Statically-directed Dynamic Automated Test Generation.” Static findings guide dynamic generation toward suspected vulnerabilities. [Paper PDF](https://bitblaze.cs.berkeley.edu/papers/testgen-issta11.pdf)
5. Marcel Böhme, Van-Thuan Pham, Manh-Dung Nguyen, and Abhik Roychoudhury (2017), “Directed Greybox Fuzzing.” Target-directed input prioritization; useful contrast to a small boundary solver. [Paper PDF](https://mboehme.github.io/paper/CCS17.pdf)
6. Jonathan Metzman, László Szekeres, Laurent Simon, Read Sprabery, and Abhishek Arya (2021), “FuzzBench: An Open Fuzzer Benchmarking Platform and Service.” Reproducible fuzzer evaluation and benchmark practice. [DOI](https://doi.org/10.1145/3468264.3473932)
7. David Paaßen, Sebastian Surminski, Michael Rodler, and Lucas Davi (2021), “My Fuzzer Beats Them All! Developing a Framework for Fair Evaluation and Comparison of Fuzzers.” Highlights sensitivity to repetitions, run time, seeds, and configuration. [Paper](https://casa.rub.de/fileadmin/img/Publikationen_PDFs/2021_My_Fuzzer_Beats_Them_All_Developing_a_Framework_for_Fair_Evaluation_and_Comparison_of_Fuzzers_Publication_ClusterofExcellence_CASA_Bochum.pdf)
8. Marcel Böhme, László Szekeres, and Jonathan Metzman (2022), “On the Reliability of Coverage-Based Fuzzer Benchmarking.” Shows why coverage ranking and bug-finding ranking can disagree; supports measuring reproduced errors directly. [Paper PDF](https://mboehme.github.io/paper/ICSE22.pdf)

Use Cousot and Cousot's 1977 abstract-interpretation paper as a foundational theory citation, not necessarily one of the eight “recent papers” counted for PRW. [Paper page](https://cs.nyu.edu/~pcousot/COUSOTpapers/POPL77.shtml)

The proposal also cites two 2025 course-proceedings papers: “Leveraging Static Analysis for Better Fuzzer Performance” and “Assertion-Aware Analysis Framework.” Obtain the actual proceedings copies and confirm their citation details before treating them as accessible related work.

## 7. Point-aware work split for s235483

| Task | Allocation | Concrete deliverable | Dependency |
|---|---:|---|---|
| PRW | 3 | Read three of the eight papers and write comparison paragraphs; group reads all eight | None; start now |
| PWP | 3 | Own and revise roughly three substantive pages within the 10-page group limit | Results can be marked provisional until measured |
| PEX | 1 | Complete `input + 1` worked example plus a rare-path example with derivation and concrete witness | Basic interval and runner later validate it |
| EST | 2 | Protocol, labeled corpus, CSV schema, summary table, plot, interpretation, limitations | Final runs depend on integration |
| ISY | 1 | Array-access finding from syntax/bytecode, with method and location | Coordinate with tree-sitter owner |
| IBA | 2 | Worklist reaches fixed point with widening; loop evidence | Interval transfer functions |
| NAB | 2 | Reduced product of signs and intervals changes precision on a test | Interval domain and state integration |
| EOP | 1 | Profiled before/after runtime with reproducible improvement | Only after correctness and integration |

Fastest independent progress is PRW, PEX design, and EST setup. Do those while waiting; do not wait for the interval implementation to begin writing or design the measurements. The official formulas award PRW per related paper and PWP per paper page; quality still matters. EOP is five points per order-of-magnitude speedup at the contribution level, so do not claim it from an unmeasured cleanup.

For your immediate work order, finish three annotated literature notes first (PRW), then draft the evaluation protocol and page outline (EST/PWP), then polish the worked boundary example (PEX). These four outputs are largely independent of the interval code. A sensible paper ownership proposal is for you to lead the evaluation section (about 2–3 pages) and contribute about one page of related work, because those map directly to EST and PRW; confirm that split with the group before writing overlapping sections.

### Point opportunities outside the current proposal allocation

The current `Arrays.java` contains four added methods: `varOutOfBounds`, `getElement`, `getElementAtInputIndex`, and `getElementAtDoubledIndex`. The official course page lists EXB at one point per accepted method, up to five, and says new methods must be accepted into the benchmark suite before 16 November. This could be up to four group points if the methods are accepted in time. EXB is absent from the proposal's contribution table, so the group must agree on whether to claim it and how to allocate credit; local compilation alone does not prove course acceptance.

The proposal's core automatic test-generation goal may also overlap with NTS, worth up to ten points. The official description requires using analysis information to automatically build test programs more complex than a simple function call. Generating only an integer argument for an already-written method may not meet that wording. Treat NTS as a possible contribution only if the team implements and documents a genuinely analysis-guided, nontrivial test driver, and obtains agreement on the contribution table. Do not add this scope before the existing MVP works.

The assigned total of 60 exactly matches the proposal's listed maximum allocations across the named rows. The plan deliberately prioritizes completing those commitments. EXB and NTS are potential additions, not guaranteed “free points”; they require acceptance/implementation and a revised, evidence-based individual allocation.

## 8. Numbered execution plan and gates

### Step 1 — Today: verify submission and ownership status

Check Autolab for the three mandatory assignments, since each student needs their own accepted submission. Confirm the exact owners and handoff dates for interval operations and tree-sitter extraction. Agree on the minimal result fields in Section 4.1. **Exit:** no ambiguity about who supplies the next integration artifact or when.

### Step 2 — Nov 2–4: define the bounded MVP

Limit the first end-to-end path to integer inputs, fixed-size integer arrays, direct/affine indexes, branches, and one simple loop. Decide whether the first implementation tracks only arrays allocated inside the method. Freeze a list of supported bytecodes. **Exit:** written scope, test list, and data contract.

### Step 3 — Nov 2–8: progress independent contributions

Start the eight-paper reading matrix (three papers owned by you). A useful set for your allocation is Payet & Spoto (closest array analysis), Feldt & Dobslaw (boundary test generation), and either Paaßen et al. or Böhme et al. (fair evaluation). Draft the `input + 1` explanation, specify the rare-path example, and prepare an evaluation table template. Do not block these on code. **Exit:** first three literature notes and evaluation protocol ready for team review.

### Step 4 — By Nov 5: complete interval-domain API

The interval owner lands and demonstrates top, bottom, join, meet, membership, order, arithmetic, and boundary tests, including unbounded bounds, empty intervals, and Java integer edges. Repair the Hypothesis interval strategy so it actually generates unbounded and bottom values. Verify bottom differs from top. **Exit:** domain tests pass in the owner's environment and API is stable.

### Step 5 — By Nov 7: syntax result and source target contract

The tree-sitter owner reports array access expressions and method identity; include source span if available. If source-to-bytecode mapping is not ready, report bytecode PC as the MVP location and keep the mapping as a follow-up. **Exit:** one source case produces a machine-readable candidate access.

### Step 6 — By Nov 8: first end-to-end unsafe witness

Connect one method through detection, range classification, candidate input generation, and concrete confirmation. Use the five-element `input + 1` case: generate `-2` or `4`, then confirm an out-of-bounds behavior; also produce valid neighbors `-1` and `3`. **Exit:** saved output proves both the warning and the witness.

### Step 7 — Nov 9–12: array lengths, branch precision, and fixed point

Add abstract array length metadata; implement load checks against both index interval and length. Add one guarded-safe control. Integrate the product domain and demonstrate a case where sign+interval improves on sign alone. Add a loop pair and use widening at loop heads. **Exit:** no fixed step cap is required for the chosen loop corpus; safe control is not falsely reported.

### Step 8 — Nov 12–14: run benchmark build and case checks

Run from the repo root with the active environment:

```bash
uv run --active jpamb build
uv run --active jpamb build --benchmark
```

The first command regenerates compiled case data and checks annotated Java cases. The second regenerates benchmark results/coverage through the dynamic interpreter. Confirm each new method appears in `target/stats/cases.txt` and `target/stats/benchmark.sexp`. **Exit:** all new annotations have correct concrete labels and benchmark entries.

### Step 9 — By Nov 15: freeze project benchmark changes

Run focused cases and save the frozen corpus. Do not leave method additions until the official Nov 16 freeze. **Exit:** corpus version, methods, labels, and supported subset are recorded.

Also resolve whether the four added array methods qualify for EXB and who receives that credit. Make the acceptance step explicit; do not infer acceptance just because `jpamb build` succeeds locally.

### Step 10 — Nov 16–21: conduct matched evaluation

Run sign, interval, combined, and random approaches on the same corpus and budgets. Use multiple random seeds, the easy and rare-path cases, and both safe and unsafe methods. Save raw runs immediately. **Exit:** CSV contains enough information to reproduce every table and plot; no result is based on one random seed.

For each generated witness, run the exact method/input through a concrete interpreter and, for final claims, the JVM oracle. If using the existing JPAMB `build --test` path, make the witness a case annotation so the Java runner checks it; otherwise use a small harness that calls the Java runtime on the method/input. Do not rely on the static warning itself as proof of a real crash.

### Step 11 — Nov 18–22: profile EOP and finish PEX

Measure the full relevant analysis pipeline on the same machine before and after any optimization. Optimize only a measured bottleneck; report speedup and measurement spread. Finish one or two complete examples showing input, abstract propagation, finding, generated boundary input, and concrete confirmation. **Exit:** claims have before/after data and example witnesses.

### Step 12 — Nov 21–26: write evaluation, related work, and theory

Write the interval lattice and fixed-point explanation; explain where sign precision is insufficient; state supported bytecode assumptions. Compare to the eight related papers and explain why the prototype is narrower. Produce metrics, figures, and threats to validity. **Exit:** every technical claim has a source, test, or measurement.

### Step 13 — Nov 27–29: independent review

Check that the question, method, examples, experiment, and conclusions agree. Re-run the frozen commands, validate no stale benchmark, audit every generated candidate against concrete behavior, and check ACM `acmsmall` format and 10-page limit. **Exit:** reproducible final report and a concise limitations section.

### Step 14 — Nov 30: submit the paper

Include the required appendix with data-availability and AI-use statements and references. Keep raw experiment data and generation instructions available to the group.

### Step 15 — Dec 1–7: presentation and contribution evidence

Prepare a five-minute video with a process diagram and two examples. Complete the individualized contribution table with files, commits, paper sections, experiments, and results supporting every allocated point. Submit by Dec 7.

### Step 16 — Before the oral exam

Each member should be able to explain: concrete versus abstract execution; the sign and interval lattices; join, meet, order, bottom, and widening; how branch refinement works; why array length must be modeled; how a warning becomes a test input; how the concrete oracle confirms it; random-baseline design; and threats to validity.

## 9. Fallbacks if a dependency slips

- **No array heap by Nov 8:** limit the first slice to fixed-length arrays allocated in-method; do not claim precision for arbitrary incoming arrays.
- **No source mapping by Nov 7:** emit method plus bytecode PC. Do not block the witness pipeline on a source-line mapping.
- **No general inverse expression solver by Nov 8:** support direct and `input + constant` expressions only and state that limit.
- **No interval loop convergence by Nov 12:** reduce the loop corpus, but do not claim IBA/unbounded analysis without a fixed-point/widening demonstration.
- **Random harness still minimal:** report the shipped ten-input baseline as a limited baseline, show its seed/input range, and avoid significance claims. Prefer adding repeated seeds before claiming comparative speed.
- **Team integration not stable by Nov 12:** freeze a working feature subset; use Nov 13–15 for correctness and benchmark rebuild, not new features.

## 10. Plan review checklist

Before calling the project complete, verify all of the following:

- The main claim matches what the prototype actually supports.
- There is array-length information at every access used to claim bounds precision.
- Branches refine intervals on each feasible edge.
- The loop analysis converges by a stated strategy, not a hidden iteration cap.
- Generated inputs are derived from findings and concretely confirmed.
- Random and guided techniques receive the same corpus and test budget, with multiple seeds.
- Easy cases and rare-path cases are both reported.
- Safe controls are used to measure false alarms; they are not presented as the proposed fix.
- Raw data regenerates every table and figure.
- Related work includes the closest array-bound and guided-test-generation work, and novelty is stated narrowly.
- Every point in the individualized sheet has a concrete artifact and the contribution remains individually attributable.
- No professor-owned setup or JPAMB core code was changed for the plan.
