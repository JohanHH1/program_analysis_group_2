"""Evaluate concrete annotated array cases against abstract execution."""

import csv
import os
import signal
import subprocess
import sys
from contextlib import redirect_stderr
from pathlib import Path

from abstractions import Interval, SignInterval, SignIntervalList, SignSet
from static import AbstractInterpreter

import jpamb

METHODS = {
    "safeExample",
    "unsafeExample",
    "varOutOfBounds",
    "getElement",
    "getElementAtInputIndex",
    "getElementAtDoubledIndex",
    "binarySearch",
    "arraySumIsLarge",
    "allPrimesArePositive",
}
DOMAINS = {
    "sign": SignSet,
    "interval": Interval,
    "sign+interval": SignInterval,
    "sign+interval+list": SignIntervalList,
}
IMAGE = "ghcr.io/kalhauge/jvm2json:jdk-latest"


def timeout_handler(signum, frame):
    raise TimeoutError("analysis exceeded 3 seconds")


signal.signal(signal.SIGALRM, timeout_handler)
suite, effect = jpamb.setup()
cases = [
    case
    for case in suite.cases(eff=effect)
    if case.methodid.classname.encode() in {"jpamb.cases.Arrays", "jpamb.cases.Calls"}
    and case.methodid.extension.name in METHODS
]
writer = csv.writer(sys.stdout)
writer.writerow(
    [
        "method",
        "input",
        "declared",
        "java_result",
        "domain",
        "analysis_outcomes",
        "bounds_classification",
    ]
)
for case in cases:
    java = subprocess.run(
        [
            "docker",
            "run",
            "--rm",
            "-v",
            f"{Path.cwd()}:/workspace",
            "-w",
            "/workspace",
            IMAGE,
            "java",
            "-cp",
            "target/classes",
            "-ea",
            "jpamb.Runtime",
            str(case.methodid),
            case.input.encode(),
        ],
        capture_output=True,
        text=True,
        check=True,
        timeout=30,
    )
    java_result = java.stdout.strip().splitlines()[-1]
    if java_result != case.result:
        raise RuntimeError(f"{case}: Java returned {java_result}")
    for name, domain in DOMAINS.items():
        outcome = set()
        try:
            signal.alarm(3)
            with open(os.devnull, "w") as sink, redirect_stderr(sink):
                bc = jpamb.Bytecode(suite, effect, {})
                analysis = AbstractInterpreter.initial(
                    bc, case.methodid, case.input, domain
                )
                while analysis.worklist:
                    _, finals = analysis.step()
                    outcome.update(finals)
        except TimeoutError:
            classification = "timeout"
        except Exception as error:  # noqa: BLE001 - record failures per case
            classification = f"error: {type(error).__name__}: {error}"
        else:
            predicted = "out of bounds" in outcome
            actual = java_result == "out of bounds"
            classification = {
                (True, True): "correct detection",
                (True, False): "false alarm",
                (False, True): "missed error",
                (False, False): "correct no-warning",
            }[predicted, actual]
        finally:
            signal.alarm(0)
        writer.writerow(
            [
                str(case.methodid),
                case.input.encode(),
                case.result,
                java_result,
                name,
                " | ".join(sorted(outcome)),
                classification,
            ]
        )
