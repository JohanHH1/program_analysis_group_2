import sys

import abstractions as ab
import pytest
from nab_example import run_example
from static import State, interpret, selected_domain

import jvm
import sexpr
from jpamb.interpret import Response
from jvm.state import StackInt

DOMAINS = [ab.SignSet, ab.Interval, ab.SignInterval, ab.SignIntervalList]


@pytest.mark.parametrize("domain", DOMAINS)
def test_nab_example_uses_equal_branch_refinement_for_all_domains(domain):
    outcomes, value = run_example(domain)
    if domain in (ab.SignInterval, ab.SignIntervalList):
        assert outcomes == {"ok"}
        assert value == domain.abstract([StackInt(1)])
    else:
        assert outcomes == {"assertion error", "ok"}
        assert value.compare(domain.abstract([StackInt(1)]), jvm.CmpOpr.Eq) == {
            True,
            False,
        }


@pytest.mark.parametrize("domain", DOMAINS)
def test_zero_branch_refines_loaded_local_and_its_stack_alias(domain):
    value = domain.abstract([StackInt(-1), StackInt(0), StackInt(1)])
    zero = domain.abstract([StackInt(0)])
    before = State((value,), ()).push(value, 0).push(value, 0)
    [tested], after = before.pop()
    refined = after.assume(tested, zero, jvm.CmpOpr.Eq, True, 0)
    assert refined.locals == (zero,)
    assert refined.stack == (zero,)
    assert refined.origins == (0,)


@pytest.mark.parametrize("domain", DOMAINS)
def test_store_invalidates_old_stack_provenance(domain):
    old = domain.abstract([StackInt(-1)])
    new = domain.abstract([StackInt(1)])
    zero = domain.abstract([StackInt(0)])
    loaded = State((old,), ()).push(old, 0)
    stored = loaded.store(0, new)
    assert stored.origins == (None,)
    [tested], after = stored.pop()
    refined = after.assume(tested, zero, jvm.CmpOpr.Lt, True, stored.origins[-1])
    assert refined.locals == (new,)


def test_join_discards_disagreeing_origins():
    value = ab.SignInterval.top()
    left = State((value, value), ()).push(value, 0)
    right = State((value, value), ()).push(value, 1)
    assert (left | right).origins == (None,)


def test_state_widening_applies_to_locals_and_stack():
    old_value = ab.SignInterval(ab.SignSet.from_sign("+"), ab.Interval(0, 2))
    new_value = ab.SignInterval(ab.SignSet.from_sign("+"), ab.Interval(0, 3))
    old = State((old_value,), ()).push(old_value)
    new = State((new_value,), ()).push(new_value)

    widened = old.widen(new)

    expected = ab.SignInterval(ab.SignSet.from_sign("+"), ab.Interval(1, None))
    assert widened.locals == (expected,)
    assert widened.stack == (expected,)


def test_state_widening_applies_to_array_lengths():
    value = ab.Interval.from_sign("+")
    old = State(
        (value,),
        (value,),
        local_lengths=(ab.Interval(1, 1),),
        stack_lengths=(ab.Interval(1, 1),),
    )
    new = State(
        (value,),
        (value,),
        local_lengths=(ab.Interval(1, 2),),
        stack_lengths=(ab.Interval(1, 2),),
    )

    widened = old.widen(old | new)

    assert widened.local_lengths == (ab.Interval(1, None),)
    assert widened.stack_lengths == (ab.Interval(1, None),)


def test_state_widening_keeps_unknown_array_length_unknown():
    value = ab.Interval.from_sign("+")
    old = State((value,), (value,))
    new = State(
        (value,),
        (value,),
        local_lengths=(ab.Interval(1, 1),),
        stack_lengths=(ab.Interval(1, 1),),
    )

    widened = old.widen(old | new)

    assert widened.local_lengths == (None,)
    assert widened.stack_lengths == (None,)


def test_unrelated_equal_locals_are_not_refined():
    value = ab.SignInterval.top()
    zero = ab.SignInterval.abstract([StackInt(0)])
    after = State((value, value), ())
    narrowed = after.assume(value, zero, jvm.CmpOpr.Eq, True, 0)
    assert narrowed.locals == (zero, value)


def test_comparing_two_loads_of_the_same_local_is_reflexive():
    value = ab.SignInterval.top()
    state = State((value,), ())
    assert state.assume(value, value, jvm.CmpOpr.Lt, True, 0, 0) is None
    assert state.assume(value, value, jvm.CmpOpr.Eq, False, 0, 0) is None
    assert state.assume(value, value, jvm.CmpOpr.Eq, True, 0, 0) == state


def test_trace_hides_provenance_metadata():
    value = ab.SignInterval.abstract([StackInt(3)])
    state = State((value,), ()).push(value, 0)
    trace = sexpr.pretty(sexpr.sexpr(state))
    assert "locals" in trace and "stack" in trace
    assert "origins" not in trace
    assert "{+}@3:3" in trace


@pytest.mark.parametrize(
    "name, domain",
    [
        ("sign", ab.SignSet),
        ("interval", ab.Interval),
        ("combined", ab.SignInterval),
        ("list", ab.ListOnly),
        ("sign+interval+list", ab.SignIntervalList),
        ("list-only", ab.ListOnly),
        ("sign+list", ab.SignList),
        ("interval+list", ab.IntervalList),
        ("sign+interval", ab.SignInterval),
    ],
)
def test_domain_selection(monkeypatch, name, domain):
    monkeypatch.setenv("JPAMB_DOMAIN", name)
    assert selected_domain() is domain


def test_default_domain_is_sign_interval_list(monkeypatch):
    monkeypatch.delenv("JPAMB_DOMAIN", raising=False)
    assert selected_domain() is ab.SignIntervalList


def test_invalid_domain_has_a_clear_error(monkeypatch):
    monkeypatch.setenv("JPAMB_DOMAIN", "unknown")
    with pytest.raises(
        ValueError, match=r"Unknown JPAMB_DOMAIN .*list-only.*sign\+list"
    ):
        selected_domain()


@pytest.mark.parametrize(
    "method, inputs, limit",
    [
        ("jpamb.cases.Calls.allPrimesArePositive:(I)V", "(100)", 100),
        ("jpamb.cases.Simple.justReturnNothing:()V", "()", 1),
    ],
)
def test_interpreter_respects_trace_limit(monkeypatch, capsys, method, inputs, limit):
    monkeypatch.setenv("JPAMB_DOMAIN", "list")
    monkeypatch.setattr(sys, "argv", ["static-interpreter", method, inputs, str(limit)])
    interpret()
    response, warnings = Response.parse(capsys.readouterr().out)
    assert not warnings
    assert len(response.steps) == limit
