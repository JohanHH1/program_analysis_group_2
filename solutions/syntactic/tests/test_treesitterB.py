import tree_sitter
import tree_sitter_java

from syntactic_treesitterB import (
    extract_array_accesses,
    extract_array_lengths,
    allowed_index_range,
    classify_array_access,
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
    #reads array lengths
    array_lengths = extract_array_lengths(source)
    #looks for array accesses {"array": "values", "index": "0"}, osv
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
