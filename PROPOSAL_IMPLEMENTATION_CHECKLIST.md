# Proposal implementation and testing checklist

Source: [project proposal](Detecting_Unsafe_Input_Handling_in_Java_Through_Static_Analysis_and_Automated_Test_Generation.pdf), pages 1–3. The newer PDF was used as the reference. This checklist covers code and evaluation work, excluding report writing.

Status reflects the list branch after merging main commit `60818ff` and checks run on 22 November 2026. Checked implementation boxes have evidence for the supported cases exercised; they do not imply support for every Java program or input. Unchecked boxes include both unfinished and partially implemented work.

## Analysis implementation

- [x] Document the Python analyzer and boundary-testing subset, input types, and known limitations. [Scope and reproduction commands](evidence/proposal/SUPPORTED_JAVA_SUBSET.md) · [Test output](evidence/proposal/results/supported-subset-tests.log). This is an implementation scope, not a proof of soundness for all programs in it.
- [x] Implement and evaluate syntactic analysis for supported array-access patterns (ISY). [Scope and comparison](evidence/proposal/SYNTACTIC_ARRAY_ANALYSIS.md) · [Test output](evidence/proposal/results/syntactic-tests-current.log). Branch sensitivity and integration with the abstract pipeline remain open below.
- [x] Provide sign and interval analysis that can be selected and tested independently.
- [x] Integrate sign and interval abstractions into a combined domain (NAB).
- [x] Track possible integer inputs and array indices through supported operations and branches.
- [x] Detect potentially negative indices and indices greater than or equal to the array length for supported array accesses.
- [x] Evaluate bounds-check precision on six selected guarded methods. Interval-based configurations distinguish all three safe and three unsafe examples; syntactic and sign warn on all six. [Results and scope](evidence/proposal/GUARDS_LOOPS_AND_COMPARISON.md). Broader precision evaluation remains open below.
- [x] Use a worklist to analyze states until a fixed point (IBA).
- [x] Test loop convergence and document observed limitations on eight JPAMB methods and a growing-array-length loop. [Results](evidence/proposal/GUARDS_LOOPS_AND_COMPARISON.md).
- [ ] Establish a general termination argument for the supported subset and assess widening precision. The sampled runs are not a proof for every program.
- [x] Compare syntactic, sign, and interval-based results on the six guarded methods. [Comparison](evidence/proposal/GUARDS_LOOPS_AND_COMPARISON.md).
- [x] Evaluate simple method-level combinations of syntactic and abstract warnings on the selected guarded and JPAMB array methods. Neither union nor intersection improves detection over sign+interval on these cases. [Comparison and limitations](evidence/proposal/SYNTACTIC_COMBINATION_EVALUATION.md).

## Findings and boundary tests

- [x] Report the location, possible index values, and possible out-of-bounds access for recorded array-read and array-write findings.
- [x] Explain the suspected cause and supporting evidence for recorded array-read and array-write findings. [Example output](evidence/proposal/results/finding-five.stderr).
- [x] Recommend a bounds check for each recorded array-read finding. [Example output](evidence/proposal/results/finding-five.stderr).
- [x] Generate boundary candidates for supported findings with known array lengths.
- [x] Translate boundaries to inputs for recognized direct input, `input + 1`, and `input * constant` indices.
- [x] Execute supported candidates with the dynamic interpreter and indicate whether the intended access produced an out-of-bounds error.
- [x] Explain when candidate generation is unavailable and report unsupported instructions or step limits during execution. [Unknown length](evidence/proposal/results/finding-unknown.stderr) · [Earlier unsupported-expression output](evidence/proposal/results/finding-unsupported.stderr).
- [x] Evaluate the proposal's five-element `input + 1` example end to end, including invalid inputs -2 and 4 and valid input 3. The generated tests reached the access and produced the expected results in all four list-enabled domains. [Test output](evidence/proposal/results/array-integration.log) · [Example output](evidence/proposal/results/boundary-five.stderr)

## Correctness tests and example programs

- [x] Use suitable JPAMB array-access cases and custom safe and unsafe Java examples.
- [x] Cover negative indices, indices at or above the array length, guarded accesses, and input-dependent indices.
- [x] Test sign and interval domains separately and together, including array cases and branch refinement. [Domain test output](evidence/proposal/results/domain-tests.log) · [Array test output](evidence/proposal/results/array-integration.log)
- [x] Test that supported boundary candidates reach the access and reproduce expected errors. [Array test output](evidence/proposal/results/array-integration.log) · [Five-element execution output](evidence/proposal/results/boundary-five.stderr)
- [x] Evaluate false alarms and missed errors for 33 selected concrete inputs, including protected accesses and loops. [Per-case results](evidence/proposal/results/main-60818/bounds-case-evaluation.csv) · [Summary](evidence/proposal/results/main-60818/bounds-summary.log). This is a per-input evaluation, not an all-input precision guarantee.
- [ ] Evaluate detection and false alarms over a clearly defined input and program scope, including safe and unsafe programs. The 33-input check is a starting point and does not establish behavior over all inputs.
- [x] Audit the fields of recorded read and write findings, including correction and generated test or an explanation when unavailable. [Audit output](evidence/proposal/results/finding-audit.log) · [Tests](evidence/proposal/results/finding-audit-tests-final.log). This covers supported findings, not unsupported Java instructions.

## Evaluation and optimization

- [x] Compare sign, interval, sign+interval, and sign+interval+list predictions on the same declared array cases. [Post-merge per-case comparison](evidence/proposal/results/main-60818/bounds-case-evaluation.csv).
- [x] Compare guided boundary tests with unguided random input generation under documented, comparable conditions for the four selected array methods. [Procedure, raw results, and limitations](evidence/proposal/GUIDED_RANDOM_EVALUATION.md). Extend the corpus and statistical evaluation below before drawing a general conclusion.
- [x] Measure the path from warning to reproduced error on eight selected scenarios: count findings, findings with generated tests, tests reaching the intended access, and tests reproducing the error. [Counts and limitations](evidence/proposal/WARNING_FUNNEL_AND_TEST_COST.md).
- [x] Summarize correctly detected errors, false alarms, missed errors, time to find an error, and generated-test counts for the existing selected experiments. [Results and limitations](evidence/proposal/EVALUATION_SUMMARY.md).
- [ ] Measure these outcomes on a broader, defined corpus and comparable experimental conditions.
- [x] Evaluate generated-test usefulness and computational cost on four selected methods using the guided-versus-random campaigns. [Results and limitations](evidence/proposal/WARNING_FUNNEL_AND_TEST_COST.md).
- [ ] Extend the usefulness and computational-cost evaluation to a broader corpus, including safe and harder-to-trigger cases.
- [x] Calculate descriptive paired statistics for the existing four-method comparison. [Results and limitations](evidence/proposal/EVALUATION_SUMMARY.md).
- [ ] Perform statistical analysis suitable for a broader evaluation, accounting for dependence and experimental design (EST).
- [ ] Complete a reproducible optimization evaluation against an agreed baseline (EOP). A standalone C analyzer was measured faster than the Python version on JPAMB with matching predictions for the tested benchmark. It has implementation limits and does not implement the newer Python boundary-testing feature.
- [x] Provide runnable examples illustrating analysis and boundary testing in the static solution README (PEX).

## Verification evidence

See [evidence/proposal](evidence/proposal/README.md) for code locations, saved results, reproduction commands, and evidence that remains to be collected.

- Repository and solution tests after the main merge: **474 passed, 4 skipped**. An additional focused run passed **284 tests**, including two new merge-specific tests. The skipped tests require optional executables.
- `jpamb checkhealth` passed after updating stale benchmark artifacts.
- After merging main, all seven full JPAMB domain runs completed without timeouts. The full list-enabled analysis scored **252.63**.
- Before the latest merge, the standalone C and hybrid analyzers matched Python predictions for 53 benchmark methods with all three domains enabled. Recheck parity after widening before relying on that comparison.
- After widening, interval and sign+interval pass both selected arrayContentAboveMinus13 interpreter cases within the default 100-step limit, at 57 steps each.
- For `getElement` with a three-element array, boundary tests confirmed errors for -2 and 2 and successful execution for -1 and 1. Sign-only could not retain the exact length needed to generate those candidates.
- For `getElement` with a five-element array, boundary tests confirmed errors for -2 and 4 and successful execution for -1 and 3.

- Multiplication boundary tests: **315 static tests passed**. The doubled-index example confirms errors for -1 and 2, and successful execution for 0 and 1. All 53 benchmark method predictions matched the pre-change report. [Output](evidence/proposal/results/multiplication-example.stderr) · [Test log](evidence/proposal/results/multiplication-tests.log).

- After merging main, the 33-input bounds evaluation completed without timeouts for sign, interval, sign+interval, and sign+interval+list. Each detected all 10 observed errors. [Summary](evidence/proposal/results/main-60818/bounds-summary.log) · [Per-case results](evidence/proposal/results/main-60818/bounds-case-evaluation.csv).

## Optional extensions

These items are potential extensions, not necessary to answer the proposal's main research question. The existing evidence can instead be reported with its limitations.

- [ ] Evaluate an actual integrated pipeline or other integration strategies if pursued. The current analyses run separately; the offline comparison does not test passing findings or information between them.
