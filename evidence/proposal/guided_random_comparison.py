"""Compare generated boundary inputs with random inputs on four array methods."""

import argparse
import csv
import io
import json
import platform
import random
import subprocess
import time
from contextlib import redirect_stderr
from datetime import UTC, datetime
from pathlib import Path

import dynamic
from abstractions import SignIntervalList
from static import AbstractInterpreter, boundary_inputs

import jpamb

IMAGE = "ghcr.io/kalhauge/jvm2json@sha256:86c333ed74caf4459a17b05cd03b7b32f3bd5814b7826aa0da7f9a260562b377"
METHODS = (
    ("varOutOfBounds", "jpamb.cases.Arrays.varOutOfBounds:(I)I", None),
    ("getElement", "jpamb.cases.Arrays.getElement:([II)I", 5),
    ("getElementAtInputIndex", "jpamb.cases.Arrays.getElementAtInputIndex:(I)I", None),
    (
        "getElementAtDoubledIndex",
        "jpamb.cases.Arrays.getElementAtDoubledIndex:(I)I",
        None,
    ),
)
LOW, HIGH = -10, 10
BUDGET = 4
SEEDS = range(30)
STEP_LIMIT = 100


def arguments(value, array_length):
    values = [jpamb.case.Int(value)]
    if array_length is not None:
        values.insert(0, jpamb.case.Array(jpamb.jvm.Int(), (0,) * array_length))
    return jpamb.Input(tuple(values))


def execute(bc, method, inputs, target):
    state = dynamic.initial(bc, method, inputs)
    reached = False
    for step in range(1, STEP_LIMIT + 1):
        pc, state = dynamic.step(bc, state)
        reached |= pc == target
        if isinstance(state, str):
            return state, reached, state == "out of bounds" and pc == target, step
    return "step limit", reached, False, STEP_LIMIT


def analyze(bc, method, array_length):
    sizes = {0: array_length} if array_length is not None else None
    ai = AbstractInterpreter.initial(
        bc, method, None, SignIntervalList, array_lengths=sizes
    )
    while ai.worklist:
        ai.step()
    if len(ai.findings) != 1:
        raise RuntimeError(f"{method}: expected one finding, got {len(ai.findings)}")
    finding = next(iter(ai.findings.values()))
    candidates = [value for value in boundary_inputs(finding) if LOW <= value <= HIGH]
    return bc, finding, candidates


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def java_oracle(cases):
    lines = "".join(f"{method}|{inputs.encode()}\n" for _, method, _, inputs in cases)
    shell = r"""while IFS='|' read -r method args; do
        result=$(java -cp target/classes -ea jpamb.Runtime "$method" "$args" 2>/dev/null) || exit 1
        printf '%s\n' "$result"
    done"""
    result = subprocess.run(
        [
            "docker",
            "run",
            "--rm",
            "-i",
            "-v",
            f"{Path.cwd()}:/workspace",
            "-w",
            "/workspace",
            IMAGE,
            "sh",
            "-c",
            shell,
        ],
        input=lines,
        text=True,
        capture_output=True,
        check=True,
        timeout=120,
    )
    outcomes = result.stdout.splitlines()
    if len(outcomes) != len(cases):
        raise RuntimeError(
            f"Java oracle returned {len(outcomes)} results for {len(cases)} inputs"
        )
    return outcomes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    options = parser.parse_args()
    options.output.mkdir(parents=True, exist_ok=True)
    suite, effect = jpamb.setup()
    cases = []
    targets = {}
    with redirect_stderr(io.StringIO()):
        for name, method_text, array_length in METHODS:
            method = jpamb.parse_methodid(method_text)
            bc = jpamb.Bytecode(suite, effect, {})
            bc, finding, _ = analyze(bc, method, array_length)
            targets[name] = finding.pc
            for value in range(LOW, HIGH + 1):
                inputs = arguments(value, array_length)
                outcome, reached, confirmed, steps = execute(
                    bc, method, inputs, finding.pc
                )
                cases.append(
                    (name, method, value, inputs, outcome, reached, confirmed, steps)
                )

    java_results = java_oracle([case[:4] for case in cases])
    oracle_rows = []
    for (name, method, value, inputs, outcome, reached, confirmed, steps), java in zip(
        cases, java_results
    ):
        if java != outcome:
            raise RuntimeError(
                f"{method} {inputs.encode()}: Java={java}, interpreter={outcome}"
            )
        if (
            outcome not in ("ok", "out of bounds")
            or not reached
            or (outcome == "out of bounds") != confirmed
        ):
            raise RuntimeError(
                f"{method} {inputs.encode()}: unexpected result {outcome}, reached={reached}"
            )
        oracle_rows.append(
            {
                "method": name,
                "input": value,
                "arguments": inputs.encode(),
                "java_outcome": java,
                "interpreter_outcome": outcome,
                "target_reached": reached,
                "confirmed_error": confirmed,
                "steps": steps,
            }
        )
    write_csv(options.output / "oracle.csv", oracle_rows)

    runs, executions = [], []
    for name, method_text, array_length in METHODS:
        method = jpamb.parse_methodid(method_text)
        for seed in SEEDS:
            strategies = ("guided", "random") if seed % 2 == 0 else ("random", "guided")
            for run_order, strategy in enumerate(strategies, 1):
                started = time.perf_counter_ns()
                bc = jpamb.Bytecode(suite, effect, {})
                with redirect_stderr(io.StringIO()):
                    if strategy == "guided":
                        bc, finding, candidates = analyze(bc, method, array_length)
                        target = finding.pc
                    else:
                        # Loading the method is part of both strategies' preparation time.
                        bc.getmethod(method)
                        target = targets[name]
                        candidates = random.Random(seed).sample(
                            range(LOW, HIGH + 1), BUDGET
                        )
                preparation_ns = time.perf_counter_ns() - started

                first_error = None
                execution_ns = 0
                for ordinal, value in enumerate(candidates[:BUDGET], 1):
                    inputs = arguments(value, array_length)
                    start_test = time.perf_counter_ns()
                    with redirect_stderr(io.StringIO()):
                        outcome, reached, confirmed, steps = execute(
                            bc, method, inputs, target
                        )
                    elapsed_ns = time.perf_counter_ns() - start_test
                    execution_ns += elapsed_ns
                    if outcome not in ("ok", "out of bounds"):
                        raise RuntimeError(f"{method} {inputs.encode()}: {outcome}")
                    executions.append(
                        {
                            "method": name,
                            "strategy": strategy,
                            "seed": seed,
                            "ordinal": ordinal,
                            "input": value,
                            "arguments": inputs.encode(),
                            "outcome": outcome,
                            "target_reached": reached,
                            "confirmed_error": confirmed,
                            "steps": steps,
                            "execution_ns": elapsed_ns,
                        }
                    )
                    if confirmed:
                        first_error = ordinal
                        break
                total_ns = time.perf_counter_ns() - started
                runs.append(
                    {
                        "method": name,
                        "strategy": strategy,
                        "seed": seed,
                        "run_order": run_order,
                        "input_min": LOW,
                        "input_max": HIGH,
                        "budget": BUDGET,
                        "array_length": "" if array_length is None else array_length,
                        "candidate_count": len(candidates),
                        "tests_run": min(first_error or BUDGET, len(candidates)),
                        "first_error_test": "" if first_error is None else first_error,
                        "found_error": first_error is not None,
                        "preparation_ns": preparation_ns,
                        "execution_ns": execution_ns,
                        "total_ns": total_ns,
                        "time_to_error_ns": "" if first_error is None else total_ns,
                    }
                )
    write_csv(options.output / "runs.csv", runs)
    write_csv(options.output / "executions.csv", executions)
    metadata = {
        "timestamp_utc": datetime.now(UTC).isoformat(),
        "git_head": subprocess.run(
            ["git", "rev-parse", "HEAD"], text=True, capture_output=True, check=True
        ).stdout.strip(),
        "python": platform.python_version(),
        "platform": platform.platform(),
        "java_image": IMAGE,
        "domain": "sign+interval+list",
        "input_range_inclusive": [LOW, HIGH],
        "budget": BUDGET,
        "random_seeds": [0, 29],
        "random_sampling": "uniform without replacement",
        "run_order": "guided first for even seeds, random first for odd seeds",
        "array_input": "five zero integers",
        "max_concrete_steps": STEP_LIMIT,
        "timing": "in-process wall time; includes method loading, guided analysis or random sampling, execution, and harness overhead; Java verification is excluded",
        "oracle_cases": len(oracle_rows),
        "campaigns": len(runs),
    }
    (options.output / "metadata.json").write_text(json.dumps(metadata, indent=2) + "\n")
    print(f"Java and dynamic interpreter agree on {len(oracle_rows)} inputs.")
    print(
        f"Saved {len(runs)} campaigns and {len(executions)} concrete executions to {options.output}."
    )


if __name__ == "__main__":
    main()
