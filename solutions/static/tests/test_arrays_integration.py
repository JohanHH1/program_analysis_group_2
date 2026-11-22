"""Check the compiled JPAMB array corpus, including known precision limits."""
from pathlib import Path

import pytest
import jpamb
from abstractions import Interval, IntervalList, ListOnly, SignList, SignInterval, SignIntervalList
from static import AbstractInterpreter, boundary_inputs, run_boundary_tests

ROOT = Path(__file__).resolve().parents[3]
CASES = ROOT / 'target/stats/cases.txt'
BUILT = ROOT / 'target/decompiled/jpamb/cases/Arrays.json'
PARAMS = []
if CASES.exists() and BUILT.exists():
    for line in CASES.read_text().splitlines():
        if line.startswith('jpamb.cases.Arrays.'):
            method, rest = line.split(None, 1)
            inputs, expected = rest.rsplit(' -> ', 1)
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
    assert not ai.worklist, 'analysis failed to converge'
    return outcomes, ai.findings


@pytest.mark.parametrize('method, inputs, expected', PARAMS)
@pytest.mark.parametrize("domain", [ListOnly, SignList, IntervalList, SignIntervalList])
def test_built_array_case(method, inputs, expected, domain):
    outcomes, _ = run_array_case(method, jpamb.Input.decode(inputs), domain)
    assert expected in outcomes, 'analysis missed the declared concrete outcome'
    name = method.split('.')[-1].split(':')[0]
    if domain is SignIntervalList and name not in {'arrayContent', 'arraySumIsLarge', 'binarySearch'}:
        assert outcomes == {expected}


@pytest.mark.parametrize('domain', [SignInterval, SignIntervalList])
def test_array_contents_reach_the_assertion(domain):
    outcomes, _ = run_array_case('jpamb.cases.Arrays.arrayContentAboveMinus13:()V', None, domain)
    assert outcomes == ({'ok'} if domain is SignIntervalList else {'ok', 'assertion error'})


@pytest.mark.parametrize('domain', [SignInterval, SignIntervalList])
def test_unsafe_example_keeps_boundary_evidence(domain):
    outcomes, findings = run_array_case('jpamb.cases.Arrays.unsafeExample:(I)I', None, domain)
    assert outcomes == {'ok', 'out of bounds'}
    [finding] = findings.values()
    assert finding.index.interval == Interval(0, 5)
    assert (finding.array_length if isinstance(finding.array_length, Interval)
            else finding.array_length.interval) == Interval(5, 5)
    assert boundary_inputs(finding) == [-1, 0, 4, 5]


def test_null_branch_preserves_the_other_branch_array_length():
    outcomes, _ = run_array_case('jpamb.cases.Arrays.arraySometimesNull:(I)V', None, SignIntervalList)
    assert outcomes == {'null pointer', 'out of bounds'}


@pytest.mark.parametrize("domain", [ListOnly, SignList, IntervalList, SignIntervalList])
def test_known_array_length_confirms_offset_boundaries(domain):
    suite, eff = jpamb.setup()
    bc = jpamb.Bytecode(suite, eff, {})
    method = jpamb.parse_methodid("jpamb.cases.Arrays.getElement:([II)I")
    ai = AbstractInterpreter.initial(bc, method, None, domain, array_lengths={0: 3})
    while ai.worklist:
        ai.step()
    [finding] = ai.findings.values()
    results = run_boundary_tests(bc, finding, array_length=3)
    assert [(r.input_value, r.outcome, r.confirmed_bounds_error) for r in results] == [
        (-2, "out of bounds", True), (-1, "ok", False),
        (1, "ok", False), (2, "out of bounds", True),
    ]
