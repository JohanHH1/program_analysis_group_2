"""Regression checks for list lattices, references, and bytecode transfers."""
import abstractions as ab
import jvm
import pytest
import sexpr
from hypothesis import given, strategies as st
from jvm.state import PC, StackInt
from static import State, manystep

D = ab.SignIntervalList
I = ab.Interval
L = ab.ListValue


def scalar(n):
    return D.abstract([StackInt(n)])


@st.composite
def lists(draw):
    lower, upper = sorted(draw(st.tuples(st.integers(-3, 3), st.integers(-3, 3))))
    length = draw(st.sampled_from([I.bot(), I(0, 0), I(1, 1), I(2, 2), I(0, 3), I(0, None)]))
    if length == I(2, 2) and draw(st.booleans()):
        return L.abstract([[StackInt(lower), StackInt(upper)]])
    return L(length, I(lower, upper))


@given(lists(), lists(), lists())
def test_list_lattice(a, b, c):
    ab.is_poset(a, b, c)
    ab.is_lattice(a, b, c)
    assert a | b == b | a
    assert a & b == b & a
    assert (a | b) | c == a | (b | c)
    assert (a & b) & c == a & (b & c)
    assert a | (a & b) == a
    assert a & (a | b) == a


@given(st.lists(st.lists(st.integers(-5, 5), max_size=5), max_size=5))
def test_list_abstraction_contains_all_inputs(values):
    concrete = [[StackInt(n) for n in row] for row in values]
    abstract = L.abstract(iter(concrete))
    assert all(row in abstract for row in concrete)


@given(st.integers(-5, 5), st.sets(st.integers(0, 3)), st.sets(st.integers(0, 3)))
def test_reference_lattice(n, left, right):
    a = D(scalar(n).scalar, frozenset(left))
    b = D(scalar(n).scalar, frozenset(right))
    ab.is_lattice(a, b, D.top())
    ab.is_poset(a, b, D.top())
    assert a | D.bot() == a
    assert a & D.top() == a
    assert a | (a & b) == a
    assert a & (a | b) == a


def transfer(op, state):
    pc = PC(jvm.AbsMethodID.decode('jpamb.cases.Arrays.arrayInBounds:()V'), 0)
    return list(manystep({pc: op}, pc, state, D))


def test_store_visible_through_alias_and_trace():
    ref = D(ab.SignInterval.from_sign('+'), frozenset(['a']))
    before = State((ref, ref), (ref, scalar(1), scalar(7)), arrays=(('a', L(I(2, 2), I(0, 0))),))
    results = transfer(jvm.ArrayStore(jvm.Int(), offset=0), before)
    assert not any(isinstance(r, str) for r in results)
    after = results[0][1]
    assert after.array_summary(ref.references).load(I(1, 1)) == I(0, 7)
    trace = sexpr.pretty(sexpr.sexpr(after))
    assert 'items=[0:0, 0:7]' in trace
    assert 'Interval(' not in trace
    assert after.stack == ()


def test_ambiguous_store_updates_all_aliases_and_unknown_stays_unknown():
    state = State((), (), arrays=(('a', L(I(2, 2), I(0, 0))), ('b', L(I(2, 2), I(1, 1)))))
    after = state.write_array(frozenset(['a', 'b']), I(0, 0), I(8, 8))
    for key in ('a', 'b'):
        assert StackInt(8) in after.array_summary(frozenset([key])).load(I(0, 0))
    assert state.array_summary(None) == L.top()
    assert state | after == after | state


@pytest.mark.parametrize('index, errors, continues', [(-1, {'out of bounds'}, False), (0, set(), True), (1, set(), True), (2, {'out of bounds'}, False)])
def test_bounds(index, errors, continues):
    ref = D(ab.SignInterval.from_sign('+'), frozenset(['a']))
    state = State((), (ref, scalar(index)), arrays=(('a', L(I(2, 2), I(0, 0))),))
    results = transfer(jvm.ArrayLoad(jvm.Int(), offset=0), state)
    assert {r for r in results if isinstance(r, str)} == errors
    assert any(not isinstance(r, str) for r in results) == continues


def test_mixed_negative_index_reports_error_and_keeps_valid_path():
    ref = D(ab.SignInterval.from_sign('+'), frozenset(['a']))
    index = D(ab.SignInterval(ab.SignSet.top(), I(-1, 0)))
    state = State((), (ref, index, scalar(3)), arrays=(('a', L(I(2, 2), I(0, 0))),))
    results = transfer(jvm.ArrayStore(jvm.Int(), offset=0), state)
    assert 'out of bounds' in results
    assert any(not isinstance(r, str) for r in results)


def test_empty_array_has_no_valid_access():
    empty = L(I(0, 0), I.top())
    assert empty.valid_indices(I.top()).is_bottom()
    assert empty.load(I(0, 0)).is_bottom()
    assert [] in empty
    assert empty != L.bot()


def test_widening_is_an_upper_bound_and_stabilizes():
    before = D(ab.SignInterval(ab.SignSet.top(), I(0, 1)))
    after = D(ab.SignInterval(ab.SignSet.top(), I(0, 2)))
    widened = before.widen(after)
    assert before <= widened and after <= widened
    assert widened.interval == I(0, None)
    assert widened.widen(after) == widened


def test_allocating_again_preserves_existing_objects_at_site():
    pc = PC(jvm.AbsMethodID.decode('jpamb.cases.Arrays.arrayInBounds:()V'), 0)
    old = L(I(2, 2), I(9, 9))
    state = State((), (scalar(2),), arrays=((pc, old),))
    results = list(manystep({pc: jvm.NewArray(jvm.Int(), 1, offset=0)}, pc, state, D))
    heap = results[0][1].array_summary(frozenset([pc]))
    assert old <= heap
    assert StackInt(0) in heap.load(I(0, 0))


def test_unknown_reference_store_invalidates_known_contents():
    state = State((), (), arrays=(('a', L(I(1, 1), I(0, 0))),))
    after = state.write_array(None, I(0, 0), I(99, 99))
    assert StackInt(99) in after.array_summary(frozenset(['a'])).load(I(0, 0))


def test_heap_join_is_commutative_for_different_allocation_sites():
    a = State((), (), arrays=(('a', L(I(1, 1), I(0, 0))),))
    b = State((), (), arrays=(('b', L(I(2, 2), I(1, 1))),))
    assert a | b == b | a
    assert dict((a | b).arrays) == dict(a.arrays + b.arrays)


@given(st.lists(st.integers(-10, 10), min_size=1),
       st.lists(st.integers(-10, 10), min_size=1),
       st.sampled_from([jvm.BinaryOpr.Add, jvm.BinaryOpr.Sub, jvm.BinaryOpr.Mul, jvm.BinaryOpr.Div, jvm.BinaryOpr.Rem]))
def test_wrapped_arithmetic_matches_combined(xs, ys, op):
    left = ab.SignInterval.abstract(map(StackInt, xs))
    right = ab.SignInterval.abstract(map(StackInt, ys))
    expected, expected_errors = left.arithmetic(right, op)
    actual, errors = D(left).arithmetic(D(right), op)
    assert actual.scalar == expected
    assert errors == expected_errors


def test_char_store_narrows_to_java_char_range():
    ref = D(ab.SignInterval.from_sign('+'), frozenset(['a']))
    state = State((), (ref, scalar(0), scalar(-1)), arrays=(('a', L(I(1, 1), I(0, 0))),))
    [(_, after)] = transfer(jvm.ArrayStore(jvm.Char(), offset=0), state)
    value = after.array_summary(ref.references).load(I(0, 0))
    assert StackInt(65535) in value
    assert StackInt(-1) not in value
