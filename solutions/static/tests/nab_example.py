"""Small example showing reduction across a branch in each scalar domain."""
import jvm
from jvm.state import StackInt


def run_example(domain):
    # The concrete alternatives are -1 and 1; intervals introduce zero, while
    # signs forget the positive magnitude. Combining them retains exactly 1.
    value = domain.abstract(map(StackInt, (-1, 1)))
    zero = domain.abstract([StackInt(0)])
    one = domain.abstract([StackInt(1)])
    refined = value.assume(zero, jvm.CmpOpr.Ge)
    outcomes = {"ok" if outcome else "assertion error"
                for outcome in refined.compare(one, jvm.CmpOpr.Eq)}
    return outcomes, refined
