# Report evaluation data

The saved files in `results/` support the report's array evaluation:

- `array-scores/` contains the JPAMB output for the 20 array methods, including the initial sign baseline and the current domains with and without boundary testing.
- `abstraction-comparison.csv` contains the predictions and reference labels for the 16-method warning comparison.
- `guided-tests.json` contains the recorded static outcomes and guided inputs for the seven test-generation cases. The timing values are from the original run, on one machine.

The 20-method runs used three iterations and a five-second timeout per method. The initial baseline used static analyzer commit `8d5d79c` with the current JPAMB runtime. The current score runs were made from commit `114942d` on the `reproduce-report-results` branch. The saved results are from those runs; times may change when rerun.

## Run the comparisons again

Follow the setup in the repository's main README first. Run these commands from the repository root:

```sh
# 20 methods: current domains, with and without boundary testing
./report-evaluation/scripts/run_array_comparisons.sh

# Seven guided-test cases and the getElement example
./report-evaluation/scripts/run_guided_tests.sh

# 16-method static warning comparison
.jpamb-eval/bin/python report-evaluation/scripts/evaluate_abstraction_cases.py

# Initial analyzer and current domains, static only
./report-evaluation/scripts/run_history_comparison.sh
```

The first two scripts write to `report-evaluation/reruns/`. The warning and historical scripts overwrite their corresponding saved results, so copy those files first if you want to keep the original measurements. The benchmark includes methods added by the group. The seven manually selected cases and the 16-method labels are described in the paper; those labels are also in the warning comparison script.
