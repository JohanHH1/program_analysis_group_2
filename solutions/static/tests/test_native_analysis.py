import os
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
NATIVE = ROOT / "solutions/static/build/static-analysis-native"
pytestmark = pytest.mark.skipif(
    not NATIVE.is_file(), reason="build the optional C analyzer first"
)


@pytest.mark.parametrize(
    "method,expected",
    [
        ("Simple.divideByZero:()I", {"divide by zero"}),
        ("Dependent.safeDivByN:(I)I", {"ok"}),
        ("Arrays.arrayIsNull:()V", {"null pointer"}),
        ("Calls.callsAssertFalse:()V", {"ok", "assertion error"}),
        ("Loops.forever:()V", {"*"}),
    ],
)
def test_native_without_python(method, expected):
    proc = subprocess.run(
        [NATIVE, "jpamb.cases." + method],
        cwd=ROOT,
        env={**os.environ, "PATH": "", "JPAMB_DOMAIN": "sign+interval+list"},
        text=True,
        capture_output=True,
        check=True,
    )
    predictions = dict(line.split(";") for line in proc.stdout.splitlines())
    assert len(predictions) == 6
    assert {key for key, value in predictions.items() if value == "maybe"} == expected


@pytest.mark.parametrize(
    "domain,method",
    [
        ("sign", "Simple.justReturn:()I"),
        ("list", "Arrays.arrayContent:()V"),
    ],
)
def test_delegate_entire_method(tmp_path, domain, method):
    fallback = tmp_path / "static-analysis"
    fallback.write_text('#!/bin/sh\nprintf "%s\\n" "$1"\n')
    fallback.chmod(0o755)
    method_id = "jpamb.cases." + method
    proc = subprocess.run(
        [NATIVE, method_id],
        cwd=ROOT,
        env={**os.environ, "PATH": str(tmp_path), "JPAMB_DOMAIN": domain},
        text=True,
        capture_output=True,
        check=True,
    )
    assert proc.stdout == method_id + "\n"


STANDALONE = ROOT / "solutions/static/build/static-analysis-c"


@pytest.mark.skipif(
    not STANDALONE.is_file(), reason="build the standalone analyzer first"
)
@pytest.mark.parametrize(
    "domain,assertion,bounds",
    [
        ("sign", "maybe", "maybe"),
        ("interval", "maybe", "no"),
        ("sign+interval", "maybe", "no"),
        ("list-only", "maybe", "maybe"),
        ("sign+list", "maybe", "maybe"),
        ("interval+list", "no", "no"),
        ("sign+interval+list", "no", "no"),
    ],
)
def test_standalone_domains_without_python(domain, assertion, bounds):
    proc = subprocess.run(
        [STANDALONE, "jpamb.cases.Arrays.arrayContentAboveMinus13:()V"],
        cwd=ROOT,
        env={"PATH": "", "JPAMB_DOMAIN": domain},
        capture_output=True,
        text=True,
        check=True,
    )
    result = dict(line.split(";") for line in proc.stdout.splitlines())
    assert result["assertion error"] == assertion
    assert result["out of bounds"] == bounds
    assert result["ok"] == "maybe"
