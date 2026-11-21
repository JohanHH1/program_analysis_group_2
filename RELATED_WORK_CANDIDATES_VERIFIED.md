# Verified related-work candidates for the 02242 project

This is a candidate bibliography, not the final related-work section. It follows the current code and the project proposal. I found **20 candidates that pass the stated relevance, free-full-text, and seven-page limits**. I am returning 20 rather than inventing 30 more or weakening those limits. The count includes close alternatives and short tool/competition papers; several are useful as comparison points rather than as direct predecessors.

## Project baseline used for comparison

The implementation claims below were checked against [the contribution report](JPAMB_CONTRIBUTIONS_REPORT.md), [the bytecode abstractions](solutions/static/src/abstractions.py), [the static analyzer](solutions/static/src/static.py), [the separate Tree-sitter pass](solutions/syntactic/src/syntactic_treesitterB.py) and its [tests](solutions/syntactic/tests/test_treesitterB.py), [the concrete interpreter](solutions/dynamic/src/dynamic.py), [the array benchmark cases](cases/jpamb/cases/Arrays.java), and the current proposal PDF (`Detecting_Unsafe_Input_Handling_in_Java_Through_Static_Analysis_and_Automated_Test_Generation.pdf`). `PROJECT_PLAN.md` and existing related-work notes were treated as background only.

- **Implemented:** the bytecode abstract interpreter can use sign, interval, or reduced sign–interval states; it refines states at branches and has limited array-length tracking/bounds findings. The source-level Tree-sitter pass separately identifies array accesses and classifies a limited set from literal lengths and index expressions. These are separate analyses; the source pass does not consume bytecode branch-refined states. The concrete interpreter handles more bytecode, including integer arrays.
- **Incomplete prototype:** the boundary-input helper is hard-coded for `jpamb.cases.Arrays.unsafeExample:(I)I`, prints `-1`, `0`, `length-1`, and `length` candidates, and does not execute them to confirm failures.
- **Implemented but modest baseline:** dynamic analysis makes a small fixed set of random attempts (10 in the current code path); there is no coverage feedback. This report calls it random testing, not fuzzing.
- **Proposed / not implemented:** general analysis-guided boundary test generation; concolic execution, SMT solving, a general relational numeric domain, and general widening.
- Existing JPAMB benchmark infrastructure, cases, CLI, and annotations are not counted as contributions by this group.

## Candidates

“Read” estimates target the sections most useful for this project. For very short tool papers, reading the whole paper is usually the quickest route. Page counts below are proceedings/journal pages including the paper's references, checked against the published page range and the accessible full-text copy. A note calls out copies whose PDF page numbering differs.

### A. Array bounds and numeric static analysis

#### 1. Pentagons: A Weakly Relational Abstract Domain for the Efficient Validation of Array Accesses

- **Citation:** Francesco Logozzo and Manuel Fähndrich. 2008. *Proceedings of the 23rd ACM Symposium on Applied Computing (SAC)*, 5 pages. DOI: [10.1145/1363686.1363736](https://doi.org/10.1145/1363686.1363736). [Free full PDF](https://www.microsoft.com/en-us/research/wp-content/uploads/2008/03/sac08-.pdf).
- **Method and reported result:** Introduces the “pentagon” domain, combining intervals with a limited relation between pairs of variables (`x < y`), to validate array accesses. The paper reports checking 83% of array accesses in mscorlib in under eight minutes using Clousot/.NET.
- **Project connection / comparison:** Directly about array-bound proofs and numeric abstraction. **They:** add a weak relational fact to intervals to establish array safety at scale. **We (implemented):** use sign, interval, and their reduced product, with branch refinement and limited length/bounds reasoning. **We (not implemented):** pairwise relational constraints like the pentagon domain.
- **Read:** all 5 pages, especially domain definition, array validation, and evaluation. **Caveat:** .NET/C# analyzer and industrial-library evaluation, not our Java bytecode benchmark.

#### 2. A Static Defect Checker for Interprocedural Array Bound

- **Citation:** Honghe Chen, Dahai Jin, Yunzhan Gong, and Chuanchang Liu. 2011. *Applied Mechanics and Materials* 63–64, 808–813 (6 pages). DOI: [10.4028/www.scientific.net/AMM.63-64.808](https://doi.org/10.4028/www.scientific.net/AMM.63-64.808). [Free full-text PDF copy](https://citeseerx.ist.psu.edu/document?doi=1cba628144bffbb223c7fabe0475c726a126335c&repid=rep1&type=pdf).
- **Method and reported result:** Describes an interprocedural array-bound checker using interval arithmetic and procedure summaries; its evaluation section reports experiments on its checker. The accessible paper motivates the method and presents interval definitions, summaries, detection algorithm, and evaluation.
- **Project connection / comparison:** Direct overlap with interval analysis for array-bound detection. **They:** propagate interval information interprocedurally through summaries. **We (implemented):** analyze bytecode with interval/reduced sign–interval states and limited array-length tracking. **We (not implemented):** interprocedural summaries.
- **Read:** sections 2–5, about 5–6 pages. **Caveat:** different language/tool setup; the venue and paper quality are less established than the other candidates here, and the paper contains unclear notation. Treat it as an optional close match and verify any claim directly in the text. The linked copy is free; publisher open-license status was not verified.

#### 3. DTS—A Software Defects Testing System

- **Citation:** Zhaohong Yang, Yunzhan Gong, Qing Xiao, and Yawen Wang. 2008. *Proceedings of the 8th IEEE International Working Conference on Source Code Analysis and Manipulation (SCAM)*, 269–270 (2 pages). DOI: [10.1109/SCAM.2008.12](https://doi.org/10.1109/SCAM.2008.12). [Free full PDF](https://www.ieee-scam.org/2008/papers/Hong.pdf).
- **Method and reported result:** A short tool paper describing source parsing into an AST/CFG and data-flow analysis, including interval-style range checks and array out-of-bounds defect patterns. It is a tool description, not a broad empirical study.
- **Project connection / comparison:** Closest source-analysis analogue in this short set. **They:** use source syntax/control flow and dataflow to flag defect patterns including bad array indexing. **We (implemented):** have a Tree-sitter source pass that extracts array accesses and classifies a restricted set of indices, separate from our bytecode analyzer.
- **Read:** all 2 pages. **Caveat:** the short demo gives little evaluation detail, and its analysis should not be conflated with our separate Tree-sitter implementation.

#### 4. Static Checking of Range Assertions in JavaScript Programs

- **Citation:** Astrid Younang and Lunjin Lu. 2017. *International Journal of Computer Theory and Engineering* 9(5), 346–350 (5 pages). DOI: [10.7763/IJCTE.2017.V9.1164](https://doi.org/10.7763/IJCTE.2017.V9.1164). [Free full PDF](https://www.ijcte.org/vol9/1164-T021.pdf).
- **Method and reported result:** Adds range assertions to JavaScript and checks them statically with an interval-based abstract interpreter over the program. The authors report finding a range violation in their benchmark programs.
- **Project connection / comparison:** Direct match for intervals and index ranges. **They:** let programmers state range facts and statically check them. **We (implemented):** infer numeric ranges at bytecode branches and check a limited set of array accesses without requiring range assertions.
- **Read:** all 5 pages, particularly the range-assertion semantics and interval analysis. **Caveat:** JavaScript property access and user-supplied assertions differ from Java array exceptions and our inferred bounds checks; venue selectivity is less comparable to major PL/SE conferences.

#### 5. A Static Analyzer for Industrial Robotic Applications

- **Citation:** Avijit Mandal, Raoul Jetley, Meenakshi D’Souza, and Sreeja Nair. 2017. *2017 IEEE International Symposium on Software Reliability Engineering Workshops (ISSREW)*, 24–27 (4 pages). DOI: [10.1109/ISSREW.2017.13](https://doi.org/10.1109/ISSREW.2017.13). [Free full PDF](https://sreeja.github.io/publications/issre2017.pdf).
- **Method and reported result:** Describes a static analyzer for the RAPID robot-programming language. It builds program-flow information and uses interval analysis/widening to find runtime errors including array out-of-bounds access, division by zero, and integer overflow.
- **Project connection / comparison:** A compact example of interval-based safety analysis for arrays. **They:** apply a language-specific static analyzer to array bounds and other runtime errors in industrial robot code. **We (implemented):** combine interval/sign abstractions over JVM bytecode with a separate source syntax pass.
- **Read:** all 4 pages. **Caveat:** RAPID and the robot-safety properties are domain-specific; its widening does not mean our analyzer has general widening.

#### 6. Parfait—A Scalable Bug Checker for C Code (Tool Demonstration)

- **Citation:** Cristina Cifuentes. 2008. *Proceedings of SCAM 2008*, 263–264 (2 pages). DOI: [10.1109/SCAM.2008.21](https://doi.org/10.1109/SCAM.2008.21). [Free full PDF](https://www.ieee-scam.org/2008/papers/Cifuentes.pdf).
- **Method and reported result:** Presents a layered, demand-driven C bug checker. The paper describes ordering analyses by cost and applying them to candidate statements; the Parfait family includes constant propagation and symbolic range analysis for buffer-overrun checks.
- **Project connection / comparison:** Useful for the design choice to keep inexpensive analyses practical and for bounds checking. **They:** select among layered analyses for C bug candidates. **We (implemented):** expose sign, interval, and reduced sign–interval choices in a bytecode analyzer and run a distinct source pass; we do not implement Parfait’s staged checker.
- **Read:** all 2 pages. **Caveat:** tool demo only, and C/LLVM buffer checks differ from our Java bytecode analysis.

#### 7. CPA-DF: A Tool for Configurable Interval Analysis to Boost Program Verification

- **Citation:** Dirk Beyer, Po-Chun Chien, and Nian-Ze Lee. 2023. *38th IEEE/ACM International Conference on Automated Software Engineering (ASE)*, 2050–2053 (4 pages). DOI: [10.1109/ASE56229.2023.00213](https://doi.org/10.1109/ASE56229.2023.00213). [Free full PDF](https://epub.ub.uni-muenchen.de/124489/1/CPA-DF_A_Tool_for_Configurable_Interval_Analysis_to_Boost_Program_Verification.pdf).
- **Method and reported result:** Presents configurable data-flow interval analysis that generates invariants for k-induction. On SV-Benchmarks, the authors report CPA-DF can prove many tasks standalone and can improve a portfolio verifier when run with k-induction.
- **Project connection / comparison:** Connects interval invariants and worklist/data-flow analysis to the course’s invariant-generation and analysis-combination topics. **They:** feed interval invariants into a verifier. **We (implemented):** compute bytecode abstract states and report array-related findings. **We (not implemented):** feed our states into a separate verifier.
- **Read:** all 4 pages. **Caveat:** C verification benchmark and cooperative verification; their “parallel portfolio” is not evidence that our separate source/bytecode analyses are integrated.

#### 8. Mopsa-C: Modular Domains and Relational Abstract Interpretation for C Programs (Competition Contribution)

- **Citation:** Raphaël Monat, Abdelraouf Ouadjaout, and Antoine Miné. 2023. *TACAS 2023*, LNCS 13994, 565–570 (6 pages). DOI: [10.1007/978-3-031-30820-8_37](https://doi.org/10.1007/978-3-031-30820-8_37). [Free full PDF](https://link.springer.com/content/pdf/10.1007/978-3-031-30820-8_37.pdf).
- **Method and reported result:** Describes Mopsa-C’s modular abstract domains and relational abstract interpretation for C verification in the SV-COMP setting.
- **Project connection / comparison:** A course-relevant comparison for composing numeric domains and for what a broader relational analysis looks like. **They:** implement a modular analyzer with relational numeric reasoning. **We (implemented):** use a reduced sign–interval product, which is non-relational.
- **Read:** sections on domains and verification setup, about 4–6 pages. **Caveat:** C verifier competition contribution with far more domains and properties than our Java-focused project; use as an alternative scale point, not a direct performance comparison.

#### 9. ESBMC v7.4: Harnessing the Power of Intervals (Competition Contribution)

- **Citation:** Rafael Sá Menezes, Mohannad Aldughaim, Bruno Farias, Xianzhiyu Li, Edoardo Manino, Fedor Shmarov, Kunjian Song, Franz Brauße, Mikhail R. Gadelha, Norbert Tihanyi, Konstantin Korovin, and Lucas C. Cordeiro. 2024. *TACAS 2024*, LNCS 14572, 376–380 (5 pages). DOI: [10.1007/978-3-031-57256-2_24](https://doi.org/10.1007/978-3-031-57256-2_24). [Free full PDF](https://ssvlab.github.io/lucasccordeiro/papers/tacas2024.pdf).
- **Method and reported result:** Adds interval abstract interpretation, including forward/backward contractors, to ESBMC; the paper reports improvements to supported expressions and verification performance in the competition context.
- **Project connection / comparison:** A close short example of interval analysis helping a safety verifier. **They:** combine intervals with bounded model checking/SMT and contractor reasoning. **We (implemented):** use interval and reduced sign–interval transfer/refinement for array safety. **We (not implemented):** use contractors or SMT.
- **Read:** sections 2–3, about 3–5 pages. **Caveat:** C and a hybrid verifier; its results cannot be attributed to interval analysis alone without respecting the paper’s combined architecture.

### B. Boundary-value and test-input generation

#### 10. BWDM: Test Cases Automatic Generation Tool Based on Boundary Value Analysis with VDM++

- **Citation:** Tetsuro Katayama, Hiroki Tachiyama, Yoshihiro Kita, Hisaaki Yamaba, Kentaro Aburada, and Naonobu Okazaki. 2017. *Journal of Robotics, Networking and Artificial Life* 4(2), 110–113 (4 pages). DOI: [10.2991/jrnal.2017.4.2.1](https://doi.org/10.2991/jrnal.2017.4.2.1). [Free full PDF](https://www.atlantis-press.com/article/25885023.pdf).
- **Method and reported result:** Presents BWDM, a prototype that generates boundary-value test cases from VDM++ formal specifications; the paper describes the tool, an application example, and a usefulness evaluation.
- **Project connection / comparison:** The closest short candidate to the proposal’s boundary-input-generation goal. **They:** derive boundary tests from a formal specification. **We (incomplete prototype):** print a few hard-coded values around a known array length for one method and do not execute them. **We (proposed):** generalize analysis-informed boundary-input generation.
- **Read:** all 4 pages. **Caveat:** formal VDM++ specifications provide explicit bounds; our proposal targets bounds discovered from Java analysis.

#### 11. Extending BWDM to Support Various Types and Recursive Definitions in VDM++ Test Case Generation

- **Citation:** Shota Takakura, Tetsuro Katayama, Yoshihiro Kita, Hisaaki Yamaba, Kentaro Aburada, and Naonobu Okazaki. 2025. *Journal of Advances in Artificial Life Robotics* 4(3), 167–171 (5 pages). DOI: [10.57417/jaalr.4.3_167](https://doi.org/10.57417/jaalr.4.3_167). [Free full PDF](https://alife-robotics.org/article1/vol4issue3/4308.pdf).
- **Method and reported result:** Extends BWDM’s VDM++ test generation to support additional types and recursive definitions; reports the extension and an evaluation of generated cases.
- **Project connection / comparison:** Shows the engineering work needed to move a boundary generator beyond a narrow prototype. **They:** generalize specification-based boundary test generation over input shapes. **We (incomplete prototype):** handle one hard-coded scalar/index example; **we (proposed):** derive useful boundary values for a wider set of analyzed Java array accesses.
- **Read:** all 5 pages. **Caveat:** VDM++ and specification-directed generation, rather than JVM bytecode analysis; recent journal publication.

#### 12. Saying “Hi!” Is Not Enough: Mining Inputs for Effective Test Generation

- **Citation:** Luca Della Toffola, Cristian-Alexandru Staicu, and Michael Pradel. 2017. *32nd IEEE/ACM International Conference on Automated Software Engineering (ASE)*, 44–49 (6 pages). DOI: [10.1109/ASE.2017.8115617](https://doi.org/10.1109/ASE.2017.8115617). [Free author PDF](https://www.staicu.org/publications/ase2017_TestMiner.pdf).
- **Method and reported result:** TestMiner mines literals from existing tests, indexes them, then predicts inputs suitable for a target method. In an evaluation on 40 Java classes from 18 projects, the paper reports 21% higher test coverage than the compared test generator.
- **Project connection / comparison:** Relates to the proposal’s problem of producing useful inputs, and it is Java-specific. **They:** retrieve likely domain-specific values from existing tests. **We (incomplete prototype):** produce a few numeric values from a known array length for one method. **We (proposed):** infer boundary candidates from static analysis.
- **Read:** method and evaluation, about 4–6 of 6 pages. **Caveat:** its mined values address domain-specific input selection, not specifically array-boundary values; the free author copy is the accepted paper copy.

### C. Random testing and comparison baselines

#### 13. Plain Random Test Generation with PRTest

- **Citation:** Thomas Lemberger. 2021 (first published online 2020). *International Journal on Software Tools for Technology Transfer* 23, 871–873 (3 pages). DOI: [10.1007/s10009-020-00568-x](https://doi.org/10.1007/s10009-020-00568-x). [Free full PDF](https://www.sosy-lab.org/research/pub/2020-STTT.Plain_random_test_generation_with_PRTest.pdf).
- **Method and reported result:** Generates random C inputs, executes the program, and retains inputs that cover new branches. The paper reports that this very simple baseline is fast but weak on narrow/deep paths.
- **Project connection / comparison:** Directly relevant comparison for the current dynamic baseline. **They:** repeatedly execute random values and use branch-coverage feedback to retain useful cases. **We (implemented):** make a small fixed set of random attempts without coverage feedback. This is random testing; it is not fuzzing.
- **Read:** all 3 pages. **Caveat:** C/Test-Comp and coverage feedback differ from our current attempt loop; this is a useful design baseline, not a claim that we implement PRTest.

#### 14. Randoop: Feedback-Directed Random Testing for Java

- **Citation:** Carlos Pacheco and Michael D. Ernst. 2007. *ACM SIGPLAN International Symposium on Object-Oriented Programming, Systems, Languages, and Applications (OOPSLA) Companion*, 815–816 (2 pages). DOI: [10.1145/1297846.1297902](https://doi.org/10.1145/1297846.1297902). [Free author PDF](https://homes.cs.washington.edu/~mernst/pubs/pacheco-randoop-oopsla2007.pdf).
- **Method and reported result:** Introduces feedback-directed random generation of Java method-call sequences. It executes sequences, uses observed behavior/contracts to discard invalid sequences and guide later generation, and emits tests.
- **Project connection / comparison:** Java random testing offers a meaningful course-alternative comparison. **They:** generate and execute sequences with feedback. **We (implemented):** use a small fixed number of random attempts in the dynamic analysis; there is no sequence generation or feedback.
- **Read:** all 2 pages. **Caveat:** the short OOPSLA companion paper is a compact system description; Randoop’s full technical treatment is longer. It is not evidence that our random routine does feedback-directed testing.

### D. Symbolic and concolic execution as alternatives

#### 15. CUTE and jCUTE: Concolic Unit Testing and Explicit Path Model-Checking Tools

- **Citation:** Koushik Sen and Gul Agha. 2006. *18th International Conference on Computer Aided Verification (CAV)*, LNCS 4144, 419–423 (5 proceedings pages). DOI: [10.1007/11817963_38](https://doi.org/10.1007/11817963_38). [Free full author PDF](https://people.eecs.berkeley.edu/~ksen/papers/cuteTool.pdf).
- **Method and reported result:** Describes CUTE for C and jCUTE for Java: concrete execution is paired with symbolic path constraints to drive systematic exploration and generate inputs for alternative paths.
- **Project connection / comparison:** A concise course alternative to static candidate generation. **They:** execute paths and solve constraints to get new inputs. **We (incomplete prototype):** print candidates without running them; **we (proposed):** generate boundary inputs from static array/index facts. **We (not implemented):** concolic execution and SMT solving.
- **Read:** all 5 proceedings pages. **Caveat:** the downloadable author PDF is four physical PDF pages while the published proceedings span pages 419–423; count is reported as the proceedings length. Older C/Java examples and model-checking goal.

#### 16. JDart: Dynamic Symbolic Execution for Java Bytecode (Competition Contribution)

- **Citation:** Malte Mues and Falk Howar. 2020. *TACAS 2020*, LNCS 12079, 398–402 (5 pages). DOI: [10.1007/978-3-030-45237-7_28](https://doi.org/10.1007/978-3-030-45237-7_28). [Free full PDF](https://aqua.cs.tu-dortmund.de/storages/aqua-cs/r/Publications/Mues2020JdartDynamicSymbolic_-_JDart__Dynamic_Symbolic_Execution_for_Java_Bytecode__Competition_Contribution_.pdf).
- **Method and reported result:** Executes Java programs with concrete inputs while collecting symbolic path constraints; a solver then produces inputs for unexplored paths. The paper describes its Java PathFinder/JConstraints implementation and competition contribution.
- **Project connection / comparison:** Strongest language/runtime-adjacent alternative for the proposed test-input work. **They:** use JVM bytecode execution, path constraints, and a solver to produce new inputs. **We (implemented):** statically analyze bytecode; **we (incomplete prototype):** print unexecuted boundary candidates; **we (not implemented):** dynamic symbolic execution and solving.
- **Read:** all 5 pages. **Caveat:** JDart’s purpose is path exploration/model checking, not specifically array-boundary test selection.

#### 17. Java-HCT: An Approach to Increase MC/DC Using Hybrid Concolic Testing for Java Programs

- **Citation:** Sangharatna Godboley, Arpita Dutta, and Durga Prasad Mohapatra. 2016. *2016 Federated Conference on Computer Science and Information Systems (FedCSIS)*, 1709–1713 (5 pages). DOI: [10.15439/2016F289](https://doi.org/10.15439/2016F289). [Free full PDF](https://annals-csis.org/Volume_8/pliks/289.pdf).
- **Method and reported result:** Combines random test generation with concolic execution to improve MC/DC coverage for Java programs. The paper reports its coverage results on its evaluation set.
- **Project connection / comparison:** Relates to Java input generation and to the course distinction between random and concolic methods. **They:** use random seeds plus symbolic constraints to target coverage. **We (implemented):** make a few random attempts; **we (not implemented):** use symbolic path constraints or target MC/DC.
- **Read:** all 5 pages, especially the method and evaluation. **Caveat:** optimized for MC/DC coverage rather than array-safety detection; its random component is part of a hybrid technique, unlike ours.

#### 18. Search-Based Concolic Execution for SW Vulnerability Discovery

- **Citation:** Rustamov Fayozbek, Minjun Choi, and Joobeom Yun. 2018. *IEICE Transactions on Information and Systems* E101-D(10), 2526–2529 (4 pages). DOI: [10.1587/transinf.2018EDL8052](https://doi.org/10.1587/transinf.2018EDL8052). [Free full PDF](https://www.jstage.jst.go.jp/article/transinf/E101.D/10/E101.D_2018EDL8052/_pdf/-char/en).
- **Method and reported result:** Uses search to prioritize concolic execution toward unsafe API calls and report vulnerability-reaching inputs in C++ binaries.
- **Project connection / comparison:** A small concrete illustration of symbolic/concolic input search as an alternative to the proposed static boundary candidates. **They:** guide concolic execution toward vulnerability sinks. **We (proposed):** derive candidate values from static array-length/index information. **We (not implemented):** solve path constraints or use a search strategy.
- **Read:** all 4 pages. **Caveat:** C++ binary vulnerability discovery and unsafe API calls, not Java arrays; treat only as a course-technique alternative.

#### 19. FCEP: A Fast Concolic Execution for Reaching Software Patches

- **Citation:** Meng Fan, Wenzhi Wang, Aimin Yu, and Dan Meng. 2021. *33rd International Conference on Software Engineering and Knowledge Engineering (SEKE)*, 510–515 (6 pages). DOI: [10.18293/SEKE2021-018](https://doi.org/10.18293/SEKE2021-018). [Free full PDF](https://ksiresearch.org/seke/seke21paper/paper018.pdf).
- **Method and reported result:** Uses target-directed concolic search to generate inputs reaching changed lines and related functions; the paper evaluates the prototype on five C programs and reports reaching changed code quickly with high coverage.
- **Project connection / comparison:** Connects to the proposal’s goal of producing inputs that exercise risky locations. **They:** target changed program locations via concolic execution. **We (incomplete prototype):** list boundary values for one hard-coded method but do not run them; **we (proposed):** use array-boundary facts to choose target inputs.
- **Read:** all 6 pages. **Caveat:** patch regression testing in C, not array-boundary analysis in Java.

#### 20. Targeted Test Input Generation Using Symbolic–Concrete Backward Execution

- **Citation:** Peter Dinges and Gul Agha. 2014. *29th ACM/IEEE International Conference on Automated Software Engineering (ASE)*, 31–36 (6 pages). DOI: [10.1145/2642937.2642951](https://doi.org/10.1145/2642937.2642951). [Free full author PDF](https://assured-cloud-computing.illinois.edu/files/2015/08/Targeted-Test-Input-Generation-Using-Symbolic-Concrete-Backward-Execution.pdf).
- **Method and reported result:** Proposes “symcretic” execution: symbolic backward execution identifies a target-reaching path, then concrete forward execution heuristically finds values for constraints that were difficult to solve. The authors report finding targeted inputs in more cases than the compared concolic tools while exploring fewer path segments.
- **Project connection / comparison:** Direct alternative for generating inputs that reach a suspicious access. **They:** target a statement using symbolic and concrete execution. **We (proposed):** infer a small set of boundary candidates from static array/index facts. **We (not implemented):** backward execution and symbolic constraints.
- **Read:** all 6 pages. **Caveat:** this is explicitly a conference extended abstract; its evaluation is limited and should not be treated as the full technical account.

### E. Mixed static/dynamic analysis and numeric-domain composition

## Report-ready groupings

These groupings keep the 1–2 page section focused and avoid implying that every candidate is a direct predecessor.

1. **Static numeric reasoning for array safety:** 1–9. The closest cluster is 1–5 and 7–9: interval/range reasoning or related domains applied to array safety. Use #1 to explain relational precision beyond intervals; #4 and #5 for concise alternatives; #7–9 for modern tool combinations. #2 and #3 are optional due to paper/tool limitations.
2. **Boundary test generation:** 10–11. Both derive test cases from VDM++ specifications; compare their explicit specification bounds with our proposal’s goal of deriving boundaries from static analysis. These are closest to the proposal’s incomplete test-input prototype.
3. **How to source or select test inputs:** 12–14. Randoop and PRTest provide random-testing references; TestMiner retrieves domain-appropriate values; BWDM (#10–11) contributes boundary selection. Be explicit that our random attempts have no coverage feedback and the candidate-value prototype does not execute tests.
4. **Course alternatives for generating inputs:** 15–20. Group concolic/symbolic methods as alternatives: they execute paths and solve or work around path constraints. Compare that pipeline with the proposed static boundary candidate route, and label it not implemented.
5. **Domain composition and verification architecture:** 7–9, with #1 as the precision comparison. These can support a short discussion of modular domains, invariant generation, and adding a relational component, without claiming our current source and bytecode analyzers share state.

## Closest candidates by relevance and reading burden

| Rank | Candidate | Why it is close | Estimated reading |
|---:|---|---|---:|
| 1 | #1 Pentagons | Array-access validation with interval-related abstraction | 5 pages |
| 2 | #5 Industrial robotic analyzer | Interval analysis explicitly detects out-of-bounds arrays | 4 pages |
| 3 | #4 JavaScript range assertions | Interval analysis and array-index ranges | 5 pages |
| 4 | #10 BWDM | Short, explicit boundary-value test generation | 4 pages |
| 5 | #16 JDart | Java bytecode plus automatic path-input generation | 5 pages |
| 6 | #13 PRTest | Direct simple-random baseline comparison | 3 pages |
| 7 | #3 DTS | Source AST/CFG analysis and array-index defect patterns | 2 pages |
| 8 | #9 ESBMC v7.4 | Interval abstract interpretation inside a safety verifier | 3–5 pages |
| 9 | #7 CPA-DF | Interval invariants and analysis composition | 4 pages |
| 10 | #14 Randoop | Java random testing with feedback; clarifies what our baseline lacks | 2 pages |
| 11 | #12 TestMiner | Java input-value generation, though not boundary-focused | 4–6 pages |
| 12 | #15 CUTE/jCUTE | Concise alternative: concolic execution for C/Java input generation | 5 pages |
| 13 | #20 Symcretic execution | Targeted inputs for a specific program location | 6 pages |
| 14 | #17 Java-HCT | Java concolic/random combination and coverage objective | 5 pages |
| 15 | #11 BWDM extension | Boundary generation beyond one input type | 5 pages |
| 16 | #18 Search-based concolic | Concise alternative for targeting risky operations | 4 pages |

## Related-looking papers excluded after checking

- **Étienne Payet and Fausto Spoto, “Checking Array Bounds by Abstract Interpretation and Symbolic Expressions” (IJCAR 2018):** an exceptionally close Java array-bound analysis, but the proceedings paper is 17 pages, beyond the cap.
- **Suzanne Millstein, Michael D. Ernst, Vlastimil Dort, and Martin Kellogg, “Lightweight Verification of Array Indexing” (ISSTA 2018):** direct Java array-index checking, but the paper is 12 pages.
- **Zhendong Su and David Wagner, “A Class of Polynomially Solvable Range Constraints for Interval Analysis without Widenings”:** directly relevant to interval analysis and widening, but the full journal paper is 17 pages; the earlier TACAS paper is also over the limit.
- **Nicolas Halbwachs and Mathias Péron, “Discovering Properties about Arrays in Simple Programs” (PLDI 2008):** interesting array abstract interpretation, but 10 pages.
- **Xiujing Guo, Hiroyuki Okamura, and Tadashi Dohi, “Optimal Test Case Generation for Boundary Value Analysis” (2024):** directly related to the proposal, but 24 pages.
- **Zhou et al., “Improving Failure Detection by Automatically Generating Test Cases Near the Boundaries” (COMPSAC 2016):** relevant boundary generation, but 10 pages.
- **Mai et al., “Boundary Value Test Case Generation from Formal Specifications” (CATA 2013):** relevant and available as a free copy, but 8 pages.
- **Kellogg et al., “Carraybound: A Static Checker for C Array Bounds Errors Based on Taint Analysis” (Internetware 2016):** close static bounds checker, but 10 pages.
- **VeriAbs (TACAS 2018/2020) and FuSeBMC_IA (FASE 2023):** short and superficially attractive because they combine static analysis with generated tests, but their reported methods rely on fuzzing / hybrid fuzzing. Excluded because the project does not use fuzzing and the prompt rules out framing those as our technique.
- **Adaptive Random Testing: The ART of Test Case Diversity:** the freely available full report copy exceeds seven pages even though the proceedings version is short; excluded under the requested full-copy length check.
- **Quasi-Random Testing** and **Is Adaptive Random Testing Really Better than Random Testing?**: possible random-testing context, but I did not verify a free, complete copy within the seven-page cap, so they are excluded.
- **Parfait: Designing a Scalable Bug Checker (SAW 2008):** the full paper is 8 pages. Candidate #6 is its distinct 2-page SCAM tool demonstration, not the same publication.
- **JWalk** and **Jartege:** Java test-generation references, but their complete technical papers exceed the length cap. #14 and #16 offer more compact, relevant alternatives.
- **FCEP’s broader fuzzing/concolic neighbors** were not added unless the individual paper itself directly contributes a short concolic alternative; no general fuzzing papers were considered.

## Verification and access notes

- The 20 candidates above have published conference or journal records; several are specifically tool demonstrations or competition contributions rather than full research papers. No preprint-only work is included. Most entries have a publisher or author-hosted free full text; #2 has a free repository copy but its publisher OA license was not confirmed. The others have direct author, institutional, proceedings, or open-access publisher PDFs linked in their entries.
- Published page ranges were checked against proceedings/journal records where available; physical PDF pages were checked for the papers whose PDF copies were retrieved in this research pass. In particular, the CUTE author PDF has four physical pages but the published proceedings span five pages, so its listed length is the five-page proceedings length. For the other candidates, the reported page counts fit the seven-page ceiling including references.
- A full-text link is provided for every included candidate. “Free full text” describes the linked copy’s accessibility; it does not assert that each copy carries an open license. Candidate #2 is called out because of that distinction.


