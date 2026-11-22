"""Audit the CLI findings against the proposal's requested fields."""

import os
import subprocess

CASES = [
    ("offset", "jpamb.cases.Arrays.varOutOfBounds:(I)I", [], "generated"),
    ("direct", "jpamb.cases.Arrays.getElementAtInputIndex:(I)I", [], "generated"),
    ("multiplied", "jpamb.cases.Arrays.getElementAtDoubledIndex:(I)I", [], "generated"),
    (
        "array input",
        "jpamb.cases.Arrays.getElement:([II)I",
        ["--array-length", "5"],
        "generated",
    ),
    ("unknown length", "jpamb.cases.Arrays.getElement:([II)I", [], "unavailable"),
    ("guarded", "jpamb.cases.Arrays.unsafeExample:(I)I", [], "generated"),
    ("array write", "jpamb.cases.Arrays.arrayOutOfBounds:()V", [], "write"),
    ("safe", "jpamb.cases.Arrays.safeExample:(I)I", [], "safe"),
]
FIELDS = [
    "index=",
    "array length=",
    "Cause:",
    "Suggested correction:",
]
failed = False
for label, method, extra, kind in CASES:
    process = subprocess.run(
        ["static-analysis", *extra, method],
        env={**os.environ, "JPAMB_DOMAIN": "list", "PYTHONDONTWRITEBYTECODE": "1"},
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )
    if process.returncode:
        print(f"{label}: ERROR exit={process.returncode} {process.stderr[-300:]}")
        failed = True
        continue
    warning = "out of bounds;maybe" in process.stdout
    missing = [field for field in FIELDS if field not in process.stderr]
    if kind == "safe":
        ok = (
            "out of bounds;no" in process.stdout
            and "Possible array-read bounds error at " not in process.stderr
        )
        detail = "no bounds warning"
    elif kind == "write":
        ok = (
            warning
            and not missing
            and "Possible array-write bounds error at " in process.stderr
            and "Boundary tests unavailable:" in process.stderr
        )
        detail = (
            "all write finding fields present" if ok else f"missing fields={missing}"
        )
    else:
        status = (
            "Boundary test input="
            if kind == "generated"
            else "Boundary tests unavailable:"
        )
        ok = (
            warning
            and not missing
            and "Possible array-read bounds error at " in process.stderr
            and status in process.stderr
        )
        detail = (
            "all read finding fields present"
            if ok
            else f"missing fields={missing}, status={status in process.stderr}"
        )
    print(f"{label}: {'PASS' if ok else 'FAIL'} - {detail}")
    failed |= not ok
if failed:
    raise SystemExit(1)
