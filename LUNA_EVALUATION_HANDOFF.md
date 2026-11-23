# Handoff: broaden the array-analysis evaluation

This is the next task requested by the user: run a broader, reproducible evaluation of detection, false warnings, guided-versus-random test generation, and cost, and perform an appropriate statistical analysis **to the extent justified by the experiment**. Produce and save evidence, not just a plan. Keep the user informed of important findings and avoid stopping for routine decisions.

## First: preserve the workspace

- Work in this repository on the existing `list` branch. Run `git status --short`, inspect the current work, and preserve all existing uncommitted tracked and untracked files. Do not reset, clean, overwrite existing evidence, commit, or push without a user request.
- Read `PROPOSAL_IMPLEMENTATION_CHECKLIST.md`, `evidence/proposal/EVALUATION_SUMMARY.md`, `evidence/proposal/GUIDED_RANDOM_EVALUATION.md`, `evidence/proposal/GUARDS_LOOPS_AND_COMPARISON.md`, and `PRESENTATION_AND_NEXT_STEPS.md`. They explain what was already done and the limitations.
- The user wants evidence for checked items: save scripts, source fixtures, complete output or structured results, exact reproduction commands, configuration, Git revision, and the relevant uncommitted code changes. Use a new directory under `evidence/proposal/results/` and do not overwrite earlier runs.

## Existing experiment and why it needs extending

`evidence/proposal/guided_random_comparison.py` compares guided boundary tests with uniformly sampled random inputs for four methods on integers −10..10. The two approaches use the same input range, array configuration and four-test budget, and random seeds 0..29. The script verifies the Python interpreter against Java for all 84 method/input combinations, records each execution and timing, alternates order, and stops at the first confirmed error. `summarize_guided_random.py` validates those results. All four selected methods are unsafe and errors are common (16–19 of 21 inputs). Guided is deterministic. Runs reuse seeds across methods. Existing timings are in-process, not JPAMB relative time.

The signed versus interval detection comparison covers 33 concrete inputs. `evaluate_guarded_accesses.py` and `fixtures/GuardCases.java` already provide three guarded-safe and three unsafe methods. It builds an isolated temporary project using Docker and a pinned image, avoiding modification of `target/`. `evaluate_warning_funnel.py` measures findings, generation, target reachability, and confirmation. Review and reuse these mechanisms rather than claiming that the old corpus or campaign is representative.

## Required work

1. Define and document a modest, varied corpus with expected outcomes: include safe guarded accesses, unsafe accesses with common failures, and examples where **a small, measured fraction** of inputs fail. Include non-null arrays of known length, direct and supported arithmetic indices, and conditions that can prevent reaching an access. Use existing JPAMB and custom cases where feasible. Explain any relevant unsupported or excluded cases rather than silently discarding them. For finite integer ranges, enumerate all inputs with Java and record error prevalence; don't assume a case is rare or safe.
2. Evaluate sign, interval, and sign+interval+list (and sign+interval if practical) on the same cases. Report detection, missed observed errors, warnings on safe concrete executions, method-level outcomes for safe/unsafe methods where justified, timeouts, and unsupported cases separately. Concrete execution versus method-level warning are different units; do not call a method globally safe based only on sampled inputs. Retain locations and input scope in results.
3. Compare guided and unguided random testing on the **same methods, finite input scope, array values and budget** with repeated, predeclared seeds. The random sampler's distribution and replacement policy must be explicit. Validate candidate execution against an independent Java oracle over the finite scope, or report where unavailable. Record per-method/per-seed candidates, tests, reachability, target error, non-detections, unsupported results, stopping reason and preparation/execution/total timing. Count safe cases and failed or unavailable guided generation honestly: no finding or no candidates is a result, not a reason to omit the method or invent a detection time. If guided and random need different handling on safe cases, predefine the procedure and report the difference.
4. Report detection rate, test counts, time to first error where one is found, and non-detections at the budget limit. Separate timing of analysis and execution. Explicitly say whether startup and Java validation are included. Never compare in-process times to JPAMB relative-time scores as if they were the same metric. The analysis should not stop early or conflate lack of a generated candidate with proof of safety.
5. Include a basic paired statistical comparison where appropriate. State the unit of analysis, pairing, sample sizes, method and assumptions. Guided candidate ordering is deterministic; repeated timings and the same seeds across methods are dependent, and repeated runs do not create independent programs. Avoid pooling them as independent observations or declaring significance from descriptive counts. Use per-method results or an appropriate hierarchical method only if its assumptions are defensible; otherwise present descriptive statistics and explain why inferential claims are not supported. Distinguish exploratory results from a general result.
6. Run meaningful existing tests and new tests only where needed to validate new harness behavior. Check all command exit statuses, classify timeout and failure results, and retain raw output. If Java, Docker, dependencies, or execution fail, report the limitation honestly and continue other independent work; never fabricate results or silently exclude failing cases.
7. Save a readable evaluation document, raw CSV/JSON and logs, script and fixture source, exact environment and commands, dataset scope, actual results, limitations and interpretation. Update the checklist and `evidence/proposal/README.md` only for work actually completed. Update `PRESENTATION_AND_NEXT_STEPS.md` if new results change its claims. Keep broad requirements unchecked if the evidence does not justify completing them.

## Useful starting commands

Run from the repository root; adapt if dependencies or artifacts are missing:

```sh
git status --short
uv sync --directory solutions/syntactic
source solutions/syntactic/.venv/bin/activate
export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=solutions/dynamic/src:solutions/static/src:solutions/syntactic/src:src
python evidence/proposal/summarize_evaluation.py
python evidence/proposal/summarize_guided_random.py evidence/proposal/results/guided-vs-random
python -m pytest solutions/static/tests/test_arrays_integration.py solutions/syntactic/tests solutions/dynamic/tests -q
```

The original full guided experiment's Docker image and instructions are in `GUIDED_RANDOM_EVALUATION.md`. Fixtures in `GuardCases.java` use a separate package; the old guided script assumes `jpamb.cases.Arrays`, assumes exactly one finding, and aborts on nonstandard outcomes. Do not use it unchanged to imply that safe/no-finding/unsupported cases were measured; extend the harness or build a separate one that records those cases.

## Final response to the user

Give the actual corpus size and methods, results, interpretation and limitations; link the report and evidence; list exact commands and tests with results; state any work that remains incomplete. Be candid if a broader statistical study remains preliminary. Do not claim success based only on code inspection.
