#!/usr/bin/env python3
import logging
import sys
from pathlib import Path

import jvm
import tree_sitter
import tree_sitter_java
from abstractions import Interval

import jpamb

JAVA_LANGUAGE = tree_sitter.Language(tree_sitter_java.language())


def _walk(node):
    yield node
    for child in node.named_children:
        yield from _walk(child)

def extract_array_lengths(source):
    parser = tree_sitter.Parser(JAVA_LANGUAGE)
    source_bytes = source.encode() if isinstance(source, str) else source
    tree = parser.parse(source_bytes)
    array_lengths = {}

    for node in _walk(tree.root_node):
        if node.type != "variable_declarator":
            continue

        array_name_node = node.child_by_field_name("name")
        array_value_node = node.child_by_field_name("value")

        if array_name_node is None:
            continue
        if array_value_node is None:
            continue
        array_name = array_name_node.text.decode()

        if array_value_node.type == "array_initializer":
            array_length = len(array_value_node.named_children)
        elif array_value_node.type == "array_creation_expression":
            dimensions = [
                child
                for child in array_value_node.named_children
                if child.type == "dimensions_expr"
            ]

            if len(dimensions) != 1 or len(dimensions[0].named_children) != 1:
                continue

            try:
                array_length = int(dimensions[0].named_children[0].text.decode())
            except ValueError:
                continue
        else:
            continue

        array_lengths[array_name] = array_length

    return array_lengths


def extract_variable_intervals(source, known_intervals=None):
    parser = tree_sitter.Parser(JAVA_LANGUAGE)
    source_bytes = source.encode() if isinstance(source, str) else source
    tree = parser.parse(source_bytes)
    variable_intervals = dict(known_intervals or {})

    for node in _walk(tree.root_node):
        if node.type == "assignment_expression":
            variable_node = node.child_by_field_name("left")
            value_node = node.child_by_field_name("right")

            if variable_node is None or value_node is None:
                continue

            variable_name = variable_node.text.decode()
            interval = index_to_interval(
                value_node.text.decode(),
                variable_intervals,
            )

            if interval is None:
                variable_intervals.pop(variable_name, None)
            else:
                variable_intervals[variable_name] = interval
            continue

        if node.type != "variable_declarator":
            continue

        variable_name_node = node.child_by_field_name("name")
        value_node = node.child_by_field_name("value")

        if variable_name_node is None or value_node is None:
            continue

        # Loop variables change during the loop, so they are not constants.
        declaration_node = node.parent
        if (
            declaration_node is not None
            and declaration_node.parent is not None
            and declaration_node.parent.type == "for_statement"
        ):
            continue

        interval = index_to_interval(value_node.text.decode(), variable_intervals)
        if interval is None:
            continue

        variable_name = variable_name_node.text.decode()
        variable_intervals[variable_name] = interval

    return variable_intervals


def extract_variable_expressions(source):
    parser = tree_sitter.Parser(JAVA_LANGUAGE)
    source_bytes = source.encode() if isinstance(source, str) else source
    tree = parser.parse(source_bytes)
    variable_expressions = {}

    for node in _walk(tree.root_node):
        if node.type == "assignment_expression":
            variable_node = node.child_by_field_name("left")
            value_node = node.child_by_field_name("right")
        elif node.type == "variable_declarator":
            variable_node = node.child_by_field_name("name")
            value_node = node.child_by_field_name("value")
        else:
            continue

        if variable_node is None or value_node is None:
            continue

        variable_expressions[variable_node.text.decode()] = value_node.text.decode()

    return variable_expressions


def extract_parameter_intervals(parameters_node):
    parameter_intervals = {}

    for parameter in parameters_node.named_children:
        if parameter.type != "formal_parameter":
            continue

        type_node = parameter.child_by_field_name("type")
        name_node = parameter.child_by_field_name("name")

        if type_node is None or name_node is None:
            continue

        if type_node.text.decode() != "int":
            continue

        # Without concrete input, an integer parameter may have any value.
        parameter_name = name_node.text.decode()
        parameter_intervals[parameter_name] = Interval.top()

    return parameter_intervals


def allowed_index_range(array_length):
    return range(array_length)


def classify_index_interval(index_interval, array_length):
    lower = index_interval.min
    upper = index_interval.max

    if lower is None or upper is None:
        return "maybe"

    if upper < 0 or lower >= array_length:
        return "unsafe"

    if lower >= 0 and upper < array_length:
        return "safe"

    # The interval contains both valid and invalid indexes.
    return "maybe"


def index_to_interval(index_text, variable_intervals):
    index_text = index_text.strip()

    try:
        constant = int(index_text)
    except ValueError:
        pass
    else:
        return Interval(constant, constant)

    if index_text in variable_intervals:
        return variable_intervals[index_text]

    # Support a variable plus an integer constant, such as input + 1.
    if "+" not in index_text:
        return None

    variable_name, constant_text = index_text.split("+", 1)
    variable_name = variable_name.strip()
    constant_text = constant_text.strip()

    if variable_name not in variable_intervals:
        return None

    try:
        constant = int(constant_text)
    except ValueError:
        return None

    variable_interval = variable_intervals[variable_name]
    constant_interval = Interval(constant, constant)

    result, _errors = variable_interval.arithmetic(
        constant_interval,
        jvm.BinaryOpr.Add,
    )

    return result


def extract_array_accesses(body):
    array_query = tree_sitter.Query(JAVA_LANGUAGE, "(array_access) @array")
    captures = tree_sitter.QueryCursor(array_query).captures(body)

    accesses = []

    for node in captures.get("array", []):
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

def classify_array_access(access, array_lengths, variable_intervals=None):
    array_name = access["array"]
    index_text = access["index"]

    if variable_intervals is None:
        variable_intervals = {}

    array_length = array_lengths.get(array_name)

    if array_length is None:
        return "unknown"
    
    index_interval = index_to_interval(index_text, variable_intervals)

    if index_interval is None:
        return "unknown"

    return classify_index_interval(index_interval, array_length)


def extract_array_access_records(
    method_name,
    body,
    array_lengths,
    variable_intervals=None,
):
    if variable_intervals is None:
        variable_intervals = {}

    variable_expressions = extract_variable_expressions(body.text)
    records = []

    for access in extract_array_accesses(body):
        index_text = access["index"]
        index_expression = variable_expressions.get(index_text, index_text)
        relationship = (
            None
            if index_expression == index_text
            else f"{index_text} = {index_expression}"
        )

        record = {
            "method": method_name,
            "array": access["array"],
            "index": index_text,
            "index_expression": index_expression,
            "relationship": relationship,
            "array_length": array_lengths.get(access["array"]),
            "classification": classify_array_access(
                access,
                array_lengths,
                variable_intervals,
            ),
            "start": access["start"],
            "end": access["end"],
        }
        records.append(record)

    return records


def out_of_bounds_result(classifications):
    if "unsafe" in classifications:
        return "out of bounds;found"
    if "maybe" in classifications or "unknown" in classifications:
        return "out of bounds;maybe"
    return "out of bounds;not-found"


def main():
    methodid = jpamb.getmethodid(
        "syntaxer",
        "1.0",
        "The Rice Theorem Cookers",
        ["syntactic", "python"],
        for_science=True,
    )

    parser = tree_sitter.Parser(JAVA_LANGUAGE)

    log = logging
    suite, _ = jpamb.setup()

    srcfile = suite.sourcefile(methodid.classname).relative_to(Path.cwd())

    with open(srcfile, "rb") as f:
        source = f.read()
        tree = parser.parse(source)

    simple_classname = str(methodid.classname.name)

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
            continue

        params = [c for c in p.children if c.type == "formal_parameter"]

        if len(params) != len(methodid.extension.params):
            continue

        for tn, t in zip(methodid.extension.params, params):
            if (tp := t.child_by_field_name("type")) is None:
                break

            if tp.text is None:
                break

        else:
            method_node = snode
            break
    else:
        log.warning(
            f"could not find a method of name {method_name} in {simple_classname}"
        )
        sys.exit(-1)

    body = method_node.child_by_field_name("body")
    assert body and body.text

    array_lengths = extract_array_lengths(body.text)
    parameter_intervals = extract_parameter_intervals(p)
    variable_intervals = extract_variable_intervals(body.text, parameter_intervals)
    access_records = extract_array_access_records(
        method_name,
        body,
        array_lengths,
        variable_intervals,
    )
    classifications = [record["classification"] for record in access_records]

    # JPAMB reads protocol results from stdout; details go to stderr.
    for access in access_records:
        print(
            f"array access: {access['array']} "
            f"[{access['index']}] "
            f"index expression: {access['index_expression']} "
            f"array length: {access['array_length']} "
            f"classification: {access['classification']} "
            f"line {access['start'].row + 1}, "
            f"column {access['start'].column + 1}",
            file=sys.stderr,
        )

    print(out_of_bounds_result(classifications))

    assert_q = tree_sitter.Query(JAVA_LANGUAGE, "(assert_statement) @assert")

    assert_found = any(
        capture_name == "assert"
        for capture_name, _ in tree_sitter.QueryCursor(assert_q).captures(body).items()
    )

    if assert_found:
        print("assertion error;found")
    else:
        print("assertion error;not-found")

    for q in jpamb.QUERIES:
        if q not in ("assertion error", "out of bounds"):
            print(f"{q};skip")

    sys.exit(0)
