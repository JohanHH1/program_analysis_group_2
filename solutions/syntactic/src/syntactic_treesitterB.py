#!/usr/bin/env python3
"""A very stupid syntactic analysis, that only checks for assertion errors."""

import logging
import sys
from pathlib import Path

import tree_sitter
import tree_sitter_java

import jpamb

JAVA_LANGUAGE = tree_sitter.Language(tree_sitter_java.language())

# visist every node in the tree, depth-first search
def _walk(node):
    yield node
    for child in node.named_children:
        yield from _walk(child)

def extract_array_lengths(source):
    #What arrays are declared, and how long are they?

    # Convert the Java source into a Tree-sitter syntax tree
    parser = tree_sitter.Parser(JAVA_LANGUAGE)
    source_bytes = source.encode() if isinstance(source, str) else source
    tree = parser.parse(source_bytes)
    array_lengths = {}

    #seach every node
    for node in _walk(tree.root_node):
        # looks fo declarations:
        # int[] values = {10, 20, 30};
        if node.type != "variable_declarator":
            continue

        array_name_node = node.child_by_field_name("name")
        array_value_node = node.child_by_field_name("value")

        # Ignore non-array declarations and arrays whose value is unknown.
        if array_name_node is None:
            continue
        if array_value_node is None:
            continue
        if array_value_node.type != "array_initializer":
            continue

        array_name = array_name_node.text.decode()
        array_length = len(array_value_node.named_children)

        array_lengths[array_name] = array_length

    return array_lengths


def allowed_index_range(array_length):
    """Return the valid zero-based indexes for an array length."""
    return range(array_length)

def extract_array_accesses(body):
    # what to search for (AST nodes of type array_access (values[index])):
        array_q = tree_sitter.Query(JAVA_LANGUAGE, "(array_access) @array",)
    
        # array_captures: "array": [node1, node2, ...]
        array_captures = tree_sitter.QueryCursor(array_q).captures(body)

        accesses = []
    
        for node in array_captures.get("array", []):
            array_node = node.child_by_field_name("array")
            index_node = node.child_by_field_name("index")

            accesses.append(
                {
                    "array": array_node.text.decode(),
                    "index": index_node.text.decode(),
                    "start": node.start_point,
                    "end": node.end_point,
                }
            )    

        return accesses

def classify_array_access(access, array_lengths):
    array_name = access["array"]
    index_text = access["index"]

    #look up length of specific array
    array_length = array_lengths.get(array_name)

    if array_length is None:
        return "unknown"
    
    try:
        index = int(index_text)
    except ValueError:
        return "unknown"
    
    if index in allowed_index_range(array_length):
        return "safe"
    else:
        return "unsafe"


def main():
    methodid = jpamb.getmethodid(
        "syntaxer",
        "1.0",
        "The Rice Theorem Cookers",
        ["syntactic", "python"],
        for_science=True,
    )

    JAVA_LANGUAGE = tree_sitter.Language(tree_sitter_java.language())
    parser = tree_sitter.Parser(JAVA_LANGUAGE)

    log = logging
    log.basicConfig(level=logging.DEBUG)

    suite, _ = jpamb.setup()

    srcfile = suite.sourcefile(methodid.classname).relative_to(Path.cwd())

    with open(srcfile, "rb") as f:
        log.debug("parse sourcefile %s", srcfile)
        source = f.read()
        tree = parser.parse(source)

    simple_classname = str(methodid.classname.name)

    log.debug(f"{simple_classname}")

    # To figure out how to write these you can consult the
    # https://tree-sitter.github.io/tree-sitter/playground
    class_q = tree_sitter.Query(
        JAVA_LANGUAGE,
        f"""
        (class_declaration 
            name: ((identifier) @class-name 
                   (#eq? @class-name "{simple_classname}"))) @class
    """,
    )

    for node in tree_sitter.QueryCursor(class_q).captures(tree.root_node)["class"]:
        break
    else:
        log.error(f"could not find a class of name {simple_classname} in {srcfile}")

        sys.exit(-1)

    # log.debug("Found class %s", node.range)

    method_name = methodid.extension.name

    method_q = tree_sitter.Query(
        JAVA_LANGUAGE,
        f"""
        (method_declaration name: 
          ((identifier) @method-name (#eq? @method-name "{method_name}"))
        ) @method
    """,
    )

    for snode in tree_sitter.QueryCursor(method_q).captures(node)["method"]:
        if not (p := snode.child_by_field_name("parameters")):
            log.debug(f"Could not find parameteres of {method_name}")
            continue

        params = [c for c in p.children if c.type == "formal_parameter"]

        if len(params) != len(methodid.extension.params):
            continue

        # log.debug(methodid.extension.params)
        # log.debug(params)

        for tn, t in zip(methodid.extension.params, params):
            if (tp := t.child_by_field_name("type")) is None:
                break

            if tp.text is None:
                break

            # todo check for type.
        else:
            method_node = snode
            break
    else:
        log.warning(
            f"could not find a method of name {method_name} in {simple_classname}"
        )
        sys.exit(-1)

    # log.debug("Found method %s %s", method_name, node.range)

    body = method_node.child_by_field_name("body") #before: node...
    assert body and body.text
    for t in body.text.splitlines():
        log.debug("line: %s", t.decode())

    # looks in cases/jpamb/cases/Arrays.java

    array_accesses = extract_array_accesses(body)

    array_lengths = extract_array_lengths(source)

    classifications = [
        classify_array_access(access, array_lengths)
        for access in array_accesses
    ]

    for access in array_accesses:
        print(
        f"array access: {access['array']} "
        f"[{access['index']}] "
        f"line {access['start'].row + 1}, "
        f"column {access['start'].column + 1}",
        file=sys.stderr,
    )

    if "unsafe" in classifications:
        print("out of bounds;found")
    elif "unknown" in classifications:
        print("out of bounds;maybe")
    else:
        print("out of bounds;not-found")


    assert_q = tree_sitter.Query(JAVA_LANGUAGE, """(assert_statement) @assert""")

    assert_found = any(
        capture_name == "assert"
        for capture_name, _ in tree_sitter.QueryCursor(assert_q).captures(body).items()
    )

    if assert_found:
        log.debug("Found assertion")
        print("assertion error;found")
    else:
        log.debug("No assertion")
        print("assertion error;not-found")

    for q in jpamb.QUERIES:
        if q not in ("assertion error", "out of bounds"):
            print(f"{q};skip")

    sys.exit(0)
