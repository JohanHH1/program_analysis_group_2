"""Regression checks for list lattices, references, and bytecode transfers."""

import abstractions as ab
import pytest
from hypothesis import given
from hypothesis import strategies as st
from static import State, manystep

import jvm
import sexpr
from jvm.state import PC, StackInt

D = ab.SignIntervalList
I = ab.Interval
L = ab.ListValue


def scalar(n):
    return D.abstract([StackInt(n)])


@st.composite
def lists(draw):
    lower, upper = sorted(draw(st.tuples(st.integers(-3, 3), st.integers(-3, 3))))
    length = draw(
        st.sampled_from([I.bot(), I(0, 0), I(1, 1), I(2, 2), I(0, 3), I(0, None)])
    )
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
    pc = PC(jvm.AbsMethodID.decode("jpamb.cases.Arrays.arrayInBounds:()V"), 0)
    return list(manystep({pc: op}, pc, state, D))


def test_store_visible_through_alias_and_trace():
    ref = D(ab.SignInterval.from_sign("+"), frozenset(["a"]))
    before = State(
        (ref, ref), (ref, scalar(1), scalar(7)), arrays=(("a", L(I(2, 2), I(0, 0))),)
    )
    results = transfer(jvm.ArrayStore(jvm.Int(), offset=0), before)
    assert not any(isinstance(r, str) for r in results)
    after = results[0][1]
    assert after.array_summary(ref.references).load(I(1, 1)) == I(0, 7)
    trace = sexpr.pretty(sexpr.sexpr(after))
    assert "items=[0:0, 0:7]" in trace
    assert "Interval(" not in trace
    assert after.stack == ()


def test_ambiguous_store_updates_all_aliases_and_unknown_stays_unknown():
    state = State(
        (), (), arrays=(("a", L(I(2, 2), I(0, 0))), ("b", L(I(2, 2), I(1, 1))))
    )
    after = state.write_array(frozenset(["a", "b"]), I(0, 0), I(8, 8))
    for key in ("a", "b"):
        assert StackInt(8) in after.array_summary(frozenset([key])).load(I(0, 0))
    assert state.array_summary(None) == L.top()
    assert state | after == after | state


@pytest.mark.parametrize(
    "index, errors, continues",
    [
        (-1, {"out of bounds"}, False),
        (0, set(), True),
        (1, set(), True),
        (2, {"out of bounds"}, False),
    ],
)
def test_bounds(index, errors, continues):
    ref = D(ab.SignInterval.from_sign("+"), frozenset(["a"]))
    state = State((), (ref, scalar(index)), arrays=(("a", L(I(2, 2), I(0, 0))),))
    results = transfer(jvm.ArrayLoad(jvm.Int(), offset=0), state)
    assert {r for r in results if isinstance(r, str)} == errors
    assert any(not isinstance(r, str) for r in results) == continues


def test_mixed_negative_index_reports_error_and_keeps_valid_path():
    ref = D(ab.SignInterval.from_sign("+"), frozenset(["a"]))
    index = D(ab.SignInterval(ab.SignSet.top(), I(-1, 0)))
    state = State((), (ref, index, scalar(3)), arrays=(("a", L(I(2, 2), I(0, 0))),))
    results = transfer(jvm.ArrayStore(jvm.Int(), offset=0), state)
    assert "out of bounds" in results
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


def test_list_only_scalar_widening_uses_constant_join():
    one = ab.Constant.abstract([StackInt(1)])
    two = ab.Constant.abstract([StackInt(2)])
    assert one.widen(one) == one
    assert one.widen(two) == ab.Constant.top()


def test_state_widening_retains_and_widens_list_heap():
    before = State((scalar(0),), (), arrays=(("array", L(I(1, 1), I(0, 0))),))
    after = State((scalar(1),), (), arrays=(("array", L(I(1, 1), I(0, 2))),))
    widened = before.widen(before | after)
    assert widened.arrays[0][1].element == I(0, None)
    assert widened.locals[0].interval == I(0, None)


def test_allocating_again_preserves_existing_objects_at_site():
    pc = PC(jvm.AbsMethodID.decode("jpamb.cases.Arrays.arrayInBounds:()V"), 0)
    old = L(I(2, 2), I(9, 9))
    state = State((), (scalar(2),), arrays=((pc, old),))
    results = list(manystep({pc: jvm.NewArray(jvm.Int(), 1, offset=0)}, pc, state, D))
    heap = results[0][1].array_summary(frozenset([pc]))
    assert old <= heap
    assert StackInt(0) in heap.load(I(0, 0))


def test_unknown_reference_store_invalidates_known_contents():
    state = State((), (), arrays=(("a", L(I(1, 1), I(0, 0))),))
    after = state.write_array(None, I(0, 0), I(99, 99))
    assert StackInt(99) in after.array_summary(frozenset(["a"])).load(I(0, 0))


def test_heap_join_is_commutative_for_different_allocation_sites():
    a = State((), (), arrays=(("a", L(I(1, 1), I(0, 0))),))
    b = State((), (), arrays=(("b", L(I(2, 2), I(1, 1))),))
    assert a | b == b | a
    assert dict((a | b).arrays) == dict(a.arrays + b.arrays)


@given(
    st.lists(st.integers(-10, 10), min_size=1),
    st.lists(st.integers(-10, 10), min_size=1),
    st.sampled_from(
        [
            jvm.BinaryOpr.Add,
            jvm.BinaryOpr.Sub,
            jvm.BinaryOpr.Mul,
            jvm.BinaryOpr.Div,
            jvm.BinaryOpr.Rem,
        ]
    ),
)
def test_wrapped_arithmetic_matches_combined(xs, ys, op):
    left = ab.SignInterval.abstract(map(StackInt, xs))
    right = ab.SignInterval.abstract(map(StackInt, ys))
    expected, expected_errors = left.arithmetic(right, op)
    actual, errors = D(left).arithmetic(D(right), op)
    assert actual.scalar == expected
    assert errors == expected_errors


def test_char_store_narrows_to_java_char_range():
    ref = D(ab.SignInterval.from_sign("+"), frozenset(["a"]))
    state = State(
        (), (ref, scalar(0), scalar(-1)), arrays=(("a", L(I(1, 1), I(0, 0))),)
    )
    [(_, after)] = transfer(jvm.ArrayStore(jvm.Char(), offset=0), state)
    value = after.array_summary(ref.references).load(I(0, 0))
    assert StackInt(65535) in value
    assert StackInt(-1) not in value


@pytest.mark.parametrize(
    "domain, expected",
    [
        (ab.ListOnly, ab.Constant.top()),
        (ab.SignList, ab.SignSet.from_sign("-+")),
        (ab.IntervalList, I(-2, 2)),
        (D, ab.SignInterval(ab.SignSet.from_sign("-+"), I(-2, 2))),
    ],
)
def test_scalar_precision_with_shared_array_heap(domain, expected):
    left, right = (domain.abstract([StackInt(n)]) for n in (-2, 2))
    joined = left | right
    assert joined.scalar == expected
    assert joined == domain.abstract([StackInt(-2), StackInt(2)])
    assert domain.from_interval(I(7, 7)) == domain.abstract([StackInt(7)])
    _, errors = right.arithmetic(joined, jvm.BinaryOpr.Div)
    assert errors == (
        {"divide by zero"} if domain in (ab.ListOnly, ab.IntervalList) else set()
    )


@pytest.mark.parametrize("domain", [ab.ListOnly, ab.SignList, ab.IntervalList, D])
def test_list_modes_use_heap_bounds_before_converting_length(domain):
    # Even sign-only indices known to be positive cannot fit into a length of at most one.
    ref = domain.reference("a")
    state = State((), (ref,), arrays=(("a", L(I(0, 1), I(7, 7))),))
    index = domain.abstract([StackInt(2)])
    zero = domain.abstract([StackInt(0)])
    assert state.check_bounds(-1, index, zero) == (True, False)


def test_list_only_keeps_reference_nullness_separate_from_integer_constants():
    ref = jvm.state.StackReference(5)
    non_null = ab.Constant.abstract([ref])
    assert ref in non_null
    assert StackInt(5) in ab.Constant.from_sign("+")
    assert StackInt(5) not in non_null
    assert ab.Constant.abstract([StackInt(3), StackInt(5)]) == ab.Constant.top()
    assert ab.Constant.abstract([jvm.state.StackReference(0)]) == ab.Constant(0)


def test_list_only_constant_remainder_uses_jvm_sign():
    assert ab.Constant(-7).arithmetic(ab.Constant(3), jvm.BinaryOpr.Rem) == (
        ab.Constant(-1),
        set(),
    )
    assert ab.Constant(7).arithmetic(ab.Constant(0), jvm.BinaryOpr.Rem) == (
        ab.Constant.bot(),
        {"divide by zero"},
    )


@pytest.mark.parametrize(
    "domain, expected",
    [
        (ab.ListOnly, ab.Constant.top()),
        (ab.SignList, ab.SignSet.from_sign("+")),
        (ab.IntervalList, I(2, 5)),
        (D, ab.SignInterval(ab.SignSet.from_sign("+"), I(2, 5))),
    ],
)
def test_array_load_projects_element_into_selected_scalar(domain, expected):
    ref = domain.reference("a")
    index = domain.abstract([StackInt(0)])
    state = State((), (ref, index), arrays=(("a", L(I(1, 1), I(2, 5))),))
    pc = PC(jvm.AbsMethodID.decode("jpamb.cases.Arrays.arrayInBounds:()V"), 0)
    [(_, after)] = manystep({pc: jvm.ArrayLoad(jvm.Int(), offset=0)}, pc, state, domain)
    assert after.stack[-1].scalar == expected


@pytest.mark.parametrize("store", [False, True])
def test_successful_array_access_refines_index_but_keeps_error_path(store):
    domain = D
    ref = domain.reference("a")
    index = domain.from_interval(I(-1, 5))
    value = domain.abstract([StackInt(7)])
    stack = (ref, index, value) if store else (ref, index)
    origins = (None, 0, None) if store else (None, 0)
    state = State((index,), stack, origins, arrays=(("a", L(I(3, 3), I(0, 0))),))
    pc = PC(jvm.AbsMethodID.decode("jpamb.cases.Arrays.arrayInBounds:()V"), 0)
    instruction = jvm.ArrayStore(jvm.Int(), offset=0) if store else jvm.ArrayLoad(jvm.Int(), offset=0)
    outcomes = list(manystep({pc: instruction}, pc, state, domain))
    assert "out of bounds" in outcomes
    [(next_pc, after)] = [outcome for outcome in outcomes if isinstance(outcome, tuple)]
    assert next_pc == pc + 1
    assert after.locals[0].interval == I(0, 2)


def test_successful_access_helps_prove_a_later_access_safe():
    domain = D
    ref = domain.reference("a")
    index = domain.from_interval(I(-1, 5))
    state = State((index,), (ref, index), (None, 0), arrays=(("a", L(I(3, 3), I(0, 0))),))
    pc = PC(jvm.AbsMethodID.decode("jpamb.cases.Arrays.arrayInBounds:()V"), 0)
    load = jvm.ArrayLoad(jvm.Int(), offset=0)
    first = list(manystep({pc: load}, pc, state, domain))
    assert "out of bounds" in first
    [(_, after)] = [outcome for outcome in first if isinstance(outcome, tuple)]
    _, after = after.pop()  # Discard the first loaded value.
    after = after.push(ref).push(after.locals[0], origin=0)
    second = list(manystep({pc: load}, pc, after, domain))
    assert "out of bounds" not in second
    assert len(second) == 1
