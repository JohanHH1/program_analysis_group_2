# Short, closely related works: prioritized shortlist

This shortlist follows the priorities for the related-work section: minimize reading, stay close to the implemented/proposed work, group papers that can be discussed together, and connect the comparison to 02242. The course asks for a 1–2 page section that explains why relevant lecture techniques and literature alternatives were not used; it also awards PRW credit per paper. The goal is ten sources that can be summarized in a few grouped paragraphs, not ten separate mini-reviews.

## What we actually compare against

The repository contains separate analyses rather than one end-to-end tool:

- A bytecode abstract interpreter selectable as sign, interval, or reduced sign-interval. Branches refine abstract values. Its worklist has no general widening, so termination is not guaranteed for all interval loops.
- A separate Tree-sitter pass that extracts array accesses and literal initializer lengths and classifies constants, top integer parameters, and a narrow `variable + constant` form. It does not consume the bytecode interpreter's branch-refined states or generate inputs.
- A concrete runner with ten deterministic pseudo-random attempts over integer/Boolean arguments. It is not coverage-guided or analysis-guided fuzzing.

Boundary-input generation and concrete replay are in the proposal, not established current functionality. In the final paper, describe those as implemented only if the final code and saved evaluation show the whole detection-to-input-to-replay path.

## Ten sources, grouped for the report

### 1. Array bounds: same safety question, different analysis designs

1. **Logozzo and Fähndrich, “Pentagons: A Weakly Relational Abstract Domain for the Efficient Validation of Array Accesses.”** SAC 2008, pp. 184–188 (**5 pages**). [DOI](https://doi.org/10.1145/1363686.1363736)  
   **Why it is close:** It directly validates array accesses with a numeric abstract domain. Pentagons combines interval facts with a weak relation such as `index < length`, making it an especially useful contrast to the project's plain interval component. **Course:** Topics 05–06, abstract domains and interval analysis. **Our difference:** We have sign, interval, and their reduced product, but not a relation between an index and array length in the bytecode state.

2. **Payet and Spoto, “Checking Array Bounds by Abstract Interpretation and Symbolic Expressions.”** IJCAR 2018, LNCS 10900, pp. 706–722 (**17 pages**). [DOI](https://doi.org/10.1007/978-3-319-94205-6_46)  
   **Why it is close:** It is a direct abstract-interpretation treatment of array bounds and uses constraints plus selected symbolic expressions for precision. **Course:** Topics 05–06; its symbolic expressions are numeric constraints, not concolic execution. **Our difference:** Our current source pass recognizes a small expression subset and literal lengths; the paper analyzes a more general array model. This is the closest paper to read carefully, despite being one of the longer choices.

3. **Würthinger, Wimmer, and Mössenböck, “Array Bounds Check Elimination for the Java HotSpot Client Compiler.”** PPPJ 2007, pp. 125–133 (**9 pages**). [DOI](https://doi.org/10.1145/1294325.1294343)  
   **Why it is close:** It is Java-specific and uses static range facts about indexes and array lengths. **Course:** Topics 03 and 06, bytecode semantics and static range analysis. **Our difference:** HotSpot proves checks redundant to improve execution speed, while this project aims to classify unsafe accesses and, as proposed, produce inputs that demonstrate them.

4. **Kellogg, Dort, Millstein, and Ernst, “Lightweight Verification of Array Indexing.”** ISSTA 2018, pp. 3–14 (**12 pages**). [DOI](https://doi.org/10.1145/3213846.3213849)  
   **Why it is close:** It addresses the same Java safety condition, `0 ≤ index < array.length`, and reports unsafe array accesses. **Course:** Syntactic/static analysis. **Our difference:** Their Index Checker uses annotated type systems at procedure boundaries; our prototype infers limited numeric ranges and does not require those annotations. This gives one clear alternative-method comparison without needing a long survey of type systems.

**How to group them in prose:** Pentagons and Payet–Spoto are the abstract-interpretation group, differing in how much relation/expression information they preserve. HotSpot uses range facts for compiler optimization. Kellogg et al. use annotations and types for verification. All address bounds, but their goals and sources of information differ from our limited, split prototype.

### 2. Test inputs: boundary sampling, random feedback, coverage, and symbolic guidance

5. **Dobslaw, Gomes de Oliveira Neto, and Feldt, “Boundary Value Exploration for Software Analysis.”** ICST Workshops 2020, pp. 346–353 (**8 pages**). [DOI](https://doi.org/10.1109/ICSTW50294.2020.00062)  
   **Why it is close:** It focuses directly on finding boundary candidates for testing. **Course:** Topic 04, test-input selection. **Our difference:** Their black-box boundary exploration uses behavioral distances/visualization; the proposal would derive boundaries from static index ranges. The latter is planned work, so use this comparison as design context, not as a claim of implemented equivalence.

6. **Padhye, Lemieux, and Sen, “JQF: Coverage-Guided Property-Based Testing in Java.”** ISSTA 2019, pp. 398–401 (**4 pages**). [DOI](https://doi.org/10.1145/3293882.3339002)  
   **Why it is close:** It is a very short Java testing paper and supports structured test inputs with bytecode coverage feedback. **Course:** Topic 04, coverage-guided fuzzing and property-based testing. **Our difference:** Our current ten-input runner has no coverage feedback; JQF offers an alternative testing engine, not a feature in our code.

7. **Pacheco, Lahiri, Ernst, and Ball, “Feedback-Directed Random Test Generation.”** ICSE 2007, pp. 75–84 (**10 pages**). [DOI](https://doi.org/10.1109/ICSE.2007.37)  
   **Why it is close:** It improves random testing using execution feedback while tests are built. **Course:** Topic 04, random inputs and dynamic testing. **Our difference:** Our runner samples a small fixed number of scalar inputs and does not retain execution feedback to guide later attempts.

8. **Sen and Agha, “CUTE and jCUTE: Concolic Unit Testing and Explicit Path Model-Checking Tools.”** CAV 2006, LNCS 4144, pp. 419–423 (**5 pages**). [DOI](https://doi.org/10.1007/11817963_38)  
   **Why it is close:** This concise tool paper demonstrates concrete-plus-symbolic execution for systematic test generation, including Java. **Course:** Topic 08, concolic execution and SMT/path constraints. **Our difference:** The project has a concrete interpreter but does not record symbolic expressions, solve path constraints, or generate concolic tests.

9. **Babić, Martignoni, McCamant, and Song, “Statically-Directed Dynamic Automated Test Generation.”** ISSTA 2011, pp. 12–22 (**11 pages**). [DOI](https://doi.org/10.1145/2001420.2001423)  
   **Why it is close:** Static analysis identifies/prioritizes potentially vulnerable paths, then dynamic symbolic test generation tries to reach them. This is a close comparison to the proposal's static-analysis-guided boundary-test idea. **Course:** Topics 06 and 08. **Our difference:** Their tool targets binary programs and uses symbolic test generation; our current project does not yet turn static findings into concrete inputs.

10. **Shastry, Maggi, Yamaguchi, Rieck, and Seifert, “Static Exploration of Taint-Style Vulnerabilities Found by Fuzzing.”** WOOT 2017 (**12-page paper PDF**). [USENIX paper page and PDF](https://www.usenix.org/conference/woot17/workshop-program/presentation/shastry)  
    **Why it is close:** It combines static analysis and fuzzing and uses coverage information to inspect code that fuzzing has not reached. **Course:** Topic 04, coverage-guided fuzzing, with static/dynamic integration. **Our difference:** It starts with fuzz-discovered failures and searches for similar vulnerability patterns; it does not use intervals to derive array-index boundary inputs. Treat it as a nearby hybrid-analysis design, not a direct match.

**How to group them in prose:** BVE and the proposal both concern boundary inputs, but use different sources of boundary information. JQF and Pacheco are feedback-guided testing alternatives to our unguided random baseline. CUTE/jCUTE and Babić et al. add symbolic/path reasoning. Shastry et al. show another way to combine static and dynamic information. That lets the section explain several lecture alternatives in two compact clusters.

## Reading burden

The selected papers total **93 pages** if read cover to cover. To prepare credible comparisons without reading every page, use this two-pass plan:

- **Read in full (22 pages):** Pentagons (5), Boundary Value Exploration (8), JQF (4), and CUTE/jCUTE (5). These are short and anchor the domain, boundary-testing, fuzzing, and concolic comparisons.
- **Targeted reading (about 20–25 pages):** for the other six, read the abstract/introduction, the specific method that supports the comparison, and the evaluation/conclusion. Prioritize the array-analysis method in Payet–Spoto and the static-to-dynamic workflow in Babić et al.

That is roughly **42–47 pages of focused reading**, rather than 93. For the papers only cited as adjacent approaches, the abstract, introduction, and one method/evaluation section should be enough to avoid overstating their relationship. If you need the “recent papers” contribution, prioritize Payet–Spoto (2018), Kellogg et al. (2018), JQF (2019), and the 2020 boundary-testing paper; the older papers are short technique exemplars that map closely to lectures.

### Optional near-duplicate, not in the ten

**Bodík, Gupta, and Sarkar, “ABCD: Eliminating Array Bounds Checks on Demand.”** PLDI 2000, pp. 321–333 (**13 pages**). [DOI](https://doi.org/10.1145/349299.349342)  
It can be grouped with HotSpot as a compiler optimization that removes redundant checks. I left it out of the ten because that comparison would repeat HotSpot's “optimize checks, rather than report unsafe inputs” distinction while adding 13 pages. Add it only if you want a second compiler paper in that cluster.

## Compact report structure

1. **Bounds analysis:** group Pentagons and Payet–Spoto as abstract numeric analyses; contrast HotSpot's check elimination and Kellogg et al.'s annotation-based verification; then state that our bytecode numeric interpreter and source Tree-sitter classifier are separate and limited.
2. **Input generation:** group BVE, JQF, and Pacheco by how they choose tests; contrast CUTE/jCUTE and Babić et al. as symbolic/path-guided methods; add Shastry et al. as static analysis combined with fuzzing. State clearly that test generation from our analysis remains proposed unless completed.
3. **Course alternatives:** use the course vocabulary explicitly: Topic 02 syntax/CST, Topics 05–06 sign/interval/fixed point/widening/relational domains, Topic 04 dynamic input selection, Topic 08 concolic execution. Mention Topic 09 context sensitivity only if method-call behavior is relevant to the final measured scope. The course requirement is to explain the relevant alternatives, not list every lecture topic.

## Claims to keep evidence-based

- Say **“we use”** only for features verified in current code; say **“the proposal plans”** for test generation that is not yet implemented.
- Say **“not implemented/evaluated”** for relational domains, coverage-guided fuzzing, concolic execution, and annotation-based verification.
- Do not say an alternative is slower, worse, or less precise for this project without a matched experiment.
- Be clear that compiler check elimination is related by its bounds reasoning but solves a different problem from finding/reporting unsafe accesses.
- The prior course proceedings (PPPA’24 Groups 5/17 and PPPA’25 Groups 11/18) are useful local examples of related-work structure, but should be distinguished from peer-reviewed external research. See [pppa24.pdf](pppa24.pdf) and [pppa25.pdf](pppa25.pdf).
