import operator

import abstractions as ab
import pytest
from hypothesis import given
from hypothesis import strategies as st

import jvm
from jvm.state import StackInt


@pytest.mark.parametrize(
    "signs, bounds, expected_signs, expected_bounds",
    [
        ("-0+", (3, 7), "+", (3, 7)),
        ("+", (0, 7), "+", (1, 7)),
        ("-", (-7, 0), "-", (-7, -1)),
        ("0", (None, None), "0", (0, 0)),
        ("-+", (-2, 2), "-+", (-2, 2)),
        ("-", (2, 7), "", (1, 0)),
        ("-+", (0, 0), "", (1, 0)),
        ("-0+", (3, 2), "", (1, 0)),
    ],
)
def test_reduction_transfers_information(
    signs, bounds, expected_signs, expected_bounds
):
    value = ab.SignInterval(ab.SignSet.from_sign(signs), ab.Interval(*bounds))
    assert value.sign == ab.SignSet.from_sign(expected_signs)
    assert value.interval == ab.Interval(*expected_bounds)
    assert value.reduce() == value


@st.composite
def products(draw):
    sign = ab.SignSet(frozenset(draw(st.sets(st.integers(-1, 1)))))
    bounds = draw(
        st.one_of(
            st.just((None, None)),
            st.integers(-20, 20).map(lambda n: (None, n)),
            st.integers(-20, 20).map(lambda n: (n, None)),
            st.tuples(st.integers(-20, 20), st.integers(-20, 20)),
        )
    )
    return ab.SignInterval(sign, ab.Interval(*bounds))


@given(products(), products(), products())
def test_product_is_a_lattice(a, b, c):
    ab.is_poset(a, b, c)
    ab.is_lattice(a, b, c)
    assert a | b == b | a
    assert a & b == b & a
    assert (a | b) | c == a | (b | c)
    assert (a & b) & c == a & (b & c)
    assert a | (a & b) == a
    assert a & (a | b) == a


@given(
    st.sets(st.integers(-1, 1)),
    st.one_of(st.none(), st.integers(-20, 20)),
    st.one_of(st.none(), st.integers(-20, 20)),
)
def test_reduction_preserves_concrete_values(signs, lower, upper):
    sign = ab.SignSet(frozenset(signs))
    interval = ab.Interval(lower, upper)
    reduced = ab.SignInterval(sign, interval)
    for n in range(-22, 23):
        value = StackInt(n)
        assert (value in reduced) == (value in sign and value in interval)
    assert reduced.reduce() == reduced


def test_abstract_accepts_one_shot_iterators():
    value = ab.SignInterval.abstract(StackInt(n) for n in (-2, 3))
    assert value.sign == ab.SignSet.from_sign("-+")
    assert value.interval == ab.Interval(-2, 3)


def test_sign_component_excludes_interior_zero_from_division():
    numerator = ab.SignInterval.abstract([StackInt(8)])
    denominator = ab.SignInterval.abstract([StackInt(-2), StackInt(2)])
    assert StackInt(0) in denominator.interval
    assert StackInt(0) not in denominator
    _, errors = numerator.arithmetic(denominator, jvm.BinaryOpr.Div)
    assert errors == set()


def test_branch_reduction_is_stronger_than_either_domain():
    value = ab.SignInterval.abstract([StackInt(-1), StackInt(1)])
    zero = ab.SignInterval.abstract([StackInt(0)])
    assert value.sign.assume(zero.sign, jvm.CmpOpr.Ge) == ab.SignSet.from_sign("+")
    assert value.interval.assume(zero.interval, jvm.CmpOpr.Ge) == ab.Interval(0, 1)
    refined = value.assume(zero, jvm.CmpOpr.Ge)
    assert refined == ab.SignInterval.abstract([StackInt(1)])


def test_interval_widening_drops_growing_upper_bound():
    old = ab.Interval(0, 2)
    new = ab.Interval(0, 3)

    assert old.widen(new) == ab.Interval(0, None)


def test_interval_widening_drops_growing_lower_bound():
    old = ab.Interval(0, 2)
    new = ab.Interval(-1, 2)

    assert old.widen(new) == ab.Interval(None, 2)


def test_sign_interval_widening_preserves_sign_information():
    old = ab.SignInterval(ab.SignSet.from_sign("+"), ab.Interval(0, 2))
    new = ab.SignInterval(ab.SignSet.from_sign("+"), ab.Interval(0, 3))

    assert old.widen(new) == ab.SignInterval(
        ab.SignSet.from_sign("+"), ab.Interval(1, None)
    )


def trunc_div(x, y):
    result = abs(x) // abs(y)
    return -result if (x < 0) != (y < 0) else result


ARITHMETIC = {
    jvm.BinaryOpr.Add: operator.add,
    jvm.BinaryOpr.Sub: operator.sub,
    jvm.BinaryOpr.Mul: operator.mul,
    jvm.BinaryOpr.Div: trunc_div,
    jvm.BinaryOpr.Rem: lambda x, y: x - trunc_div(x, y) * y,
}
COMPARISONS = {
    jvm.CmpOpr.Eq: operator.eq,
    jvm.CmpOpr.Ne: operator.ne,
    jvm.CmpOpr.Lt: operator.lt,
    jvm.CmpOpr.Le: operator.le,
    jvm.CmpOpr.Gt: operator.gt,
    jvm.CmpOpr.Ge: operator.ge,
}


@given(
    st.sets(st.integers(-20, 20), max_size=8),
    st.sets(st.integers(-20, 20), max_size=8),
    st.sampled_from(list(ARITHMETIC)),
)
def test_arithmetic_contains_all_concrete_results(xs, ys, opr):
    left = ab.SignInterval.abstract(map(StackInt, xs))
    right = ab.SignInterval.abstract(map(StackInt, ys))
    result, errors = left.arithmetic(right, opr)
    expected_errors = set()
    for x in xs:
        for y in ys:
            if y == 0 and opr in (jvm.BinaryOpr.Div, jvm.BinaryOpr.Rem):
                expected_errors.add("divide by zero")
            else:
                assert StackInt(ARITHMETIC[opr](x, y)) in result
    assert errors == expected_errors


@pytest.mark.parametrize("domain", [ab.SignSet, ab.Interval, ab.SignInterval])
@given(products(), products(), st.sampled_from(list(COMPARISONS)), st.booleans())
def test_comparison_and_assumption_keep_feasible_values(
    domain, left, right, opr, truth
):
    if domain is ab.SignSet:
        left, right = left.sign, right.sign
    elif domain is ab.Interval:
        left, right = left.interval, right.interval
    outcomes = set(left.compare(right, opr))
    narrowed = left.assume(right, opr, truth)
    for x in range(-6, 7):
        if StackInt(x) not in left:
            continue
        for y in range(-6, 7):
            if StackInt(y) not in right:
                continue
            actual = COMPARISONS[opr](x, y)
            assert actual in outcomes
            if actual == truth:
                assert StackInt(x) in narrowed
