# Longer related-work papers with a short reading plan

This is a companion to [the verified short-paper list](RELATED_WORK_CANDIDATES_VERIFIED.md). The papers below are all longer than seven published pages, but each is directly relevant to our implemented analyses or the proposal. The “suggested reading” is a focused subset; page estimates count what you should read, not the full paper length. Every paper has a free full-text link.

## Current project facts used here

The bytecode analyzer implements sign, interval, and reduced sign–interval abstractions, branch refinement, and limited array-length/bounds reasoning. A separate Tree-sitter pass finds array accesses and classifies a limited set from literal lengths and index expressions; it does not share branch-refined bytecode states. The concrete interpreter handles more bytecode, including integer arrays. The boundary-value helper is an incomplete, hard-coded prototype for one example: it prints candidate values without executing them to confirm failures. The dynamic analysis makes a small fixed set of random attempts without coverage feedback. We do not use fuzzing, concolic execution, SMT solving, a general relational numeric domain, or general widening. Those distinctions follow the current code and contribution report, not older planning notes.

## Closest papers

### 1. Checking Array Bounds by Abstract Interpretation and Symbolic Expressions

- **Citation and length:** Étienne Payet and Fausto Spoto, 2018, *International Joint Conference on Automated Reasoning (IJCAR)*, pp. 706–722 (**17 pages**). DOI: [10.1007/978-3-319-94205-6_42](https://doi.org/10.1007/978-3-319-94205-6_42).
- **Free full text:** [Author-hosted PDF](https://lim.univ-reunion.fr/staff/epayet/Research/Resources/ijcar18.pdf).
- **Why it relates:** It is a Java bytecode array-bounds analysis based on abstract interpretation. It adds symbolic expressions to its constraints so it can relate indices, arrays, and heap expressions more precisely.
- **They do X; we do Y:** **They:** use path-length information, symbolic expressions, and linear constraints to reason about bytecode array accesses. **We (implemented):** use sign, interval, and reduced sign–interval states with branch refinement and limited array-length tracking. **We (not implemented):** symbolic expressions and a relational constraint domain.
- **Suggested reading:** Introduction and motivating example; the core array/path-length abstraction; the soundness/result discussion. **About 6–8 pages** should convey the method and how it compares to ours; skip most proofs and detailed transfer-function derivations initially.
- **Difference to keep clear:** This is a substantially richer, formalized Java bytecode analysis; our analyzer is simpler and currently reports limited findings. The linked PDF is the complete conference paper.

### 2. Lightweight Verification of Array Indexing

- **Citation and length:** Martin Kellogg, Vlastimil Dort, Suzanne Millstein, and Michael D. Ernst, 2018, *ISSTA 2018*, pp. 3–14 (**12 pages**). DOI: [10.1145/3213846.3213849](https://doi.org/10.1145/3213846.3213849).
- **Free full text:** [Author-hosted PDF](https://kelloggm.github.io/martinjkellogg.com/papers/issta18-final.pdf).
- **Why it relates:** This is a Java array-index safety checker and is one of the closest comparisons to the project’s array-access findings.
- **They do X; we do Y:** **They:** use cooperating dependent type systems and programmer annotations to certify array accesses. **We (implemented):** infer limited numeric/index facts in bytecode and separately classify some source-level accesses. **We (not implemented):** dependent index types and annotation-based modular contracts.
- **Suggested reading:** Introduction; sections on lower bounds and upper bounds; evaluation summary. **About 5–6 pages.** Those sections show the checking method and its Java evaluation without requiring the full rule catalog.
- **Difference to keep clear:** The Index Checker is annotation-assisted and works at Java source level. It aims to certify safety; our project also seeks to identify unsafe cases and investigate candidate inputs.

### 3. Evaluating Design Tradeoffs in Numeric Static Analysis for Java

- **Citation and length:** Shiyi Wei, Piotr Mardziel, Andrew Ruef, Jeffrey S. Foster, and Michael Hicks, 2018, *ESOP 2018*, pp. 653–682 (**30 pages**). DOI: [10.1007/978-3-319-89884-1_23](https://doi.org/10.1007/978-3-319-89884-1_23).
- **Free full text:** [Author-hosted PDF](https://www.cs.umd.edu/~mwh/papers/jana-analysis.pdf) · [open-access publisher record](https://link.springer.com/chapter/10.1007/978-3-319-89884-1_23).
- **Why it relates:** It is a systematic study of numeric abstract interpretation for Java, with array-bounds checking as its evaluation task. It compares intervals and polyhedra along with heap, interprocedural, and context-sensitivity choices.
- **They do X; we do Y:** **They:** evaluate 162 configurations on DaCapo and study precision/runtime tradeoffs for array checks. **We (implemented):** compare sign, interval, and reduced sign–interval abstractions on JPAMB; our current analyzer is a much smaller bytecode-focused implementation.
- **Suggested reading:** Introduction; numeric-domain overview; the evaluation’s summary of precision/performance findings; conclusion. **About 7–9 pages.** You can skip detailed heap-abstraction definitions on a first pass unless the group later evaluates interprocedural behavior.
- **Difference to keep clear:** Their analyzer targets full Java programs and heap objects; our benchmark and implemented feature set are far narrower. They do implement widening, while we have no general widening.

### 4. A Class of Polynomially Solvable Range Constraints for Interval Analysis without Widenings

- **Citation and length:** Zhendong Su and David Wagner, 2005, *Theoretical Computer Science* 345, pp. 122–138 (**17 pages**). DOI: [10.1016/j.tcs.2005.07.035](https://doi.org/10.1016/j.tcs.2005.07.035). An earlier TACAS 2004 version is pp. 280–295 (**16 pages**).
- **Free full text:** [Author-hosted journal PDF](https://people.eecs.berkeley.edu/~daw/papers/range-tcs05.pdf).
- **Why it relates:** It directly studies interval range constraints and fixed-point solutions without the usual widening/narrowing approach. This gives a precise course-level alternative for discussing our worklist analysis and its lack of general widening.
- **They do X; we do Y:** **They:** give a polynomial-time algorithm for an identified class of integer range constraints and compute optimal solutions for that class without widening. **We (implemented):** propagate interval/sign facts through bytecode using our worklist; **we (not implemented):** use their constraint-solving algorithm or establish its assumptions for our transfer functions.
- **Suggested reading:** Introduction, the characterization of the supported constraint class, main algorithm/result, and conclusion. **About 5–7 pages.** The detailed proof can be deferred unless you plan to discuss the theorem formally.
- **Difference to keep clear:** This is a theoretical algorithm for a restricted class of range constraints, not a drop-in general replacement for widening in our analyzer.

### 5. Discovering Properties about Arrays in Simple Programs

- **Citation and length:** Nicolas Halbwachs and Mathias Péron, 2008, *PLDI 2008*, pp. 339–348 (**10 pages**). DOI: [10.1145/1375581.1375623](https://doi.org/10.1145/1375581.1375623).
- **Free full text:** [CiteSeerX PDF](https://citeseerx.ist.psu.edu/document?doi=bf476fe0df8745747d82d629ff9ea8c3d883bd64&repid=rep1&type=pdf).
- **Why it relates:** It applies abstract interpretation to arrays and uses interval partitions of array indices. It also exposes the extra precision required for properties involving array contents and loops.
- **They do X; we do Y:** **They:** partition one-dimensional arrays into symbolic intervals and infer relational properties about the values in those regions for restricted traversal programs. **We (implemented):** track limited array lengths and bounds, not general array-content properties.
- **Suggested reading:** Introduction, the array-partitioning idea, one worked example, and conclusion. **About 4–5 pages.**
- **Difference to keep clear:** The main target is array contents (such as sortedness or copy relations), not general out-of-bounds detection. The programs are restricted to simple loop traversals.

### 6. ABCD: Eliminating Array Bounds Checks on Demand

- **Citation and length:** Rastislav Bodík, Rajiv Gupta, and Vivek Sarkar, 2000, *PLDI 2000*, pp. 321–333 (**13 pages**). DOI: [10.1145/349299.349342](https://doi.org/10.1145/349299.349342).
- **Free full text:** [Free full-paper PDF](https://www.classes.cs.uchicago.edu/archive/2006/spring/32630-1/papers/p321-bodik.pdf).
- **Why it relates:** It concerns Java array bounds, but from a compiler/runtime optimization perspective. It is useful as an alternative technique for handling checks rather than reporting possible errors.
- **They do X; we do Y:** **They:** use demand-driven analysis over an SSA value graph to remove redundant runtime bounds checks; report an average 45% reduction on their benchmarks. **We (implemented):** analyze bytecode to classify limited array accesses and identify possible bounds issues; we do not rewrite code or remove checks.
- **Suggested reading:** Introduction, the sparse SSA graph algorithm, and evaluation summary. **About 4–5 pages.**
- **Difference to keep clear:** ABCD optimizes runtime checks and assumes a dynamic compiler context; our project is a static-analysis/tooling project.

## Boundary-value and test-input generation

### 7. Boundary Value Test Case Generation from Formal Specifications

- **Citation and length:** D. Mai, K. Periyasamy, and V. S. Alagar, 2013, *28th International Conference on Computers and Their Applications (CATA)*, pp. 51–58 (**8 published pages**). The linked author copy is 7 physical PDF pages.
- **Free full text:** [Author-uploaded full-paper PDF](https://www.researchgate.net/profile/Kasi-Periyasamy/publication/282131306_Boundary_Value_Test_Case_Generation_from_Formal_Specifications/links/59b9461f458515bb9c486546/Boundary-Value-Test-Case-Generation-from-Formal-Specifications.pdf).
- **Why it relates:** It derives boundary test cases from explicit formal specifications and dependent input constraints.
- **They do X; we do Y:** **They:** use specification pre/postconditions and Object-Z to derive nearby boundary values and then form tests. **We (incomplete prototype):** print a few values around one hard-coded array length without executing them. **We (proposed):** derive boundary candidates from static array/index facts.
- **Suggested reading:** Introduction, approach, and triangle-problem example. **About 4 pages.**
- **Difference to keep clear:** Their bounds and dependencies come from a formal specification; ours are intended to come from program analysis. The paper’s limited evaluation is a small case study.

### 8. Improving Failure Detection by Automatically Generating Test Cases Near the Boundaries

- **Citation and length:** Min Zhou, Xi Cheng, Xinrui Guo, Ming Gu, Hongyu Zhang, and Xiaoyu Song, 2016, *COMPSAC 2016*, pp. 164–173 (**10 pages**). DOI: [10.1109/COMPSAC.2016.137](https://doi.org/10.1109/COMPSAC.2016.137).
- **Free full text:** [Author-hosted PDF](https://cxcfan.github.io/pub/min_compsac16.pdf).
- **Why it relates:** It automatically searches for inputs near semantic boundaries and evaluates generated tests on Java programs. This is close to the proposal’s test-input goal.
- **They do X; we do Y:** **They:** use a memetic search algorithm with branch-distance and boundary-distance fitness, execute the candidates, and compare against ART/EvoSuite. **We (implemented):** have a small random-attempt baseline and a one-example candidate printer. **We (proposed):** use static index/length analysis to produce boundary candidates.
- **Suggested reading:** Method overview, fitness function, and main experiment/results. **About 5–6 pages.**
- **Difference to keep clear:** Their approach is search-based dynamic testing and executes candidates; our proposed approach is analysis-guided and currently does not execute the printed candidates. Their paper uses random/search methods; it is not evidence that our code uses fuzzing.

### 9. Boundary Value Exploration for Software Analysis

- **Citation and length:** Felix Dobslaw, Francisco Gomes de Oliveira Neto, and Robert Feldt, 2020, *ICST Workshops 2020*, pp. 346–353 (**8 pages**). DOI: [10.1109/ICSTW50294.2020.00062](https://doi.org/10.1109/ICSTW50294.2020.00062).
- **Free full text:** [arXiv PDF](https://arxiv.org/pdf/2001.06652).
- **Why it relates:** Introduces boundary-value exploration techniques that present candidate boundary inputs and visualizations. It is a direct conceptual match to the proposal’s candidate-generation goal.
- **They do X; we do Y:** **They:** use information-theoretic input/output distances to explore and identify candidate boundaries, then present results for tester inspection. **We (incomplete prototype):** print hard-coded length-adjacent values for one example. **We (proposed):** generate candidates from static array-length/index facts.
- **Suggested reading:** Introduction/definitions, the two exploration techniques, and conclusion. **About 4–5 pages.**
- **Difference to keep clear:** Their method is dynamic exploration/visualization and does not use our static bytecode facts. A candidate boundary is an exploration result, not automatically a confirmed failure.

### 10. Towards Automated Boundary Value Testing with Program Derivatives and Search

- **Citation and length:** Robert Feldt and Felix Dobslaw, 2019, *Search-Based Software Engineering (SSBSE 2019)*, LNCS 11664, pp. 155–163 (**9 proceedings pages**). DOI: [10.1007/978-3-030-27455-9_11](https://doi.org/10.1007/978-3-030-27455-9_11).
- **Free full text:** [arXiv record and PDF](https://arxiv.org/abs/1905.11198).
- **Why it relates:** Formalizes “program derivatives” as a way to quantify abrupt changes between nearby inputs and discusses using search for automated boundary testing.
- **They do X; we do Y:** **They:** propose black-box search guided by input/output distance as a boundary fitness measure. **We (proposed):** use static array length and index information to choose boundary candidates. **We (not implemented):** program-derivative scoring or search-based optimization.
- **Suggested reading:** Motivation, program-derivative definition, and illustrative example. **About 4–5 pages.**
- **Difference to keep clear:** This is a short research/position-style contribution with limited empirical evidence; the 2023 AutoBVA paper (#11) develops and evaluates the approach more fully.

### 11. Automated Black-Box Boundary Value Detection

- **Citation and length:** Felix Dobslaw, Robert Feldt, and Francisco Gomes de Oliveira Neto, 2023, *PeerJ Computer Science* 9, e1625 (**48-page complete PDF**). DOI: [10.7717/peerj-cs.1625](https://doi.org/10.7717/peerj-cs.1625).
- **Free full text:** [Open-access full PDF](https://peerj.com/articles/cs-1625.pdf) · [full-text HTML](https://pmc.ncbi.nlm.nih.gov/articles/PMC10702978/).
- **Why it relates:** This is the closest match to the proposal’s boundary-input goal. AutoBVA explores numeric input spaces, ranks pairs as boundary candidates, and evaluates the approach on curated programs and hundreds of Julia functions.
- **They do X; we do Y:** **They:** execute a system under test with sampled/searched inputs, use a program-derivative measure to identify candidate boundary pairs, and summarize them for humans. **We (incomplete prototype):** print a few candidates for one array example without executing them. **We (proposed):** derive array-index boundary candidates from static analysis.
- **Suggested reading:** Abstract and introduction; the AutoBVA method (program derivative, candidate exploration, and summarization); the main evaluation results; discussion/conclusion. **About 8–10 of 48 PDF pages.** This is longer, but the selected sections give a full grasp of how the candidate generator works and what it validated.
- **Difference to keep clear:** AutoBVA is a dynamic black-box input/output search. It does not share branch-refined states with a static bytecode analyzer. Its candidate output is for tester review; do not describe our unexecuted prototype as equivalent to their evaluated system.

### 12. Optimal Test Case Generation for Boundary Value Analysis

- **Citation and length:** Xiujing Guo, Hiroyuki Okamura, and Tadashi Dohi, 2024, *Software Quality Journal* 32, pp. 543–566 (**24 pages**). DOI: [10.1007/s11219-023-09659-9](https://doi.org/10.1007/s11219-023-09659-9).
- **Free full text:** [Open-access publisher article](https://link.springer.com/article/10.1007/s11219-023-09659-9).
- **Why it relates:** Defines a boundary-coverage-distance measure and develops algorithms for optimizing test inputs near identified boundaries. Its experiments compare boundary-oriented generation with random, adaptive-random, and concolic approaches.
- **They do X; we do Y:** **They:** assume boundary information/partitions and optimize the placement of an executed test set against those boundaries. **We (proposed):** first derive candidate values from static array/index facts, then would need to execute and evaluate them. **We (not implemented):** boundary-coverage optimization or concolic generation.
- **Suggested reading:** Introduction, boundary-coverage-distance definition, the three generation algorithms, experiment setup and headline results. **About 6–8 pages.**
- **Difference to keep clear:** The paper’s focus is optimizing coverage of known boundaries; our proposal also has to discover useful array-related boundaries from program analysis.

## Other highly relevant long matches with access limits

- **Carraybound: Static Array Bounds Checking in C Programs Based on Taint Analysis** (Fengjuan Gao et al., Internetware 2016, pp. 81–90, 10 pages; DOI [10.1145/2993717.2993724](https://doi.org/10.1145/2993717.2993724)) is very relevant to our static array-access findings and source-level analysis. I found the publication record, but no free complete paper copy to link; the available publisher route is paywalled, so I have left it out of the reading list.

## Suggested reading order

For the closest code comparison, read **#1 Payet & Spoto** and **#2 Lightweight Verification**. For the proposed test-input work, read **#9 Boundary Value Exploration**, then **#11 AutoBVA** if the broader method interests you; use **#8 Zhou et al.** for a more direct dynamic search-and-test comparison. Read **#3 Wei et al.** if you need a Java interval-analysis baseline or want to discuss precision/performance, and **#4 Su & Wagner** only if you plan to explain the widening/fixed-point limitation in technical detail.

