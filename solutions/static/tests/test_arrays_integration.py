"""Check the compiled JPAMB array corpus, including known precision limits."""
import contextlib
import io
from pathlib import Path

import pytest
import jpamb
from abstractions import SignIntervalList
from static import AbstractInterpreter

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


@pytest.mark.parametrize('method, inputs, expected', PARAMS)
def test_built_array_case(method, inputs, expected):
    suite, eff = jpamb.setup()
    bc = jpamb.Bytecode(suite, eff, {})
    ai = AbstractInterpreter.initial(bc, jpamb.parse_methodid(method),
                                     jpamb.Input.decode(inputs), SignIntervalList)
    outcomes = set()
    with contextlib.redirect_stderr(io.StringIO()):
        for _ in range(1000):
            if not ai.worklist:
                break
            _, finals = ai.step()
            outcomes |= finals
    assert not ai.worklist, 'analysis failed to converge'
    assert expected in outcomes, 'analysis missed the declared concrete outcome'
    name = method.split('.')[-1].split(':')[0]
    if name not in {'arrayContent', 'arraySumIsLarge', 'binarySearch'}:
        assert outcomes == {expected}
