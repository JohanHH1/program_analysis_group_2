import os
import subprocess
import sys
from pathlib import Path

import pytest
import tree_sitter
import tree_sitter_java
from abstractions import Interval
from syntactic_treesitterB import (
    allowed_index_range,
    classify_array_access,
    classify_index_interval,
    extract_array_accesses,
    extract_array_lengths,
    extract_parameter_intervals,
    extract_variable_intervals,
    index_to_interval,
)

JAVA_LANGUAGE = tree_sitter.Language(tree_sitter_java.language())


def method_body(source):
    parser = tree_sitter.Parser(JAVA_LANGUAGE)
    tree = parser.parse(source.encode())
    query = tree_sitter.Query(
        JAVA_LANGUAGE,
        "(method_declaration body: (block) @body)",
    )
    return tree_sitter.QueryCursor(query).captures(tree.root_node)["body"][0]


def test_extract_array_lengths():
    source = """
    class Example {
        void method() {
            int[] values = {10, 20, 30};
        }
    }
    """

    assert extract_array_lengths(source) == {"values": 3}


def test_empty_array_no_allowed_indexes():
    source = """
    class Example {
        void method() {
            int[] values = {};
        }
    }
    """
    assert extract_array_lengths(source) == {"values": 0}
    assert list(allowed_index_range(0)) == []


def test_length_three_allows_indexes_zero_to_two():
    assert list(allowed_index_range(3)) == [0, 1, 2]


def test_source_without_array_has_no_lengths():
    source = """
    class Example {
        void method() {
            int values = 42;
        }
    }
    """
    assert extract_array_lengths(source) == {}


def test_extracts_direct_array_access():
    body = method_body("""
    class Example {
        void method() {
            int[] values = {10, 20, 30};
            values[input];
        }
    }
    """)

    accesses = extract_array_accesses(body)

    assert len(accesses) == 1
    assert accesses[0]["array"] == "values"
    assert accesses[0]["index"] == "input"


def test_extracts_index_expression():
    body = method_body("""
    class Example {
        void method() {
            int[] values = {10, 20, 30};
            values[input + 1];
        }
    }
    """)

    assert extract_array_accesses(body)[0]["index"] == "input + 1"


def test_extracts_multiple_array_accesses():
    body = method_body("""
    class Example {
        void method() {
            int[] values = {10, 20, 30};
            values[0];
            values[input + 1];
        }
    }
    """)

    assert len(extract_array_accesses(body)) == 2


def test_extracts_no_array_accesses():
    body = method_body("""
    class Example {
        void method() {
            int value = 42;
        }
    }
    """)

    assert extract_array_accesses(body) == []


def test_records_array_access_location():
    body = method_body("""
    class Example {
        void method() {
            int[] values = {10, 20, 30};
            values[input];
        }
    }
    """)

    access = extract_array_accesses(body)[0]

    assert access["start"].row == 4
    assert access["end"].row == 4


def test_classifies_known_safe_index():
    access = {"array": "values", "index": "1"}

    assert classify_array_access(access, {"values": 3}) == "safe"


def test_classifies_known_unsafe_index():
    access = {"array": "values", "index": "3"}

    assert classify_array_access(access, {"values": 3}) == "unsafe"


def test_classifies_unknown_index():
    access = {"array": "values", "index": "input"}

    assert classify_array_access(access, {"values": 3}) == "unknown"


def test_integration_extracts_and_classifies():
    source = """
    class Example {
        void method() {
            int[] values = {10, 20, 30};
            values[0];
            values[3];
            values[input];
        }
    }
    """
    body = method_body(source)
    # reads array lengths
    array_lengths = extract_array_lengths(source)
    # looks for array accesses {"array": "values", "index": "0"}, osv
    accesses = extract_array_accesses(body)
    classifications = {
        access["index"]: classify_array_access(access, array_lengths)
        for access in accesses
    }

    assert classifications == {
        "0": "safe",
        "3": "unsafe",
        "input": "unknown",
    }


def test_expression_index_is_unknown():
    source = """
    class Example {
        int test(int input) {
            int[] values = {10, 20, 30};
            return values[input + 1];
        }
    }
    """

    body = method_body(source)
    array_lengths = extract_array_lengths(source)
    accesses = extract_array_accesses(body)

    result = classify_array_access(accesses[0], array_lengths)

    assert result == "unknown"


def test_index_interval_inside_array_bounds_is_safe():
    assert classify_index_interval(Interval(1, 2), 3) == "safe"


def test_index_interval_outside_array_bounds_is_unsafe():
    assert classify_index_interval(Interval(3, 4), 3) == "unsafe"


def test_index_interval_partly_inside_array_bounds_is_maybe():
    assert classify_index_interval(Interval(2, 3), 3) == "maybe"


def test_constant_index_becomes_single_value_interval():
    assert index_to_interval("1", {}) == Interval(1, 1)


def test_variable_index_uses_variable_interval():
    input_interval = Interval(0, 1)

    assert index_to_interval("input", {"input": input_interval}) == input_interval


def test_addition_uses_johans_interval_arithmetic():
    input_interval = Interval(0, 1)

    result = index_to_interval("input + 1", {"input": input_interval})

    assert result == Interval(1, 2)


def test_expression_with_known_input_interval_is_classified():
    access = {"array": "values", "index": "input + 1"}

    result = classify_array_access(
        access,
        {"values": 3},
        {"input": Interval(0, 1)},
    )

    assert result == "safe"


def test_extracts_interval_from_constant_integer_declaration():
    source = """
    class Example {
        void method() {
            int input = 0;
        }
    }
    """

    assert extract_variable_intervals(source) == {"input": Interval(0, 0)}


def test_constant_declaration_can_classify_index_expression():
    source = """
    class Example {
        int test() {
            int[] values = {10, 20, 30};
            int input = 0;
            return values[input + 1];
        }
    }
    """

    body = method_body(source)
    array_lengths = extract_array_lengths(source)
    variable_intervals = extract_variable_intervals(source)
    access = extract_array_accesses(body)[0]

    result = classify_array_access(
        access,
        array_lengths,
        variable_intervals,
    )

    assert result == "safe"


def test_does_not_treat_loop_counter_as_constant():
    source = """
    class Example {
        void method() {
            int[] values = {10, 20, 30};
            for (int input = 0; input < values.length; input++) {
                values[input];
            }
        }
    }
    """

    assert extract_variable_intervals(source) == {}


def test_integer_parameter_starts_as_top_interval():
    source = """
    class Example {
        int method(int input, int[] values) {
            return values[input];
        }
    }
    """

    parser = tree_sitter.Parser(JAVA_LANGUAGE)
    tree = parser.parse(source.encode())
    query = tree_sitter.Query(
        JAVA_LANGUAGE,
        "(method_declaration parameters: (formal_parameters) @parameters)",
    )
    parameters = tree_sitter.QueryCursor(query).captures(tree.root_node)["parameters"][
        0
    ]

    assert extract_parameter_intervals(parameters) == {"input": Interval.top()}


def test_unknown_parameter_can_still_be_analyzed_as_maybe():
    access = {"array": "values", "index": "input + 1"}

    result = classify_array_access(
        access,
        {"values": 3},
        {"input": Interval.top()},
    )

    assert result == "maybe"


def test_array_length_from_new_array():
    assert extract_array_lengths(
        "class Example { void f() { int[] a = new int[5]; } }"
    ) == {"a": 5}


def test_reassigned_variables_and_arrays_are_not_treated_as_constants():
    source = """class Example { void f() {
        int i = 0; int[] a = {1, 2, 3}; i++; a = new int[1];
    } }"""
    assert extract_variable_intervals(source) == {}
    assert extract_array_lengths(source) == {}


def test_shadowed_names_are_not_treated_as_unique_constants():
    source = """class Example { void f() {
        { int i = 0; int[] a = {1}; }
        { int i = 1; int[] a = {1, 2}; }
    } }"""
    assert extract_variable_intervals(source) == {}
    assert extract_array_lengths(source) == {}


def test_unsupported_index_expression_is_unknown():
    access = {"array": "values", "index": "input * 2"}
    assert (
        classify_array_access(access, {"values": 3}, {"input": Interval.top()})
        == "unknown"
    )


@pytest.mark.parametrize(
    "method",
    [
        "varOutOfBounds:(I)I",
        "getElement:([II)I",
        "getElementAtInputIndex:(I)I",
        "getElementAtDoubledIndex:(I)I",
        "safeExample:(I)I",
    ],
)
def test_entry_point_reports_uncertain_array_accesses(method):
    root = Path(__file__).resolve().parents[3]
    result = subprocess.run(
        [
            sys.executable,
            "-c",
            "from syntactic_treesitterB import main; main()",
            "jpamb.cases.Arrays." + method,
        ],
        cwd=root,
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
        capture_output=True,
        text=True,
        check=True,
    )
    assert "out of bounds;maybe" in result.stdout
    assert "array access:" in result.stderr


def test_entry_point_does_not_use_array_length_from_another_method(tmp_path):
    package = tmp_path / "cases" / "example"
    package.mkdir(parents=True)
    (package / "Example.java").write_text("""
        package example;
        class Example {
          static int first(int[] values) { return values[0]; }
          static int second() { int[] values = {1, 2, 3}; return values[0]; }
        }
    """)
    result = subprocess.run(
        [
            sys.executable,
            "-c",
            "from syntactic_treesitterB import main; main()",
            "example.Example.first:([I)I",
        ],
        cwd=tmp_path,
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
        capture_output=True,
        text=True,
        check=True,
    )
    assert "out of bounds;maybe" in result.stdout
