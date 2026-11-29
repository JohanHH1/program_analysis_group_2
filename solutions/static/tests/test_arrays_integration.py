"""Check the compiled JPAMB array corpus, including known precision limits."""

import os
import subprocess
import sys
from dataclasses import replace
from pathlib import Path

import pytest
from abstractions import (
    Interval,
    IntervalList,
    ListOnly,
    SignInterval,
    SignIntervalList,
    SignList,
)
from static import AbstractInterpreter, boundary_inputs, run_boundary_tests

import jpamb
import jvm

ROOT = Path(__file__).resolve().parents[3]
CASES = ROOT / "target/stats/cases.txt"
BUILT = ROOT / "target/decompiled/jpamb/cases/Arrays.json"
PARAMS = []
if CASES.exists() and BUILT.exists():
    for line in CASES.read_text().splitlines():
        if line.startswith("jpamb.cases.Arrays."):
            method, rest = line.split(None, 1)
            inputs, expected = rest.rsplit(" -> ", 1)
            PARAMS.append((method, inputs, expected))


def run_array_case(method, inputs, domain):
    suite, eff = jpamb.setup()
    bc = jpamb.Bytecode(suite, eff, {})
    ai = AbstractInterpreter.initial(bc, jpamb.parse_methodid(method), inputs, domain)
    outcomes = set()
    for _ in range(1000):
        if not ai.worklist:
            break
        _, finals = ai.step()
        outcomes |= finals
    assert not ai.worklist, "analysis failed to converge"
    return outcomes, ai.findings


@pytest.mark.parametrize("method, inputs, expected", PARAMS)
@pytest.mark.parametrize("domain", [ListOnly, SignList, IntervalList, SignIntervalList])
def test_built_array_case(method, inputs, expected, domain):
    outcomes, _ = run_array_case(method, jpamb.Input.decode(inputs), domain)
    assert expected in outcomes, "analysis missed the declared concrete outcome"
    name = method.split(".")[-1].split(":")[0]
    if domain is SignIntervalList and name not in {
        "arrayContent",
        "arraySumIsLarge",
        "binarySearch",
        "unsafeIndexFromArray",  # Weak array stores retain extra possible values.
    }:
        assert outcomes == {expected}


@pytest.mark.parametrize("domain", [SignInterval, SignIntervalList])
def test_array_contents_reach_the_assertion(domain):
    outcomes, _ = run_array_case(
        "jpamb.cases.Arrays.arrayContentAboveMinus13:()V", None, domain
    )
    assert outcomes == (
        {"ok"} if domain is SignIntervalList else {"ok", "assertion error"}
    )


@pytest.mark.parametrize(
    "method, domain, expected",
    [
        ("safeIndexFromArray", SignInterval, {"ok", "out of bounds"}),
        ("safeIndexFromArray", SignIntervalList, {"ok"}),
        ("unsafeIndexFromArray", SignInterval, {"ok", "out of bounds"}),
        ("unsafeIndexFromArray", SignIntervalList, {"ok", "out of bounds"}),
    ],
)
def test_array_contents_used_as_index(method, domain, expected):
    outcomes, _ = run_array_case(f"jpamb.cases.Arrays.{method}:(I)I", None, domain)
    assert outcomes == expected


@pytest.mark.parametrize("domain", [SignInterval, SignIntervalList])
def test_unsafe_example_keeps_boundary_evidence(domain):
    outcomes, findings = run_array_case(
        "jpamb.cases.Arrays.unsafeExample:(I)I", None, domain
    )
    assert outcomes == {"ok", "out of bounds"}
    [finding] = findings.values()
    assert finding.index.interval == Interval(0, 5)
    assert (
        finding.array_length
        if isinstance(finding.array_length, Interval)
        else finding.array_length.interval
    ) == Interval(5, 5)
    assert boundary_inputs(finding) == [-1, 0, 4, 5]


def test_null_branch_preserves_the_other_branch_array_length():
    outcomes, _ = run_array_case(
        "jpamb.cases.Arrays.arraySometimesNull:(I)V", None, SignIntervalList
    )
    assert outcomes == {"null pointer", "out of bounds"}


@pytest.mark.parametrize("domain", [ListOnly, SignList, IntervalList, SignIntervalList])
@pytest.mark.parametrize(
    "length, expected",
    [
        (
            3,
            [
                (-2, "out of bounds", True),
                (-1, "ok", False),
                (1, "ok", False),
                (2, "out of bounds", True),
            ],
        ),
        (
            5,
            [
                (-2, "out of bounds", True),
                (-1, "ok", False),
                (3, "ok", False),
                (4, "out of bounds", True),
            ],
        ),
    ],
)
def test_known_array_length_confirms_offset_boundaries(domain, length, expected):
    suite, eff = jpamb.setup()
    bc = jpamb.Bytecode(suite, eff, {})
    method = jpamb.parse_methodid("jpamb.cases.Arrays.getElement:([II)I")
    ai = AbstractInterpreter.initial(
        bc, method, None, domain, array_lengths={0: length}
    )
    while ai.worklist:
        ai.step()
    [finding] = ai.findings.values()
    results = run_boundary_tests(bc, finding, array_length=length)
    assert [
        (r.input_value, r.outcome, r.confirmed_bounds_error) for r in results
    ] == expected
    assert all(r.reached_access for r in results)


@pytest.mark.parametrize(
    "method, extra_args, message",
    [
        (
            "getElement:([II)I",
            [],
            "Boundary tests unavailable: the array length is not a known supported constant.",
        ),
        ("getElementAtDoubledIndex:(I)I", [], "confirmed bounds error=True"),
        ("getElement:([II)I", ["--array-length", "5"], "confirmed bounds error=True"),
    ],
)
def test_analysis_reports_findings_and_boundary_status(method, extra_args, message):
    command = [sys.executable, "-c", "from static import analyse; analyse()"]
    command += extra_args + ["jpamb.cases.Arrays." + method]
    result = subprocess.run(
        command,
        cwd=ROOT,
        env={**os.environ, "JPAMB_DOMAIN": "sign+interval+list"},
        text=True,
        capture_output=True,
        check=True,
    )
    expected_category = "confirmed" if message == "confirmed bounds error=True" else "maybe"
    assert f"out of bounds;{expected_category}" in result.stdout
    assert (
        "Cause: the index may be negative or greater than or equal to the array length."
        in result.stderr
    )
    assert "Suggested correction: check that 0 <= index < array.length" in result.stderr
    assert message in result.stderr
@pytest.mark.parametrize(
    "multiplier, expected",
    [
        (2, [(-1, "out of bounds"), (0, "ok"), (1, "ok"), (2, "out of bounds")]),
        (3, [(-1, "out of bounds"), (0, "ok"), (1, "out of bounds")]),
        (-2, [(-2, "out of bounds"), (-1, "ok"), (0, "ok"), (1, "out of bounds")]),
        (0, []),
    ],
)
def test_multiplication_boundary_candidates(multiplier, expected):
    suite, eff = jpamb.setup()
    bc = jpamb.Bytecode(suite, eff, {})
    method_id = jpamb.parse_methodid("jpamb.cases.Arrays.getElementAtDoubledIndex:(I)I")
    method = bc.getmethod(method_id)
    opcodes = list(method.opcodes)
    for index, opcode in enumerate(opcodes):
        if isinstance(opcode, jvm.Binary) and opcode.operant == jvm.BinaryOpr.Mul:
            opcodes[index - 1] = replace(opcodes[index - 1], value=multiplier)
            break
    else:
        pytest.fail("expected a multiplication in the compiled test method")
    bc.methods[method_id] = replace(method, opcodes=opcodes)

    ai = AbstractInterpreter.initial(bc, method_id, None, SignIntervalList)
    while ai.worklist:
        ai.step()
    if multiplier == 0:
        assert not ai.findings
        return
    [finding] = ai.findings.values()
    results = run_boundary_tests(bc, finding)
    assert [(result.input_value, result.outcome) for result in results] == expected
    assert all(result.reached_access for result in results)
    assert all(
        result.confirmed_bounds_error == (result.outcome == "out of bounds")
        for result in results
    )


@pytest.mark.parametrize("constant_first", [False, True])
def test_direct_multiplication_index(constant_first):
    suite, eff = jpamb.setup()
    bc = jpamb.Bytecode(suite, eff, {})
    method_id = jpamb.parse_methodid("jpamb.cases.Arrays.getElementAtDoubledIndex:(I)I")
    method = bc.getmethod(method_id)
    ops = method.opcodes
    operands = [ops[15], ops[16]]
    if constant_first:
        operands.reverse()
    opcodes = ops[:15] + [ops[19], *operands, ops[17], ops[21], ops[22]]
    bc.methods[method_id] = replace(method, opcodes=opcodes)

    ai = AbstractInterpreter.initial(bc, method_id, None, SignIntervalList)
    while ai.worklist:
        ai.step()
    [finding] = ai.findings.values()
    assert boundary_inputs(finding) == [-1, 0, 1, 2]
    results = run_boundary_tests(bc, finding)
    assert [result.outcome for result in results] == [
        "out of bounds",
        "ok",
        "ok",
        "out of bounds",
    ]


def test_multiplication_candidates_avoid_integer_overflow():
    _, findings = run_array_case(
        "jpamb.cases.Arrays.getElementAtDoubledIndex:(I)I",
        None,
        SignIntervalList,
    )
    [finding] = findings.values()
    for multiplier in (-(1 << 31), (1 << 31) - 1):
        candidates = boundary_inputs(replace(finding, input_multiplier=multiplier))
        assert candidates
        assert all(-(1 << 31) <= value * multiplier < (1 << 31) for value in candidates)


def test_array_write_has_a_detailed_finding():
    command = [
        sys.executable,
        "-c",
        "from static import analyse; analyse()",
        "jpamb.cases.Arrays.arrayOutOfBounds:()V",
    ]
    result = subprocess.run(
        command,
        cwd=ROOT,
        env={**os.environ, "JPAMB_DOMAIN": "sign+interval+list"},
        text=True,
        capture_output=True,
        check=True,
    )
    assert "out of bounds;maybe" in result.stdout
    assert "Possible array-write bounds error at " in result.stderr
    assert "index=" in result.stderr and "array length=" in result.stderr
    assert "Cause:" in result.stderr
    assert "before writing" in result.stderr
    assert "Boundary tests unavailable:" in result.stderr


def test_input_dependent_array_write_confirms_boundary_errors():
    suite, eff = jpamb.setup()
    bc = jpamb.Bytecode(suite, eff, {})
    method_id = jpamb.parse_methodid("jpamb.cases.Arrays.getElementAtDoubledIndex:(I)I")
    method = bc.getmethod(method_id)
    push_value = jvm.Opcode.from_json(
        {
            "opr": "push",
            "offset": 0,
            "value": {"type": "integer", "value": 1},
        }
    )
    store = jvm.Opcode.from_json({"opr": "array_store", "offset": 0, "type": "int"})
    opcodes = method.opcodes[:21] + [push_value, store, push_value, method.opcodes[22]]
    bc.methods[method_id] = replace(method, opcodes=opcodes)

    ai = AbstractInterpreter.initial(bc, method_id, None, SignIntervalList)
    while ai.worklist:
        ai.step()
    [finding] = ai.findings.values()
    assert finding.is_store
    results = run_boundary_tests(bc, finding)
    assert [
        (result.input_value, result.outcome, result.confirmed_bounds_error)
        for result in results
    ] == [
        (-1, "out of bounds", True),
        (0, "ok", False),
        (1, "ok", False),
        (2, "out of bounds", True),
    ]
