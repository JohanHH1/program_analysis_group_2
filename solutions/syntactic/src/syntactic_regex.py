#!/usr/bin/env python3
"""A very stupid syntactic analysis, that only checks for assertion errors."""

import logging
import re
import sys
from pathlib import Path

import jpamb


def check_divide(rest):
    divide_or_end = re.search(r"/|(^\s*})", rest, re.MULTILINE)
   
    divide_found = divide_or_end.group(0) == "/"
    
    if divide_found:
        print("divide by zero;found-div")
    else:
        print("divide by zero;not-found-div")
        


def check_assert(rest):
    assert_or_end = re.search(
        r"assert\s+([^;]+);|(^\s*})",
        rest,
        re.MULTILINE,
    )
    
    if assert_or_end.group(1) is not None:
        expression = assert_or_end.group(1).strip()

        if expression == "false":
            print("assertion error;found-assert-false")

        elif expression == "true":
            print("ok;found")
            print("assertion error;found")

        else:
            print("assertion error;maybe-assert")
    else:
        print("assertion error;not-found-assert")

    if assert_or_end.group(1) is None or assert_or_end.group(1).strip() != "true":
        print("ok;found")


def check_null_pointer(rest):
    null_pointer_or_end = re.search(r"\[\]\s*=\s*null|(^\s*})", rest, re.MULTILINE)

    null_pointer_found = bool(
        re.fullmatch(r"\[\]\s*=\s*null", null_pointer_or_end.group(0))
    )

    if null_pointer_found:
        print("null pointer;found-nullpointer")
    else:
        print("null pointer;not-found-nullpointer")
def check_loop(rest):
    loop_found = True

    if loop_found:
        print("*;found-loop")
    else:
        print("*;not-loop")

def check_out_of_bounds(rest):
    out_of_bounds_or_end = re.search(
        r"\[[^\]\n]+\]|(^\s*})",
        rest,
        re.MULTILINE,
    )

    out_of_bounds_found = out_of_bounds_or_end.group(1) is None

    if out_of_bounds_found:
        print("out of bounds;maybe")
    else:
        print("out of bounds;not-found")

def check_loop(rest):
    loop_found = re.search(f"while", rest, re.MULTILINE)
    if loop_found:
        print("*;loop-found")
    else:
        print("*;loop-not-found")


def main():
    absmethodid = jpamb.getmethodid(
        "syntaxer",
        "1.0",
        "Spaghetti Arms and Home Gnome",
        ["syntactic", "python"],
        for_science=True,
    )

    log = logging
    log.basicConfig(level=logging.DEBUG)
    log.debug(Path.cwd())

    suite, _ = jpamb.setup()

    srcfile = suite.sourcefile(absmethodid.classname).relative_to(Path.cwd())

    with open(srcfile, "r") as f:
        log.debug("parse sourcefile %s", srcfile)
        content = f.read()

    res = re.search(rf".* {absmethodid.methodid.name}\(.*\)", content)

    if not res:
        log.error("Could not find method")
        sys.exit(1)

    log.debug(f"found {res}")
    rest = content[res.end(0) : -1]



    check_assert(rest)
    check_divide(rest)
    check_out_of_bounds(rest)
    check_loop(rest)
    check_null_pointer(rest)