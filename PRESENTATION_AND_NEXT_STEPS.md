# Project progress: short presentation

We brought the latest work from main into the list branch, building on the existing sign and interval domains, array-length and bounds checking, syntactic analysis, and the worklist-based analyzer. Main also contributed interval widening, which helps the analyzer converge on loops. The list branch adds an array abstraction that tracks array lengths and some element information; it can be selected independently or alongside sign and interval.

We extended the boundary-testing work so supported warnings explain the location, possible cause, and a suggested bounds check. For supported index expressions, the tool generates boundary inputs and runs them in the interpreter to check whether they reach the access and reproduce the error. We also improved syntactic array analysis and random generation of integer arrays, and fixed a case where growing array lengths could prevent analysis from finishing.

We evaluated sign, interval, and combined domains using JPAMB and custom examples. On 33 selected concrete inputs, all four tested configurations warned on all 10 observed bounds errors; interval-based configurations warned on two of the 23 non-error executions, compared with 17 for sign. These are per-input comparisons, not guarantees for all inputs. In a separate four-method experiment, guided and random testing both found every error; guided used 120 tests versus 140 for random, but took longer in these in-process measurements. The examples are small, so the result is not a general performance claim.

The proposal checklist, commands, test output, and limitations are saved in [evidence/proposal](evidence/proposal/README.md). Some of the recent code, evaluation and documentation are still uncommitted on the list branch.

# Things left to do

## Started, but more work remains

- **Detection and warnings:** We evaluated 33 concrete inputs and six guarded methods. Add more safe programs and harder-to-trigger errors, and measure results over a defined scope.
- **Guided versus random testing:** We compared the approaches on four methods. Repeat on more varied cases and budgets, including cases where most inputs do not fail.
- **Statistical analysis:** We calculated descriptive statistics for the existing runs. Choose suitable statistical methods for a broader experiment.
- **Loop termination:** We tested selected loops and fixed one convergence problem. Investigate a general termination argument and widening's effect on precision.
- **Optimization:** A separate C analyzer has been implemented and measured. Agree on a baseline and run a reproducible comparison, documenting its limitations.

## Not yet done, or status to check with the group

- **A general termination argument:** The selected loop runs are not a proof; no general proof is established yet.
- **Broader statistical evaluation:** Descriptive statistics exist, but an appropriately designed broader statistical study has not been completed.
- **Paper and presentation:** Prepare the final explanation of the implementation, results, limitations, related work, and process. Check with the group what has already been drafted; the proposal checklist covers code and testing rather than all paper tasks.
- **Optional syntactic integration:** No integrated syntactic and abstract pipeline has been built. An offline comparison found no benefit from simple warning combinations on the selected cases; decide as a group whether further integration is worthwhile.

For the combined numbers and their limitations, see [evaluation summary](evidence/proposal/EVALUATION_SUMMARY.md).
