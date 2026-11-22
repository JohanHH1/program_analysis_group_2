from abc import ABC, abstractmethod
from collections.abc import Iterable
from dataclasses import dataclass
from typing import Literal, Self

import jvm
import jvm.state as jvms


def negate_comparison(opr: jvm.CmpOpr) -> jvm.CmpOpr:
    return {
        jvm.CmpOpr.Eq: jvm.CmpOpr.Ne,
        jvm.CmpOpr.Ne: jvm.CmpOpr.Eq,
        jvm.CmpOpr.Lt: jvm.CmpOpr.Ge,
        jvm.CmpOpr.Le: jvm.CmpOpr.Gt,
        jvm.CmpOpr.Gt: jvm.CmpOpr.Le,
        jvm.CmpOpr.Ge: jvm.CmpOpr.Lt,
    }[opr]


def reverse_comparison(opr: jvm.CmpOpr) -> jvm.CmpOpr:
    """Swap comparison operands: x < y becomes y > x."""
    return {
        jvm.CmpOpr.Eq: jvm.CmpOpr.Eq,
        jvm.CmpOpr.Ne: jvm.CmpOpr.Ne,
        jvm.CmpOpr.Lt: jvm.CmpOpr.Gt,
        jvm.CmpOpr.Le: jvm.CmpOpr.Ge,
        jvm.CmpOpr.Gt: jvm.CmpOpr.Lt,
        jvm.CmpOpr.Ge: jvm.CmpOpr.Le,
    }[opr]


class Poset(ABC):
    @abstractmethod
    def __eq__(self, other: Self) -> bool: ...

    @abstractmethod
    def __lt__(self, other: Self) -> bool: ...

    def __le__(self, other: Self) -> bool:
        return self == other or self < other

    @abstractmethod
    def __gt__(self, other: Self) -> bool: ...

    def __ge__(self, other: Self) -> bool:
        return self == other or self > other


def is_reflexive(a: Poset):
    # Checking if the relation is reflexive (a == a)
    assert a == a, f"Reflexivity check failed: Element {a} is not related to itself."  # noqa: PLR0124


def is_antisymmetric(a: Poset, b: Poset):
    if a != b:
        # Checking that if a <= b and b <= a, then a must equal b
        assert not (a <= b <= a), (
            f"Antisymmetry violation: Found elements where {a} <= {b} and {b} <= {a}, "
            f"but {a} != {b}."
        )


def is_transitive(a: Poset, b: Poset, c: Poset):
    if a <= b <= c:
        # Checking that if a <= b and b <= c, then a <= c
        assert a <= c, (
            f"Transitivity violation: Found path {a} <= {b} and {b} <= {c}, "
            f"but {a} is not related to {c}."
        )


def is_poset(a: Poset, b: Poset, c: Poset):
    for x in [a, b, c]:
        is_reflexive(x)

    for x in [b, c]:
        is_antisymmetric(a, x)

    is_transitive(a, b, c)


class Lattice(Poset):
    @classmethod
    @abstractmethod
    def top(cls) -> Self:
        raise NotImplementedError(f"top: {cls}")

    @classmethod
    def bot(cls) -> Self:
        return cls.abstract([])

    @abstractmethod
    def __or__(self, other: Self) -> Self: ...

    @abstractmethod
    def __and__(self, other: Self) -> Self: ...


def is_lattice_identities(a: Lattice):
    # Top element identity checks
    assert (a | a.top()) == a.top(), (
        f"Top identity fail: ({a} | {a.top()}) -> {a | a.top()} != {a.top()}"
    )
    assert (a.top() | a) == a.top(), (
        f"Top identity fail (commute): ({a.top()} | {a}) != {a.top()}"
    )
    assert (a & a.top()) == a, f"Top identity fail (meet): ({a} & {a.top()}) != {a}"
    assert (a.top() & a) == a, (
        f"Top identity fail (meet commute): ({a.top()} & {a}) != {a}"
    )

    # Bottom element identity checks
    assert (a & a.bot()) == a.bot(), (
        f"Bottom identity fail: ({a} & {a.bot()}) != {a.bot()}"
    )
    assert (a.bot() & a) == a.bot(), (
        f"Bottom identity fail (commute): ({a.bot()} & {a}) != {a.bot()}"
    )
    assert (a.bot() | a) == a, f"Bottom identity fail (join): ({a.bot()} | {a}) != {a}"
    assert (a | a.bot()) == a, (
        f"Bottom identity fail (join commute): ({a} | {a.bot()}) != {a}"
    )


def is_lattice(a: Lattice, b: Lattice, c: Lattice):
    for x in [a, b, c]:
        is_lattice_identities(x)

    if not (a | b <= c):
        # Calculate values for the error message
        assert not (a <= c and b <= c), (
            f"Upper bound check failed: ({a} | {b}) -> {a | b} is not <= {c}. "
            f"Check individual bounds: {a <= c=}, {b <= c=}."
        )

    if not (c <= a & b):
        # Calculate values for the error message
        assert not (c <= a and c <= b), (
            f"Lower bound check failed: {c} is not <= ({a} & {b}) -> {a & b}. "
            f"Check individual bounds: {c <= a=}, {c <= b=}."
        )


class Abstraction(ABC):
    """This is the minimal interface for an abstraction."""

    @classmethod
    @abstractmethod
    def abstract(cls, values: Iterable[jvms.StackValue]) -> Self:
        raise NotImplementedError(f"abstract: {cls}")

    @abstractmethod
    def __contains__(self, value: jvms.StackValue) -> bool: ...

class chooseDomain(Abstraction, Lattice):
    @classmethod
    @abstractmethod
    def from_sign(cls, code: str) -> Self: ...

    @abstractmethod
    def arithmetic(
            self, other: Self, opr: jvm.BinaryOpr
    ) -> tuple[Self, set[str]]: ... 

    @abstractmethod
    def compare(self, other: Self, opr: jvm.CmpOpr) -> Iterable[bool]: ...

    @abstractmethod
    def assume(self, other: Self, opr: jvm.CmpOpr, truth: bool = True) -> Self:
        """Keep values that can satisfy this branch's comparison."""
        ...

    @abstractmethod
    def widen(self, other: Self) -> Self:
        """Accelerate an ascending chain while remaining an over-approximation."""
        ...

    def is_bottom(self) -> bool:
        return self == type(self).bot()

def is_galoi(a: set[jvms.StackValue], b: Abstraction):
    alpha_a = b.abstract(a)

    for value in a:
        assert value in alpha_a, f"{value} not in {a}"

    if alpha_a <= b:
        for value in a:
            assert value in b, f"{value} not in {b}"


type Sign = Literal[-1, 0, 1]


def to_sign(value: jvms.StackValue) -> Sign:
    match value:
        case jvms.StackInt(v):
            return (v > 0) - (v < 0)
        case a:
            raise NotImplementedError(f"Unsupported value {value!r}")


@dataclass(frozen=True, order=True)
class SignSet(chooseDomain):
    signs: frozenset[Sign]

    def __str__(self):
        return f"{{{''.join(z for z, b in zip('-0+', [-1, 0, 1]) if b in self.signs)}}}"

    def __sexpr__(self):
        return str(self)

    @classmethod
    def from_sign(cls, code):
        return cls(frozenset(b for z, b in zip("-0+", [-1, 0, 1]) if z in code))

    @classmethod
    def abstract(cls, values: Iterable[jvms.StackValue]) -> Self:
        signs = set()
        for value in values:
            signs.add(to_sign(value))
        return cls(frozenset(signs))

    def __contains__(self, value: jvms.StackValue) -> bool:
        return to_sign(value) in self.signs

    @classmethod
    def top(cls) -> bool:
        return cls(frozenset([-1, 0, 1]))

    def __or__(self, other: "SignSet") -> "SignSet":
        if not isinstance(other, SignSet):
            return NotImplemented

        return SignSet(self.signs | other.signs)

    def __and__(self, other: "SignSet") -> "SignSet":
        if not isinstance(other, SignSet):
            return NotImplemented

        return SignSet(self.signs & other.signs)

    def assume(self, other: Self, opr: jvm.CmpOpr, truth: bool = True) -> Self:
        return type(self)(frozenset(
            sign for sign in self.signs
            if truth in type(self)(frozenset([sign])).compare(other, opr)
        ))

    def widen(self, other: Self) -> Self:
        # SignSet has finite height, so its join already guarantees termination.
        return self | other

    def arithmetic(self, other: "SignSet", opr: jvm.BinaryOpr) -> tuple[
        "SignSet", set[str]]:
        if self.is_bottom() or other.is_bottom():
            return self.bot(), set()
        match opr:
            case jvm.BinaryOpr.Add:
                output = set()
                if 1 in self.signs:
                    output.add(1)
                    if -1 in other.signs:
                        output.update([0, -1])

                if -1 in self.signs:
                    output.add(-1)
                    if 1 in other.signs:
                        output.update([0, 1])

                if 0 in self.signs:
                    output.update(other.signs)
                return (SignSet(output), set())

            case jvm.BinaryOpr.Sub:
                output = set()
                if 1 in self.signs:
                    if 1 in other.signs:
                        output.update([-1,0,1])
                    if 0 in other.signs or -1 in other.signs:
                        output.add(1)
                if -1 in self.signs:
                    if -1 in other.signs:
                        output.update([-1,0,1])
                    if 0 in other.signs or 1 in other.signs:
                        output.add(-1)
                if 0 in self.signs:
                    if 1 in other.signs:
                        output.add(-1)
                    if -1 in other.signs:
                        output.add(1)
                    if 0 in other.signs:
                        output.add(0)
                return (SignSet(output), set())

            case jvm.BinaryOpr.Mul:
                output = set()
                if 1 in self.signs:
                    if 1 in other.signs:
                        output.add(1)
                    if 0 in other.signs:
                        output.add(0)
                    if -1 in other.signs:
                        output.add(-1)
                if -1 in self.signs:
                    if -1 in other.signs:
                        output.add(1)
                    if 1 in other.signs:
                        output.add(-1)
                    if 0 in other.signs:
                        output.add(0)
                if 0 in self.signs and other.signs:
                    output.add(0)
                return (SignSet(output), set())

            case jvm.BinaryOpr.Div:
                output = set()
                errors = set()
                if 1 in self.signs:
                    if 1 in other.signs:
                        output.update([0,1])
                    if -1 in other.signs:
                        output.update([0,-1])
                    if 0 in other.signs:
                        errors.add("divide by zero")
                if -1 in self.signs:
                    if -1 in other.signs:
                        output.update([0,1])
                    if 1 in other.signs:
                        output.update([0,-1])
                    if 0 in other.signs:
                        errors.add("divide by zero")
                if 0 in self.signs:
                    if 1 in other.signs or -1 in other.signs:
                        output.add(0)
                    if 0 in other.signs:
                        errors.add("divide by zero")
                return (SignSet(frozenset(output)),errors)

            case jvm.BinaryOpr.Rem:
                output = set()
                errors = set()

                if 0 in other.signs:
                    errors.add("divide by zero")

                if 1 in other.signs or -1 in other.signs:
                    if 1 in self.signs:
                        output.update([0, 1])

                    if -1 in self.signs:
                        output.update([-1, 0])

                    if 0 in self.signs:
                        output.add(0)

                return SignSet(frozenset(output)), errors
            case _:
                raise NotImplementedError(f"TODO: {opr}")

    def compare(self, other: "SignSet", opr: jvm.CmpOpr) -> Iterable[bool]:
        match opr:
            case jvm.CmpOpr.Le:
                cases = set()
                for x in self.signs:
                    for y in other.signs:
                        if x == 0 or y == 0:
                            cases.add(x <= y)
                            continue
                        if x <= y:
                            cases.add(True)
                        if x >= y:
                            cases.add(False)
                return cases
            case jvm.CmpOpr.Ne:
                cases = set()
                for x in self.signs:
                    for y in other.signs:
                        if x != y:
                            cases.add(True)
                        elif x == 0:
                            cases.add(False)
                        else:
                            cases.update([True, False])
                return cases
            case jvm.CmpOpr.Gt:
                cases = set()
                for x in self.signs:
                    for y in other.signs:
                        if x == y and x != 0:
                            cases.update([True, False])
                        else:
                            cases.add(x > y)
                return cases
            case jvm.CmpOpr.Eq:
                cases = set()
                for x in self.signs:
                    for y in other.signs:
                        if x != y:
                            cases.add(False)
                        elif x == 0:
                            cases.add(True)
                        else:
                            cases.update([True, False])
                return cases
            case jvm.CmpOpr.Ge:
                cases = set()
                for x in self.signs:
                    for y in other.signs:
                        if x==y and x!=0:
                            cases.update([True,False])
                        else:
                            cases.add(x >= y)
                return cases
            case jvm.CmpOpr.Lt:
                cases = set()
                for x in self.signs:
                    for y in other.signs:
                        if x == y and x != 0:
                            cases.update([True, False])
                        else:
                            cases.add(x < y)
                return cases

            
            case _:
                raise NotImplementedError(f"TODO: {opr}")


from collections.abc import Iterable
from dataclasses import dataclass
from typing import Self


@dataclass(frozen=True)
class Interval(chooseDomain):
    min: int | None
    max: int | None

    def __str__(self):
        return f"{self.min if self.min is not None else '-inf'}:{self.max if self.max is not None else 'inf'}"

    def __sexpr__(self):
        return str(self)

    @classmethod
    def from_sign(cls, code: str) -> Self:
        """Return the interval hull of the requested negative/zero/positive values."""
        if not any(sign in code for sign in "-0+"):
            return cls.bot()
        lower = None if "-" in code else (0 if "0" in code else 1)
        upper = None if "+" in code else (0 if "0" in code else -1)
        return cls(lower, upper)

    # this function returns the interval that safely represents all of them
    @classmethod
    def abstract(cls, values: Iterable[jvms.StackValue]) -> Self:
        min_value = None
        max_value = None
        found_int = False
        for value in values:
            if not isinstance(value, jvms.StackInt):
                raise NotImplementedError(f"Unsupported value {value!r}")
            if not found_int:
                min_value = value.value
                max_value = value.value
                found_int = True
            else:
                min_value = min(min_value, value.value)
                max_value = max(max_value, value.value)
        if not found_int:
            return cls.bot()

        return cls(min_value,max_value)

    # returns true or false whether the value is within the array 
    def __contains__(self, value: jvms.StackValue) -> bool:
        if not isinstance(value, jvms.StackInt):
            raise NotImplementedError(f"Unsupported value {value!r}")
        
        return((self.min is None or self.min <= value.value) 
               and (self.max is None or value.value <= self.max))

    @classmethod
    def top(cls) -> Self:
        return cls(None, None)

    @classmethod
    def bot(cls) -> Self:
        return cls(1, 0)

    def __or__(self, other: "Interval") -> "Interval":
        if not isinstance(other, Interval):
            return NotImplemented
        if self.is_bottom():
            return other
        if other.is_bottom():
            return self
        if self.min is None or other.min is None:
            min_value = None
        else:
            min_value = min(self.min, other.min)
        if self.max is None or other.max is None:
            max_value = None
        else:
            max_value = max(self.max, other.max)
        return Interval(min_value, max_value)

    def widen(self, other: Self) -> Self:
        """Widen bounds that keep moving away from the current interval."""
        if self.is_bottom():
            return other
        if other.is_bottom():
            return self

        if self.min is None or other.min is None or other.min < self.min:
            lower = None
        else:
            lower = self.min

        if self.max is None or other.max is None or other.max > self.max:
            upper = None
        else:
            upper = self.max

        return type(self)(lower, upper)

    def __and__(self, other: "Interval") -> "Interval":
        if not isinstance(other, Interval):
            return NotImplemented
        if self.is_bottom() or other.is_bottom():
            return self.bot()
        if self.min is None:
            min_value = other.min
        elif other.min is None:
            min_value = self.min
        else:
            min_value = max(self.min, other.min)

        if self.max is None:
            max_value = other.max
        elif other.max is None:
            max_value = self.max
        else:
            max_value = min(self.max, other.max)
        result = Interval(min_value, max_value)
        return self.bot() if result.is_bottom() else result

    def __lt__(self, other: "Interval") -> bool:
        if not isinstance(other, Interval):
            return NotImplemented
        if self.is_bottom():
            return not other.is_bottom()
        if other.is_bottom():
            return False
        if other.min is not None:
            if self.min is None or self.min < other.min:
                return False

        if other.max is not None:
            if self.max is None or self.max > other.max:
                return False
        return self != other 

    def __gt__(self, other: "Interval") -> bool:
        if not isinstance(other, Interval):
            return NotImplemented
        return other < self

    def is_bottom(self) -> bool:
        return (
            self.min is not None
            and self.max is not None
            and self.min > self.max
        )

    def assume(self, other: Self, opr: jvm.CmpOpr, truth: bool = True) -> Self:
        if self.is_bottom() or other.is_bottom():
            return self.bot()
        if not truth:
            opr = negate_comparison(opr)
        match opr:
            case jvm.CmpOpr.Eq:
                return self & other
            case jvm.CmpOpr.Ne:
                # One interval cannot represent a hole strictly inside its bounds.
                if other.min is None or other.min != other.max:
                    return self
                excluded = other.min
                if self.min == self.max == excluded:
                    return self.bot()
                if self.min == excluded:
                    return type(self)(excluded + 1, self.max)
                if self.max == excluded:
                    return type(self)(self.min, excluded - 1)
                return self
            case jvm.CmpOpr.Lt:
                upper = None if other.max is None else other.max - 1
                return self & type(self)(None, upper)
            case jvm.CmpOpr.Le:
                return self & type(self)(None, other.max)
            case jvm.CmpOpr.Gt:
                lower = None if other.min is None else other.min + 1
                return self & type(self)(lower, None)
            case jvm.CmpOpr.Ge:
                return self & type(self)(other.min, None)
            case _:
                raise NotImplementedError(f"Unsupported interval assumption {opr}")

    def arithmetic(self, other: Self, opr: jvm.BinaryOpr) -> tuple[Self, set[str]]:
        """Arithmetic over mathematical integers; JVM overflow is not modeled."""
        if self.is_bottom() or other.is_bottom():
            return self.bot(), set()
        match opr:
            case jvm.BinaryOpr.Add:
                lower = None if self.min is None or other.min is None else self.min + other.min
                upper = None if self.max is None or other.max is None else self.max + other.max
                return type(self)(lower, upper), set()
            case jvm.BinaryOpr.Sub:
                lower = None if self.min is None or other.max is None else self.min - other.max
                upper = None if self.max is None or other.min is None else self.max - other.min
                return type(self)(lower, upper), set()
            case jvm.BinaryOpr.Mul:
                if self == type(self)(0, 0) or other == type(self)(0, 0):
                    return type(self)(0, 0), set()
                # Infinite endpoints are safe here; neither interval is exactly zero.
                a = float("-inf") if self.min is None else self.min
                b = float("inf") if self.max is None else self.max
                c = float("-inf") if other.min is None else other.min
                d = float("inf") if other.max is None else other.max
                def product(x, y):
                    return 0 if x == 0 or y == 0 else x * y
                products = [product(x, y) for x in (a, b) for y in (c, d)]
                lo, hi = min(products), max(products)
                return type(self)(None if lo == float("-inf") else lo,
                                  None if hi == float("inf") else hi), set()
            case jvm.BinaryOpr.Div | jvm.BinaryOpr.Rem:
                errors = {"divide by zero"} if jvms.StackInt(0) in other else set()
                if other == type(self)(0, 0):
                    return self.bot(), errors
                if opr == jvm.BinaryOpr.Rem:
                    bound = None if other.min is None or other.max is None else max(abs(other.min), abs(other.max)) - 1
                    lower = 0 if self.min is not None and self.min >= 0 else (None if bound is None else -bound)
                    upper = 0 if self.max is not None and self.max <= 0 else bound
                    return type(self)(lower, upper), errors
                if any(x is None for x in (self.min, self.max, other.min, other.max)):
                    return self.top(), errors
                # Extremes occur at numerator endpoints and divisor endpoints
                # or at the nonzero divisors closest to zero.
                divisors = {other.min, other.max}
                divisors.update(v for v in (-1, 1) if other.min <= v <= other.max)
                divisors.discard(0)
                def trunc_div(x, y):
                    quotient = abs(x) // abs(y)
                    return -quotient if (x < 0) != (y < 0) else quotient
                results = [trunc_div(x, y) for x in (self.min, self.max) for y in divisors]
                return type(self)(min(results), max(results)), errors
            case _:
                raise NotImplementedError(f"Unsupported interval operation {opr}")


    def compare(self, other: Self, opr: jvm.CmpOpr) -> Iterable[bool]:
        """Return the possible comparison outcomes for the two intervals."""
        if self.is_bottom() or other.is_bottom():
            return set()

        lower = float("-inf") if self.min is None else self.min
        upper = float("inf") if self.max is None else self.max
        other_lower = float("-inf") if other.min is None else other.min
        other_upper = float("inf") if other.max is None else other.max

        match opr:
            case jvm.CmpOpr.Lt:
                possible_true = lower < other_upper
                possible_false = upper >= other_lower
            case jvm.CmpOpr.Le:
                possible_true = lower <= other_upper
                possible_false = upper > other_lower
            case jvm.CmpOpr.Gt:
                possible_true = upper > other_lower
                possible_false = lower <= other_upper
            case jvm.CmpOpr.Ge:
                possible_true = upper >= other_lower
                possible_false = lower < other_upper
            case jvm.CmpOpr.Eq:
                possible_true = max(lower, other_lower) <= min(upper, other_upper)
                possible_false = not (lower == upper == other_lower == other_upper)
            case jvm.CmpOpr.Ne:
                possible_true = not (lower == upper == other_lower == other_upper)
                possible_false = max(lower, other_lower) <= min(upper, other_upper)
            case _:
                raise NotImplementedError(f"Unsupported interval comparison {opr}")

        outcomes = set()
        if possible_true:
            outcomes.add(True)
        if possible_false:
            outcomes.add(False)
        return outcomes


@dataclass(frozen=True)
class SignInterval(chooseDomain):
    """Reduced product: each integer must satisfy BOTH components.
    """

    sign: SignSet
    interval: Interval

    def __post_init__(self):
        sign, interval = self._reduce(self.sign, self.interval)
        object.__setattr__(self, "sign", sign)
        object.__setattr__(self, "interval", interval)

    @staticmethod
    def _reduce(sign: SignSet, interval: Interval) -> tuple[SignSet, Interval]:
        if sign.is_bottom() or interval.is_bottom():
            return SignSet.bot(), Interval.bot()

        # Interval -> sign: discard signs with no values inside the interval.
        possible = set()
        if interval.min is None or interval.min < 0:
            possible.add(-1)
        if jvms.StackInt(0) in interval:
            possible.add(0)
        if interval.max is None or interval.max > 0:
            possible.add(1)
        sign = SignSet(frozenset(sign.signs & possible))
        if sign.is_bottom():
            return SignSet.bot(), Interval.bot()

        # Sign -> interval: tighten endpoints; e.g. {+} with [0, 7] gives [1, 7].
        # A missing interior zero stays represented by the sign component.
        code = "".join(c for c, s in zip("-0+", (-1, 0, 1)) if s in sign.signs)
        interval = interval & Interval.from_sign(code)
        return sign, interval

    def reduce(self) -> Self:
        """Return a normalized pair (all instances are already reduced)."""
        return type(self)(self.sign, self.interval)

    def __str__(self):
        return f"{self.sign}@{self.interval}"

    def __sexpr__(self):
        return str(self)

    @classmethod
    def abstract(cls, values: Iterable[jvms.StackValue]) -> Self:
        values = tuple(values)  # Both abstractions must see generator inputs.
        return cls(SignSet.abstract(values), Interval.abstract(values))

    @classmethod
    def top(cls) -> Self:
        return cls(SignSet.top(), Interval.top())

    @classmethod
    def bot(cls) -> Self:
        return cls(SignSet.bot(), Interval.bot())

    @classmethod
    def from_sign(cls, code: str) -> Self:
        return cls(SignSet.from_sign(code), Interval.from_sign(code))

    def is_bottom(self) -> bool:
        return self.sign.is_bottom()  # Reduction synchronizes both bottoms.

    def __contains__(self, value: jvms.StackValue) -> bool:
        return value in self.sign and value in self.interval

    def __or__(self, other: Self) -> Self:
        if not isinstance(other, SignInterval):
            return NotImplemented
        return type(self)(self.sign | other.sign, self.interval | other.interval)

    def widen(self, other: Self) -> Self:
        return type(self)(self.sign.widen(other.sign), self.interval.widen(other.interval))

    def __and__(self, other: Self) -> Self:
        if not isinstance(other, SignInterval):
            return NotImplemented
        return type(self)(self.sign & other.sign, self.interval & other.interval)

    def __lt__(self, other: Self) -> bool:
        if not isinstance(other, SignInterval):
            return NotImplemented
        return (
            self != other
            and self.sign.signs <= other.sign.signs
            and self.interval <= other.interval
        )

    def __gt__(self, other: Self) -> bool:
        if not isinstance(other, SignInterval):
            return NotImplemented
        return other < self

    def arithmetic(self, other: Self, opr: jvm.BinaryOpr) -> tuple[Self, set[str]]:
        if self.is_bottom() or other.is_bottom():
            return self.bot(), set()
        sign, sign_errors = self.sign.arithmetic(other.sign, opr)
        interval, interval_errors = self.interval.arithmetic(other.interval, opr)
        # Both domains describe the same execution and report the same error kinds.
        # In particular {-+}@[-2,2] excludes zero despite its interval containing it.
        errors = sign_errors & interval_errors
        return type(self)(sign, interval), errors

    def compare(self, other: Self, opr: jvm.CmpOpr) -> Iterable[bool]:
        return set(self.sign.compare(other.sign, opr)) & set(
            self.interval.compare(other.interval, opr)
        )

    def assume(self, other: Self, opr: jvm.CmpOpr, truth: bool = True) -> Self:
        return type(self)(
            self.sign.assume(other.sign, opr, truth),
            self.interval.assume(other.interval, opr, truth),
        )


@dataclass(frozen=True)
class ListValue(Abstraction, Lattice):
    """Finite integer sequences: length, element hull, and optional fixed slots.

    Slots are retained for exact lengths up to MAX_TRACKED_LENGTH. Stores are
    weak updates because an allocation site may represent multiple objects.
    """

    MAX_TRACKED_LENGTH = 64
    length: Interval
    element: Interval
    elements: tuple[Interval, ...] = ()

    def __post_init__(self):
        length = self.length & Interval(0, None)
        element = self.element
        items = self.elements
        if items and length != Interval(len(items), len(items)):
            raise ValueError("indexed elements require a matching exact length")
        if items:
            items = tuple(item & element for item in items)
            if any(item.is_bottom() for item in items):
                length = Interval.bot()
            else:
                element = Interval.bot()
                for item in items:
                    element = element | item
        if element.is_bottom() and not length.is_bottom():
            length = length & Interval(0, 0)
        if length.is_bottom():
            length, element, items = Interval.bot(), Interval.bot(), ()
        elif length == Interval(0, 0):
            element, items = Interval.bot(), ()
        elif length.min == length.max and length.max <= self.MAX_TRACKED_LENGTH:
            items = items or (element,) * length.max
        else:
            items = ()
        object.__setattr__(self, "length", length)
        object.__setattr__(self, "element", element)
        object.__setattr__(self, "elements", items)

    def __str__(self):
        indexed = f"; items=[{', '.join(map(str, self.elements))}]" if self.elements else ""
        return f"list(len={self.length}; elem={self.element}{indexed})"

    def __sexpr__(self):
        return str(self)

    @classmethod
    def abstract(cls, values: Iterable[Iterable[jvms.StackValue]]) -> Self:
        result = cls.bot()
        for values_ in values:
            items = tuple(Interval.abstract([v]) for v in values_)
            element = Interval.bot()
            for item in items:
                element = element | item
            n = len(items)
            result = result | cls(Interval(n, n), element,
                                  items if n <= cls.MAX_TRACKED_LENGTH else ())
        return result

    def __contains__(self, values: Iterable[jvms.StackValue]) -> bool:
        items = tuple(values)
        return (jvms.StackInt(len(items)) in self.length
                and all(value in (self.elements[i] if self.elements else self.element)
                        for i, value in enumerate(items)))

    @classmethod
    def top(cls) -> Self:
        return cls(Interval(0, None), Interval.top())

    @classmethod
    def bot(cls) -> Self:
        return cls(Interval.bot(), Interval.bot())

    def is_bottom(self) -> bool:
        return self.length.is_bottom()

    def __or__(self, other: Self) -> Self:
        if not isinstance(other, ListValue):
            return NotImplemented
        if self.is_bottom():
            return other
        if other.is_bottom():
            return self
        items = ()
        if self.elements and other.elements and len(self.elements) == len(other.elements):
            items = tuple(a | b for a, b in zip(self.elements, other.elements))
        return type(self)(self.length | other.length, self.element | other.element, items)

    def __and__(self, other: Self) -> Self:
        if not isinstance(other, ListValue):
            return NotImplemented
        length = self.length & other.length
        element = self.element & other.element
        items = ()
        if self.elements and other.elements:
            if len(self.elements) == len(other.elements):
                items = tuple(a & b for a, b in zip(self.elements, other.elements))
        elif self.elements or other.elements:
            items = tuple(a & element for a in (self.elements or other.elements))
        if length.is_bottom():
            return self.bot()
        return type(self)(length, element, items)

    def __lt__(self, other: Self) -> bool:
        if not isinstance(other, ListValue):
            return NotImplemented
        if self.is_bottom():
            return not other.is_bottom()
        if other.is_bottom() or not self.length <= other.length:
            return False

        # The summary interval is the semantic element component. Indexed
        # intervals only refine it when both values track the same length.
        if not self.element <= other.element:
            return False
        if self.elements and other.elements:
            return self != other and all(a <= b for a, b in zip(self.elements, other.elements))
        return self != other

    def __gt__(self, other: Self) -> bool:
        if not isinstance(other, ListValue):
            return NotImplemented
        return other < self

    def valid_indices(self, index: Interval) -> Interval:
        upper = None if self.length.max is None else self.length.max - 1
        return index & Interval(0, upper)

    def may_fail(self, index: Interval) -> bool:
        return not (index.min is not None and index.min >= 0
                    and index.max is not None and self.length.min is not None
                    and index.max < self.length.min)

    def load(self, index: Interval) -> Interval:
        index = self.valid_indices(index)
        if self.is_bottom() or index.is_bottom():
            return Interval.bot()
        if self.elements:
            lower = index.min
            upper = min(len(self.elements) - 1, index.max)
            result = Interval.bot()
            for item in self.elements[lower:upper + 1]:
                result = result | item
            return result
        return self.element

    def store(self, index: Interval, value: Interval) -> Self:
        index = self.valid_indices(index)
        if index.is_bottom() or value.is_bottom():
            return self
        if self.elements:
            items = tuple(item | value if i >= index.min and (index.max is None or i <= index.max)
                          else item for i, item in enumerate(self.elements))
            return type(self)(self.length, self.element | value, items)
        return type(self)(self.length, self.element | value)

    def widen(self, other: Self) -> Self:
        if self.is_bottom():
            return other
        joined = self | other
        items = ()
        if self.elements and joined.elements:
            items = tuple(widen_interval(a, b) for a, b in zip(self.elements, joined.elements))
        return type(self)(widen_interval(self.length, joined.length),
                          widen_interval(self.element, joined.element), items)


@dataclass(frozen=True)
class Constant(chooseDomain):
    """Flat scalar for list-only execution. Non-null is an opaque JVM reference."""

    value: int | Literal["unknown", "unreachable", "non-null"]

    def __str__(self):
        return str(self.value)

    @classmethod
    def top(cls):
        return cls("unknown")

    @classmethod
    def bot(cls):
        return cls("unreachable")

    @classmethod
    def abstract(cls, values):
        result = cls.bot()
        for value in values:
            match value:
                case jvms.StackInt(n):
                    item = cls(n)
                case jvms.StackReference(address):
                    item = cls("non-null") if address else cls(0)
                case _:
                    raise NotImplementedError(f"Unsupported value {value!r}")
            result = result | item
        return result

    @classmethod
    def from_sign(cls, code):
        return cls.from_interval(Interval.from_sign(code))

    @classmethod
    def from_interval(cls, bounds):
        if bounds.is_bottom():
            return cls.bot()
        if bounds.min is not None and bounds.min == bounds.max:
            return cls(bounds.min)
        return cls.top()

    @property
    def interval(self):
        if isinstance(self.value, int):
            return Interval(self.value, self.value)
        if self.value == "non-null":
            return Interval(1, None)
        return Interval.bot() if self.is_bottom() else Interval.top()

    def __contains__(self, value):
        return type(self).abstract([value]) <= self

    def __lt__(self, other):
        return self != other and (self.is_bottom() or other == self.top())

    def __gt__(self, other):
        return other < self

    def __or__(self, other):
        if self == other or other.is_bottom():
            return self
        return other if self.is_bottom() else self.top()

    def __and__(self, other):
        if self == other or other == self.top():
            return self
        return other if self == self.top() else self.bot()

    def widen(self, other):
        return self | other

    def arithmetic(self, other, opr):
        if (opr == jvm.BinaryOpr.Rem and isinstance(self.value, int)
                and isinstance(other.value, int) and other.value != 0):
            remainder = abs(self.value) % abs(other.value)
            return type(self)(-remainder if self.value < 0 else remainder), set()
        bounds, errors = self.interval.arithmetic(other.interval, opr)
        return self.from_interval(bounds), errors

    def compare(self, other, opr):
        return self.interval.compare(other.interval, opr)

    def assume(self, other, opr, truth=True):
        bounds = self.interval.assume(other.interval, opr, truth)
        if bounds.is_bottom():
            return self.bot()
        return self.from_interval(bounds) if self == self.top() else self


@dataclass(frozen=True)
class ListDomain(chooseDomain):
    """Scalar values paired with possible heap allocation sites.

    None means unknown sites; a finite set is ordered by inclusion. Heap
    contents live in State so aliases always observe the same updates.
    """

    scalar_domain = chooseDomain
    scalar: chooseDomain
    references: frozenset[object] | None = None

    def __post_init__(self):
        # Only positive reference values can designate a heap site.
        upper = self.interval.max
        if upper is not None and upper <= 0:
            object.__setattr__(self, "references", frozenset())

    def __str__(self):
        return str(self.scalar)

    def __sexpr__(self):
        return str(self)

    @classmethod
    def abstract(cls, values) -> Self:
        return cls(cls.scalar_domain.abstract(values))

    @classmethod
    def from_sign(cls, code: str) -> Self:
        return cls(cls.scalar_domain.from_sign(code))

    @classmethod
    def reference(cls, site=None):
        sites = None if site is None else frozenset([site])
        return cls(cls.non_null_scalar, sites)

    @classmethod
    def top(cls) -> Self:
        return cls(cls.scalar_domain.top())

    @classmethod
    def bot(cls) -> Self:
        return cls(cls.scalar_domain.bot())

    def is_bottom(self) -> bool:
        return self.scalar.is_bottom()

    def __contains__(self, value) -> bool:
        return value in self.scalar

    @property
    @abstractmethod
    def interval(self) -> Interval:
        """Project the scalar to the interval used in array summaries."""

    @classmethod
    @abstractmethod
    def from_interval(cls, bounds: Interval) -> Self:
        """Read an array length or element into this scalar domain."""

    def __or__(self, other: Self) -> Self:
        if type(other) is not type(self):
            return NotImplemented
        if self.is_bottom():
            return other
        if other.is_bottom():
            return self
        refs = None if self.references is None or other.references is None else self.references | other.references
        return type(self)(self.scalar | other.scalar, refs)

    def __and__(self, other: Self) -> Self:
        if type(other) is not type(self):
            return NotImplemented
        refs = (other.references if self.references is None else self.references
                if other.references is None else self.references & other.references)
        return type(self)(self.scalar & other.scalar, refs)

    def __lt__(self, other: Self) -> bool:
        if type(other) is not type(self):
            return NotImplemented
        if self.is_bottom():
            return not other.is_bottom()
        if other.is_bottom() or not self.scalar <= other.scalar:
            return False
        if other.references is not None:
            if self.references is None or not self.references <= other.references:
                return False
        return self != other

    def __gt__(self, other: Self) -> bool:
        if type(other) is not type(self):
            return NotImplemented
        return other < self

    def arithmetic(self, other: Self, opr: jvm.BinaryOpr) -> tuple[Self, set[str]]:
        result, errors = self.scalar.arithmetic(other.scalar, opr)
        return type(self)(result), errors

    def widen(self, other: Self) -> Self:
        return self | other

    def compare(self, other: Self, opr: jvm.CmpOpr) -> Iterable[bool]:
        return self.scalar.compare(other.scalar, opr)

    def assume(self, other: Self, opr: jvm.CmpOpr, truth: bool = True) -> Self:
        return type(self)(self.scalar.assume(other.scalar, opr, truth), self.references)


class ListOnly(ListDomain):
    scalar_domain = Constant
    non_null_scalar = Constant("non-null")

    @property
    def interval(self):
        return self.scalar.interval

    @classmethod
    def from_interval(cls, bounds):
        return cls(Constant.from_interval(bounds))


class SignList(ListDomain):
    scalar_domain = SignSet
    non_null_scalar = SignSet.from_sign("+")

    @property
    def interval(self):
        code = "".join(s for n, s in [(-1, "-"), (0, "0"), (1, "+")] if n in self.scalar.signs)
        return Interval.from_sign(code)

    @classmethod
    def from_interval(cls, bounds):
        signs = set()
        if not bounds.is_bottom():
            if bounds.min is None or bounds.min < 0:
                signs.add(-1)
            if jvms.StackInt(0) in bounds:
                signs.add(0)
            if bounds.max is None or bounds.max > 0:
                signs.add(1)
        return cls(SignSet(frozenset(signs)))


class IntervalList(ListDomain):
    scalar_domain = Interval
    non_null_scalar = Interval.from_sign("+")

    @property
    def interval(self):
        return self.scalar

    @classmethod
    def from_interval(cls, bounds):
        return cls(bounds)

    def widen(self, other):
        joined = self | other
        return type(self)(widen_interval(self.interval, joined.interval), joined.references)


class SignIntervalList(ListDomain):
    scalar_domain = SignInterval
    non_null_scalar = SignInterval.from_sign("+")

    @property
    def sign(self):
        return self.scalar.sign

    @property
    def interval(self):
        return self.scalar.interval

    @classmethod
    def from_interval(cls, bounds):
        return cls(SignInterval(SignSet.top(), bounds))

    def widen(self, other):
        joined = self | other
        return type(self)(SignInterval(joined.sign, widen_interval(self.interval, joined.interval)),
                          joined.references)


def widen_interval(before: Interval, after: Interval) -> Interval:
    """Drop moving bounds so ascending interval chains stabilize."""
    if before.is_bottom():
        return after
    joined = before | after
    lower = before.min if joined.min == before.min else None
    upper = before.max if joined.max == before.max else None
    return Interval(lower, upper)
