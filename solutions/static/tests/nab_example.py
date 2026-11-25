"""Small abstract-branch example used by the static-analysis tests."""

import abstractions as ab

import jvm
from jvm.state import StackInt


def run_example(domain):
    """Run an equality branch through the requested abstract domain.

    The value is known to be positive and to lie in ``[0, 1]``.  The
    standalone sign and interval domains cannot combine those facts, while
    the reduced product narrows the value to exactly ``1``.
    """
    if domain is ab.SignInterval:
        value = domain(ab.SignSet.from_sign("+"), ab.Interval(0, 1))
    elif domain is ab.SignIntervalList:
        value = domain(ab.SignInterval(ab.SignSet.from_sign("+"), ab.Interval(0, 1)))
    elif domain is ab.SignSet:
        value = domain.from_sign("+")
    elif domain is ab.Interval:
        value = domain(0, 1)
    else:
        raise TypeError(f"Unsupported domain {domain!r}")

    one = domain.abstract([StackInt(1)])
    true_branch = value.assume(one, jvm.CmpOpr.Eq, True)
    false_branch = value.assume(one, jvm.CmpOpr.Eq, False)

    outcomes = set()
    if not true_branch.is_bottom():
        outcomes.add("ok")
    if not false_branch.is_bottom():
        outcomes.add("assertion error")

    return outcomes, value
