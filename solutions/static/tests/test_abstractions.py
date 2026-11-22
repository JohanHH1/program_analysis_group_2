import abstractions as ab
import pytest
from hypothesis import given
from hypothesis import strategies as st

import jvm
import jvm.state as jvms


def st_i32():
    return st.integers(min_value=-(2**31) - 1, max_value=2**31)


def st_u32():
    return st.integers(min_value=0, max_value=2**32)


def st_stack_ints():
    return st_i32().map(jvms.StackInt)


def st_stack_refs():
    return st_u32().map(jvms.StackReference)


def st_signset():
    return (
        st.sets(st.integers(min_value=-1, max_value=1)).map(frozenset).map(ab.SignSet)
    )


def test_interval_abstract():
    values = {jvms.StackInt(-2), jvms.StackInt(3), jvms.StackInt(5)}

    assert ab.Interval.abstract(values) == ab.Interval(-2, 5)


def test_interval_top_and_bottom_are_distinct():
    assert ab.Interval.top() == ab.Interval(None, None)
    assert ab.Interval.bot() != ab.Interval.top()


@pytest.mark.parametrize(
    "code, expected",
    [
        ("", ab.Interval.bot()),
        ("-", ab.Interval(None, -1)),
        ("0", ab.Interval(0, 0)),
        ("+", ab.Interval(1, None)),
        ("-0", ab.Interval(None, 0)),
        ("0+", ab.Interval(0, None)),
        ("-+", ab.Interval.top()),
        ("-0+", ab.Interval.top()),
    ],
)
def test_interval_from_sign(code, expected):
    assert ab.Interval.from_sign(code) == expected


def test_interval_join_spans_both_intervals():
    left = ab.Interval(-4, 2)
    right = ab.Interval(1, 7)

    assert left | right == ab.Interval(-4, 7)
    assert right | left == ab.Interval(-4, 7)


def test_interval_join_with_unbounded_intervals():
    interval = ab.Interval(-2, 5)

    assert ab.Interval(None, 3) | interval == ab.Interval(None, 5)
    assert ab.Interval(1, None) | interval == ab.Interval(-2, None)


def test_interval_meet_intersects_overlapping_intervals():
    left = ab.Interval(-4, 2)
    right = ab.Interval(1, 7)

    assert left & right == ab.Interval(1, 2)
    assert right & left == ab.Interval(1, 2)


def test_interval_meet_of_disjoint_intervals_is_bottom():
    assert ab.Interval(-4, -1) & ab.Interval(2, 7) == ab.Interval.bot()


def test_interval_meet_with_unbounded_intervals():
    interval = ab.Interval(-2, 5)

    assert ab.Interval(None, 3) & interval == ab.Interval(-2, 3)
    assert ab.Interval(1, None) & interval == ab.Interval(1, 5)


def test_interval_order_means_set_inclusion():
    narrow = ab.Interval(2, 4)
    wide = ab.Interval(1, 5)
    overlapping = ab.Interval(3, 6)

    assert narrow < wide
    assert wide > narrow
    assert not wide < narrow
    assert not narrow > wide
    assert not narrow < overlapping
    assert not narrow > overlapping
    assert not narrow < narrow  # noqa: PLR0124 - explicitly test irreflexivity
    assert not narrow > narrow  # noqa: PLR0124 - explicitly test irreflexivity


def test_interval_order_handles_unbounded_intervals():
    assert ab.Interval(2, 4) < ab.Interval(None, 4)
    assert ab.Interval(2, 4) < ab.Interval(2, None)
    assert ab.Interval(None, 4) > ab.Interval(2, 4)
    assert ab.Interval(2, None) > ab.Interval(2, 4)


@given(st_signset(), st_signset(), st_signset())
def test_signset_is_poset(a: ab.SignSet, b: ab.SignSet, c: ab.SignSet):
    ab.is_poset(a, b, c)


@given(st_signset(), st_signset(), st_signset())
def test_signset_is_lattice(a: ab.SignSet, b: ab.SignSet, c: ab.SignSet):
    ab.is_lattice(a, b, c)


@given(st.sets(st_stack_ints()), st_signset())
def test_signset_is_galoi(a: set[jvms.StackInt], b: ab.SignSet):
    ab.is_galoi(a, b)


def arithmetic(opr, x, y):
    match opr:
        case jvm.BinaryOpr.Add:
            return jvms.StackInt(x.value + y.value)
        case jvm.BinaryOpr.Sub:
            return jvms.StackInt(x.value - y.value)
        case jvm.BinaryOpr.Mul:
            return jvms.StackInt(x.value * y.value)
        case jvm.BinaryOpr.Div:
            return jvms.StackInt(x.value / y.value)
        case _:
            raise NotImplementedError("TODO")


@given(
    st.sampled_from([jvm.BinaryOpr.Add, jvm.BinaryOpr.Sub, jvm.BinaryOpr.Mul]),
    st.sets(st_stack_ints()),
    st.sets(
        st_stack_ints(),
    ),
)
def test_signset_arithmetic(
    opr: jvm.BinaryOpr, xs: set[jvms.StackInt], ys: set[jvms.StackInt]
):
    real = ab.SignSet.abstract(arithmetic(opr, x, y) for x in xs for y in ys)
    (abstracted, _errs) = ab.SignSet.abstract(xs).arithmetic(
        ab.SignSet.abstract(ys), opr
    )
    assert real <= abstracted


def compare(opr, x, y):
    match opr:
        case jvm.CmpOpr.Le:
            return x.value <= y.value
        case _:
            raise NotImplementedError("TODO")


@given(
    st.sampled_from([jvm.CmpOpr.Le]),
    st.sets(st_stack_ints()),
    st.sets(
        st_stack_ints(),
    ),
)
def test_signset_compare(
    opr: jvm.CmpOpr, xs: set[jvms.StackInt], ys: set[jvms.StackInt]
):
    real = {compare(opr, x, y) for x in xs for y in ys}
    abstracted = set(ab.SignSet.abstract(xs).compare(ab.SignSet.abstract(ys), opr))
    assert real <= abstracted


@st.composite
def st_interval(draw):
    kind = draw(st.integers(min_value=0, max_value=4))
    if kind == 0:
        return ab.Interval.bot()
    if kind == 1:
        return ab.Interval.top()
    if kind == 2:
        return ab.Interval(None, draw(st_i32()))
    if kind == 3:
        return ab.Interval(draw(st_i32()), None)
    lower, upper = sorted([draw(st_i32()), draw(st_i32())])
    return ab.Interval(lower, upper)


@given(st_interval(), st_interval(), st_interval())
def test_interval_is_poset(a: ab.Interval, b: ab.Interval, c: ab.Interval):
    ab.is_poset(a, b, c)


@given(st_interval(), st_interval(), st_interval())
def test_interval_is_lattice(a: ab.Interval, b: ab.Interval, c: ab.Interval):
    ab.is_lattice(a, b, c)


@given(st.sets(st_stack_ints()), st_interval())
def test_lnterval_is_galoi(a: set[jvms.StackInt], b: ab.Interval):
    ab.is_galoi(a, b)
