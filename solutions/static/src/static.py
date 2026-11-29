import argparse
import os
import sys
from collections import deque
from collections.abc import Iterable
from dataclasses import dataclass, field, replace

from abstractions import (
    Interval,
    ListValue,
    ListDomain,
    ListOnly,
    SignList,
    IntervalList,
    SignIntervalList,
    SignInterval,
    SignSet,
    chooseDomain,
    reverse_comparison,
)

import jpamb
import sexpr
from jpamb import jvm
from jvm.state import PC, StackInt


def selected_domain() -> type[chooseDomain]:
    """Use the same domain for analysis and traces, including JPAMB subprocesses."""
    name = os.environ.get("JPAMB_DOMAIN", "combined").lower()
    domains = {
        "sign": SignSet, "interval": Interval, "combined": SignInterval,
        "list-only": ListOnly, "sign+list": SignList, "interval+list": IntervalList,
        "sign+interval": SignInterval, "sign+interval+list": SignIntervalList,
        "list": SignIntervalList,
    }
    if name not in domains:
        raise ValueError(f"Unknown JPAMB_DOMAIN {name!r}. Choose from {', '.join(domains)}")
    return domains[name]


def non_null_reference(domain, site=None):
    if issubclass(domain, ListDomain):
        return domain.reference(site)
    return domain.from_sign("+")


@dataclass(frozen=True)
class State(sexpr.AsSExpr):
    locals: tuple[chooseDomain, ...]
    stack: tuple[chooseDomain, ...]
    origins: tuple[int | None, ...] = field(default=(), repr=False)
    # Array lengths follow reference values; None means no known length.
    local_lengths: tuple[chooseDomain | None, ...] = ()
    stack_lengths: tuple[chooseDomain | None, ...] = ()
    arrays: tuple[tuple[object, ListValue], ...] = field(default=(), repr=False)

    def __post_init__(self):
        assert isinstance(self.locals, tuple)
        assert isinstance(self.stack, tuple)
        if not self.origins:
            object.__setattr__(self, "origins", (None,) * len(self.stack))
        assert len(self.origins) == len(self.stack)
        if not self.local_lengths:
            object.__setattr__(self, "local_lengths", (None,) * len(self.locals))
        if not self.stack_lengths:
            object.__setattr__(self, "stack_lengths", (None,) * len(self.stack))
        assert len(self.local_lengths) == len(self.locals)
        assert len(self.stack_lengths) == len(self.stack)

    def __sexpr__(self):
        # Origins are internal metadata; keep the existing locals/stack trace format.
        return [
            sexpr.item("state"),
            sexpr.option("locals", sexpr.sexpr(tuple(self.trace_value(v) for v in self.locals))),
            sexpr.option("stack", sexpr.sexpr(tuple(self.trace_value(v) for v in self.stack))),
        ]

    def __str__(self):
        return f"{', '.join(map(str, self.locals))}/{':'.join(map(str, self.stack))}"

    def __or__(self, other):
        assert isinstance(other, State), f"Expected State but got {other!r}"
        assert len(self.stack) == len(other.stack), "Stacks should be equal lenght"
        assert len(self.locals) == len(other.locals), "Locals should be equal lenght"

        merged_arrays = dict(self.arrays)
        for reference, summary in other.arrays:
            merged_arrays[reference] = (
                merged_arrays[reference] | summary if reference in merged_arrays else summary
            )
        return State(
            tuple(s1 | s2 for s1, s2 in zip(self.locals, other.locals)),
            tuple(s1 | s2 for s1, s2 in zip(self.stack, other.stack)),
            tuple(a if a == b else None for a, b in zip(self.origins, other.origins)),
            tuple(join_length(a, b) for a, b in zip(self.local_lengths, other.local_lengths)),
            tuple(join_length(a, b) for a, b in zip(self.stack_lengths, other.stack_lengths)),
            tuple(sorted(merged_arrays.items(), key=lambda item: str(item[0]))),
        )

    def push(self, value: chooseDomain, origin: int | None = None, length=None):
        assert isinstance(value, chooseDomain), f"Expected abstract value but got {value}"
        return replace(self, stack=self.stack + (value,),
                       origins=self.origins + (origin,),
                       stack_lengths=self.stack_lengths + (length,))

    def pop(self, number=1):
        return self.stack[-number:], replace(
            self, stack=self.stack[:-number], origins=self.origins[:-number],
            stack_lengths=self.stack_lengths[:-number],
        )

    def load(self, index):
        return self.locals[index]

    def store(self, index, value, length=None):
        return replace(
            self,
            locals=self.locals[:index] + (value,) + self.locals[index + 1:],
            # A stack copy of the OLD local must not refine its NEW value.
            origins=tuple(None if origin == index else origin for origin in self.origins),
            local_lengths=self.local_lengths[:index] + (length,) + self.local_lengths[index + 1:],
        )

    def refine_local(self, index: int, value: chooseDomain):
        value = self.locals[index] & value
        if value.is_bottom():
            return None
        return replace(
            self,
            locals=self.locals[:index] + (value,) + self.locals[index + 1:],
            stack=tuple(
                current & value if origin == index else current
                for current, origin in zip(self.stack, self.origins)
            ),
        )

    def trace_value(self, value):
        if isinstance(value, ListDomain) and value.references:
            return f"{value.scalar}#{self.array_summary(value.references)}"
        return value

    def array_summary(self, references: frozenset | None) -> ListValue:
        # Unknown references may include external arrays absent from the heap.
        if references is None:
            return ListValue.top()
        arrays = dict(self.arrays)
        result = ListValue.bot()
        for reference in references:
            if reference not in arrays:
                return ListValue.top()
            result = result | arrays[reference]
        return result

    def with_array(self, reference: object, summary: ListValue):
        arrays = dict(self.arrays)
        arrays[reference] = summary
        return replace(self, arrays=tuple(sorted(arrays.items(), key=lambda item: str(item[0]))))

    def write_array(self, references: frozenset | None, index: Interval, value: Interval):
        return replace(self, arrays=tuple(
            (site, summary.store(index, value) if references is None or site in references else summary)
            for site, summary in self.arrays
        ))

    def havoc_arrays(self):
        # Calls may mutate array arguments; retaining old contents is unsound.
        return replace(self, arrays=tuple(
            (site, ListValue(summary.length, Interval.top())) for site, summary in self.arrays
        ))

    def array_length(self, position):
        reference = self.stack[position]
        if isinstance(reference, ListDomain) and reference.references:
            length = self.array_summary(reference.references).length
            return type(reference).from_interval(length)
        return self.stack_lengths[position]

    def check_bounds(self, position, index, zero):
        """Return (may fail, may succeed) before projecting a heap length to a scalar."""
        reference = self.stack[position]
        if isinstance(reference, ListDomain) and reference.references:
            summary = self.array_summary(reference.references)
            bounds = index.interval
            return summary.may_fail(bounds), not summary.valid_indices(bounds).is_bottom()
        length = self.stack_lengths[position]
        if length is None:
            length = type(index).from_sign("0+")
        may_fail = (True in index.compare(zero, jvm.CmpOpr.Lt)
                    or True in index.compare(length, jvm.CmpOpr.Ge))
        may_succeed = (True in index.compare(zero, jvm.CmpOpr.Ge)
                       and True in index.compare(length, jvm.CmpOpr.Lt))
        return may_fail, may_succeed

    def refine_access_index(self, reference, index, origin):
        """On the successful path, an array index must be within its bounds."""
        if not isinstance(reference, ListDomain) or not reference.references:
            return self, index
        valid = self.array_summary(reference.references).valid_indices(index.interval)
        narrowed = index & type(index).from_interval(valid)
        if narrowed.is_bottom():
            return None, narrowed
        return (self.refine_local(origin, narrowed) if origin is not None else self), narrowed

    def widen(self, joined):
        before_arrays = dict(self.arrays)
        return replace(
            joined,
            locals=tuple(a.widen(b) for a, b in zip(self.locals, joined.locals)),
            stack=tuple(a.widen(b) for a, b in zip(self.stack, joined.stack)),
            local_lengths=tuple(
                a.widen(b) if a is not None and b is not None else None
                for a, b in zip(self.local_lengths, joined.local_lengths)
            ),
            stack_lengths=tuple(
                a.widen(b) if a is not None and b is not None else None
                for a, b in zip(self.stack_lengths, joined.stack_lengths)
            ),
            arrays=tuple((key, before_arrays[key].widen(value) if key in before_arrays else value)
                         for key, value in joined.arrays),
        )

    def assume(self, left, right, op, truth, left_origin=None, right_origin=None):
        """Refine locals on one edge, using load provenance rather than value equality."""
        if left_origin is not None and left_origin == right_origin:
            reflexive = op in (jvm.CmpOpr.Eq, jvm.CmpOpr.Le, jvm.CmpOpr.Ge)
            if truth != reflexive:
                return None

        narrowed_left = left.assume(right, op, truth)
        narrowed_right = right.assume(narrowed_left, reverse_comparison(op), truth)
        if narrowed_left.is_bottom() or narrowed_right.is_bottom():
            return None

        after = self
        for origin, value in ((left_origin, narrowed_left), (right_origin, narrowed_right)):
            if origin is not None:
                after = after.refine_local(origin, value)
                if after is None:
                    return None
        return after


def join_length(left, right):
    # An unknown length on either branch must remain unknown after merging.
    return None if left is None or right is None else left | right


@dataclass(frozen=True)
class ArrayLoadFinding:
    """THIS IS EVIDENCE BEHIND EACH POSSIBLE ARRAY READ ERROR!!,
    Holds instruction location, abstract index value and remembered array length :)
    """
    pc: PC
    index: chooseDomain
    array_length: chooseDomain | None
    # The recognized index is input * input_multiplier + input_offset.
    input_offset: int | None = None
    input_multiplier: int = 1
    is_store: bool = False


def integer_input_slot(methodid: jvm.AbsMethodID) -> int | None:
    """Find the int input in the two method shapes we currently support."""
    params = methodid.extension.params
    if len(params) == 1 and isinstance(params[0], jvm.Int):
        return 0
    if (len(params) == 2 and isinstance(params[0], jvm.Array)
            and isinstance(params[0].contains, jvm.Int)
            and isinstance(params[1], jvm.Int)):
        return 1
    return None


def index_input_transform(bc: jpamb.Bytecode, pc: PC, state: State) -> tuple[int, int] | None:
    """Recognise direct input, input + 1, or input multiplied by a constant."""
    input_slot = integer_input_slot(pc.method)
    if input_slot is None:
        return None
    origin = state.origins[-1]

    method = bc.getmethod(pc.method)
    # Reject even writes after the access: a simple conservative first check.
    if any(isinstance(op, (jvm.Store, jvm.Incr)) and op.index == input_slot
           for op in method.opcodes):
        return None
    # Our parameter positions assume a static method, with no `this` argument.
    metadata = bc.suite.findmethod(pc.method, eff=bc.eff)
    if "static" not in metadata["access"]:
        return None
    if origin == input_slot:
        return (1, 0)

    # Match either an expression immediately before the read or one assignment
    # to the index local, with no branches before the read.
    if origin is None:
        assignment = pc.offset
    else:
        writes = [i for i, op in enumerate(method.opcodes)
                  if isinstance(op, (jvm.Store, jvm.Incr)) and op.index == origin]
        if len(writes) != 1 or not 3 <= writes[0] < pc.offset:
            return None
        assignment = writes[0]
        if not isinstance(method.opcodes[assignment], jvm.Store):
            return None
    if assignment < 3:
        return None
    if any(isinstance(op, (jvm.If, jvm.Ifz, jvm.Goto))
           for op in method.opcodes[:pc.offset]):
        return None
    match method.opcodes[assignment - 3:assignment]:
        case [jvm.Load(type=jvm.Int(), index=loaded_slot),
              jvm.Push(type=jvm.Int(), value=1),
              jvm.Binary(type=jvm.Int(), operant=jvm.BinaryOpr.Add)] if loaded_slot == input_slot:
            return (1, 1)
        case [jvm.Load(type=jvm.Int(), index=loaded_slot),
              jvm.Push(type=jvm.Int(), value=constant),
              jvm.Binary(type=jvm.Int(), operant=jvm.BinaryOpr.Mul)] if loaded_slot == input_slot:
            return (constant, 0)
        case [jvm.Push(type=jvm.Int(), value=constant),
              jvm.Load(type=jvm.Int(), index=loaded_slot),
              jvm.Binary(type=jvm.Int(), operant=jvm.BinaryOpr.Mul)] if loaded_slot == input_slot:
            return (constant, 0)
    return None


def boundary_inputs(finding: ArrayLoadFinding) -> list[int]:
    """Translate index boundaries into inputs for the recognized expression."""
    if finding.input_offset is None:
        return []

    length = finding.array_length
    if isinstance(length, (SignInterval, ListDomain)):
        length = length.interval
    if not isinstance(length, Interval):
        return []
    if not isinstance(length.min, int) or length.min != length.max:
        return []
    if not 0 <= length.min <= (1 << 31) - 1:
        return []

    multiplier = finding.input_multiplier
    if multiplier == 0:
        return []

    candidates = set()
    for index in (-1, 0, length.min - 1, length.min):
        numerator = index - finding.input_offset
        lower = numerator // multiplier
        upper = -(-numerator // multiplier)
        for value in (lower, upper):
            actual_index = value * multiplier + finding.input_offset
            if (-(1 << 31) <= value < (1 << 31)
                    and -(1 << 31) <= actual_index < (1 << 31)):
                candidates.add(value)
    return sorted(candidates)


@dataclass(frozen=True)
class BoundaryTestResult:
    input_value: int
    outcome: str
    steps: int
    reached_access: bool
    confirmed_bounds_error: bool
    arguments: jpamb.Input | None = None


def run_boundary_tests(
    bc: jpamb.Bytecode, finding: ArrayLoadFinding, max_steps: int = 100,
    array_length: int | None = None,
) -> list[BoundaryTestResult]:
    """This actually "runs" the findings we had and test it and then reports back what the result was."""
    candidates = boundary_inputs(finding)
    if not candidates:
        return []
    input_slot = integer_input_slot(finding.pc.method)
    if input_slot is None or (input_slot == 1 and array_length is None):
        return []

    # Both solution packages must be installed in the same Python environment.
    import dynamic

    results = []
    for value in candidates:
        arguments = [jpamb.case.Int(value)]
        if input_slot == 1:
            # Array contents do not affect these bounds tests; zeros are enough.
            arguments.insert(0, jpamb.case.Array(jvm.Int(), (0,) * array_length))
        inputs = jpamb.Input(tuple(arguments))
        outcome = "step limit"
        steps = 0
        reached_access = False
        confirmed = False
        try:
            state = dynamic.initial(bc, finding.pc.method, inputs)
            for _ in range(max_steps):
                pc, state = dynamic.step(bc, state)
                steps += 1
                reached_access |= pc == finding.pc
                if isinstance(state, str):
                    outcome = state
                    confirmed = outcome == "out of bounds" and pc == finding.pc
                    break
        except NotImplementedError as error:
            # Unsupported interpreter instructions
            outcome = f"unsupported: {error}"
        results.append(BoundaryTestResult(
            value, outcome, steps, reached_access, confirmed, inputs
        ))
    return results


def manystep(
    bc: jpamb.Bytecode,
    pc: PC,
    state: State,
    domain: type[chooseDomain] = SignInterval,
    findings: dict[PC, ArrayLoadFinding] | None = None,
) -> Iterable[tuple[PC, object] | str]:
    opr = bc[pc]
    zero = domain.abstract([StackInt(0)])
    match opr:
        case jvm.Get(static=True, field=field):
            # Hack - Only handle the assertion case
            assert field.extension.name == "$assertionsDisabled"

            # Hack - Assuming assertions are never disabled
            va = domain.abstract([StackInt(0)])

            yield (pc + 1, state.push(va))

        case jvm.Ifz(condition=op, target=target):
            origin = state.origins[-1]
            [val], after = state.pop(1)

            for res in val.compare(zero, op):
                refined = after.assume(val, zero, op, res, origin)
                if refined is not None:
                    yield (pc % target if res else pc + 1, refined)

        case jvm.If(condition=op, target=target):
            left_origin, right_origin = state.origins[-2:]
            [v1,v2], after = state.pop(2)
            for res in v1.compare(v2,op):
                refined = after.assume(v1, v2, op, res, left_origin, right_origin)
                if refined is not None:
                    yield (pc % target if res else pc + 1, refined)

        case jvm.Load(index=i):
            va = state.load(i)
            yield (pc + 1, state.push(va, i, state.local_lengths[i]))

        case jvm.Goto(target=t):
            yield (pc % t, state)

        case jvm.Binary(operant=op):
            [v1, v2], after = state.pop(2)
            result, errors = v1.arithmetic(v2,op)
            for error in errors:
                yield error
            if not result.is_bottom():
                yield (pc+1, after.push(result))

        case jvm.Negate(type=jvm.Int()):
            [value], after = state.pop(1)
            result, errors = zero.arithmetic(value, jvm.BinaryOpr.Sub)
            yield from errors
            if not result.is_bottom():
                yield (pc + 1, after.push(result))

        case jvm.Push(type=t, value=v):
            if isinstance(t, jvm.Int):
                value = domain.abstract([StackInt(v)])

            elif isinstance(t, jvm.Reference) or str(t).startswith(("L", "[")):
                value = domain.from_sign("0") if v == 0 else non_null_reference(domain)

            else:
                raise NotImplementedError(f"unsupported push type {t}")

            yield (pc + 1, state.push(value))

        case jvm.NewArray(type=t, dim=1) if (isinstance(t, jvm.Int)
                or issubclass(domain, ListDomain) and isinstance(t, jvm.Char)):
            [size],after = state.pop(1)
            if True in size.compare(zero, jvm.CmpOpr.Lt):
                yield "negative array size"
            if True in size.compare(zero, jvm.CmpOpr.Ge):
                reference = non_null_reference(domain, pc)
                length = size.assume(zero, jvm.CmpOpr.Ge)
                if issubclass(domain, ListDomain):
                    summary = ListValue(length.interval, Interval(0, 0))
                    old = dict(after.arrays).get(pc, ListValue.bot())
                    after = after.with_array(pc, old | summary)
                    yield (pc+1, after.push(reference))
                else:
                    yield (pc+1, after.push(reference, length=length))

        case jvm.ArrayStore(type=t) if (isinstance(t, jvm.Int)
                or issubclass(domain, ListDomain) and isinstance(t, jvm.Char)):
            # The stack ends with the array reference, index, and value to write.
            index_origin = state.origins[-2]
            [reference, index, value], after = state.pop(3)
            if reference.is_bottom() or index.is_bottom() or value.is_bottom():
                return
            if True in reference.compare(zero, jvm.CmpOpr.Eq):
                yield "null pointer"
            if True in reference.compare(zero, jvm.CmpOpr.Gt):
                may_fail, may_succeed = state.check_bounds(-3, index, zero)
                if may_fail:
                    if findings is not None:
                        length = state.array_length(-3)
                        if isinstance(reference, ListDomain) and reference.references:
                            length = state.array_summary(reference.references).length
                        _, index_state = state.pop(1)
                        transform = index_input_transform(bc, pc, index_state)
                        findings[pc] = ArrayLoadFinding(
                            pc, index, length,
                            input_offset=transform[1] if transform is not None else None,
                            input_multiplier=transform[0] if transform is not None else 1,
                            is_store=True,
                        )
                    yield "out of bounds"
                if may_succeed:
                    after, index = after.refine_access_index(reference, index, index_origin)
                    if after is None:
                        return
                    if issubclass(domain, ListDomain):
                        element = value.interval
                        if isinstance(t, jvm.Char) and not element <= Interval(0, 65535):
                            element = Interval(0, 65535)
                        after = after.write_array(reference.references, index.interval, element)
                    yield (pc+1,after)

        case jvm.ArrayLength():
            length = state.array_length(-1)
            [reference], after = state.pop(1)
            if True in reference.compare(zero, jvm.CmpOpr.Eq):
                yield "null pointer"
            if True in reference.compare(zero, jvm.CmpOpr.Gt):
                if length is None:
                    length = domain.from_sign("0+")
                yield (pc+1, after.push(length))

        case jvm.ArrayLoad(type=jvm.Int() | jvm.Char()):
            # Before the pop, the array reference is just below the index.
            index_origin = state.origins[-1]
            [reference, index], after = state.pop(2)
            if reference.is_bottom() or index.is_bottom():
                return
            if True in reference.compare(zero, jvm.CmpOpr.Eq):
                yield "null pointer"
            if True in reference.compare(zero, jvm.CmpOpr.Gt):
                may_fail, may_succeed = state.check_bounds(-2, index, zero)
                if may_fail:
                    '''This findings is where we save our possible problems..'''
                    if findings is not None:
                        length = state.array_length(-2)
                        if isinstance(reference, ListDomain) and reference.references:
                            length = state.array_summary(reference.references).length
                        transform = index_input_transform(bc, pc, state)
                        findings[pc] = ArrayLoadFinding(
                            pc, index, length,
                            input_offset=transform[1] if transform is not None else None,
                            input_multiplier=transform[0] if transform is not None else 1,
                        )
                    yield "out of bounds"
                if may_succeed:
                    after, index = after.refine_access_index(reference, index, index_origin)
                    if after is None:
                        return
                    value = domain.top()
                    if issubclass(domain, ListDomain):
                        summary = after.array_summary(reference.references)
                        value = domain.from_interval(summary.load(index.interval))
                    yield(pc+1,after.push(value))
        case jvm.Incr(index=i, amount=amount):
            value = state.load(i)
            increment = domain.abstract([StackInt(amount)])
            result, errors = value.arithmetic(increment, jvm.BinaryOpr.Add)
            for error in errors:
                yield error
            if not result.is_bottom():
                yield (pc+1, state.store(i,result))

        case jvm.Dup(words=1):
            value = state.stack[-1]
            yield (pc+1, state.push(value, state.origins[-1], state.stack_lengths[-1]))
        
        case jvm.Return(type=None):
            yield "ok"

        case jvm.Return(type=t):
            # Hack -- we assume that we always return.
            yield "ok"

        case jvm.New(classname=jvm.ClassName("java.lang.AssertionError")):
            # Hack -- if we create an assertion error, we probably also throw it.
            yield "assertion error"

        case jvm.Store(index=i):
            length = state.stack_lengths[-1]
            [value], after = state.pop(1)
            yield (pc+1, after.store(i,value,length))

        case jvm.InvokeStatic(method=method):
            nargs = len(method.extension.params)

            if nargs:
                args, after = state.pop(nargs)
            else:
                args, after = (), state

            callee = bc.getmethod(method)
            locals_ = [domain.bot()] * callee.max_locals
            lengths_ = [None] * callee.max_locals

            for i, arg in enumerate(args):
                locals_[i] = arg
                lengths_[i] = state.stack_lengths[-nargs + i]

            yield (
                PC(method, 0),
                State(tuple(locals_), (), local_lengths=tuple(lengths_), arrays=state.arrays)
            )

            if after.arrays:
                after = after.havoc_arrays()
            return_type = str(method).split(")")[-1]

            if return_type == "I":
                yield (pc + 1, after.push(domain.top()))
            elif return_type == "V":
                yield (pc + 1, after)
                
        case jvm.Cast():
            [value], after = state.pop(1)
            yield (pc + 1, after.push(value))

        case jvm.InvokeVirtual(method=method):
            nargs = len(method.extension.params)

            values, after = state.pop(nargs + 1)
            receiver = values[0]
            if after.arrays:
                after = after.havoc_arrays()

            if True in receiver.compare(zero, jvm.CmpOpr.Eq):
                yield "null pointer"

            if True in receiver.compare(zero, jvm.CmpOpr.Gt):
                return_type = str(method).split(")")[-1]

                if return_type == "Z":
                    yield (pc + 1, after.push(domain.from_sign("0+")))
                elif return_type == "I":
                    yield (pc + 1, after.push(domain.top()))
                elif return_type == "V":
                    yield (pc + 1, after)
                else:
                    yield (pc + 1, after.push(domain.from_sign("0+")))
            
        case _:
            raise NotImplementedError(f"Unsupported instruction {opr}")


def initialstate(
    bc: jpamb.Bytecode,
    methodid: jvm.AbsMethodID,
    inputs: jpamb.Input | None,
    domain: type[chooseDomain] = SignInterval,
    array_lengths: dict[int, int] | None = None,
) -> dict[PC, State]:
    """Use {0: 5} to give the first array length five; other inputs stay unknown."""
    method = bc.getmethod(methodid)
    locals = [domain.bot()] * method.max_locals
    arrays = {}
    lengths = [None] * method.max_locals

    if array_lengths and inputs is not None:
        raise ValueError("Choose known array lengths or concrete inputs, not both.")

    if inputs is None:
        for i, p in enumerate(methodid.extension.params):
            locals[i] = domain.top()
        # Set the array lengths we were given. Leave the integer input unknown.
        for index, size in (array_lengths or {}).items():
            params = methodid.extension.params
            if (type(index) is not int or not 0 <= index < len(params)
                    or not isinstance(params[index], jvm.Array)):
                raise ValueError("Choose an array parameter, such as 0 for the first array.")
            if type(size) is not int or size < 0:
                raise ValueError("An array length must be a whole number, zero or greater.")
            site = -(index + 1)
            locals[index] = non_null_reference(domain, site)
            if issubclass(domain, ListDomain):
                arrays[site] = ListValue(Interval(size, size), Interval.top())
            else:
                lengths[index] = domain.abstract([StackInt(size)])
    else:
        for i, x in enumerate(inputs.values):
            match x:
                case jpamb.case.Boolean(value=value):
                    locals[i] = domain.abstract([StackInt(int(value))])
                case jpamb.case.Int(value=value):
                    locals[i] = domain.abstract([StackInt(int(value))])
                case jpamb.case.Array(values=values):
                    site = -(i + 1)  # Distinct from bytecode allocation sites.
                    locals[i] = non_null_reference(domain, site)
                    if issubclass(domain, ListDomain):
                        items = (StackInt(ord(v) if isinstance(v, str) else v) for v in values)
                        arrays[site] = ListValue.abstract([items])
                    else:
                        lengths[i] = domain.abstract([StackInt(len(values))])
                case jpamb.case.String():
                    locals[i] = non_null_reference(domain)

                case _:
                    raise NotImplementedError(f"Unsupported value {x!r}")

    state = State(tuple(locals), (), local_lengths=tuple(lengths), arrays=tuple(arrays.items()))
    return {PC(methodid, 0): state}


@dataclass
class AbstractInterpreter:
    bc: jpamb.Bytecode
    worklist: deque[PC]
    states: dict[PC, State]
    domain: type[chooseDomain] = SignInterval
    findings: dict[PC, ArrayLoadFinding] = field(default_factory=dict)
    boundary_results: dict[PC, list[BoundaryTestResult]] = field(default_factory=dict)
    #abstraction: abstraction
    @staticmethod
    def initial(bc: jpamb.Bytecode, methodid: jvm.AbsMethodID, inputs, domain=SignInterval,
                array_lengths=None):
        states = initialstate(bc, methodid, inputs, domain, array_lengths=array_lengths)
        worklist = deque(states.keys())

        return AbstractInterpreter(bc, worklist, states, domain)

    def step(self) -> tuple[PC, set[str]]:
        pc = self.worklist.popleft()

        print(f"Stepping {pc}:\n > {self.bc[pc]}", file=sys.stderr)

        finals = set()

        for res in manystep(self.bc, pc, self.states[pc], self.domain, self.findings):
            if isinstance(res, str):
                finals.add(res)
            else:
                pc_, st = res

                before = self.states.get(pc_, None)
                if before is None:
                    after = st
                else:
                    joined = before | st
                    is_back_edge = (
                        pc_.method == pc.method
                        and pc_.offset <= pc.offset
                    )
                    after = before.widen(joined) if is_back_edge else joined
                if before is None or after != before:
                    self.states[pc_] = after
                    self.worklist.append(pc_)

        return pc, finals


def interpret():
    """The static analysis"""
    domain = selected_domain()
    methodid, input, steps = jpamb.getcase(
        "static",
        "1.0",
        "super duper cool gruppen",
        ["static", "python", domain.__name__],
        for_science=True,
    )
    suite, eff = jpamb.setup()
    bc = jpamb.Bytecode(suite, eff, {})

    ai = AbstractInterpreter.initial(bc, methodid, input, domain)

    x = jpamb.emit_init(ai.states)

    found_final = False

    while steps > 0 and ai.worklist:
        pc, final = ai.step()

        for f in final:
            found_final = True
            jpamb.emit_step(x, pc, f, depth=1)
            steps -= 1
            if steps == 0:
                return

        x = jpamb.emit_step(x, pc, ai.states, depth=1)
        steps -= 1

    if not found_final and steps > 0:
        jpamb.emit_step(x, pc, "*", depth=1)


def analyse():
    """The static analysis"""

    parser = argparse.ArgumentParser(description="Analyse a method and test supported array bounds findings.")
    parser.add_argument("method", help="JPAMB method ID, or info")
    parser.add_argument("--no-boundary-tests", action="store_true",
                        help="Use static predictions without concrete boundary tests.")
    parser.add_argument("--array-length", type=int,
                        help="Use a non-null int array of this length for an (int[], int) method.")
    arguments = parser.parse_args()
    if arguments.array_length is not None and arguments.array_length < 0:
        parser.error("Array length must be zero or greater.")
    # The existing JPAMB helper expects just the method ID (or info).
    sys.argv[1:] = [arguments.method]
    domain = selected_domain()

    methodid = jpamb.getmethodid(
        "static",
        "1.0",
        "super duper cool gruppen",
        ["static", "python", domain.__name__],
        for_science=True,
    )

    suite, eff = jpamb.setup()
    bc = jpamb.Bytecode(suite, eff, {})

    array_lengths = None
    if arguments.array_length is not None:
        if (integer_input_slot(methodid) != 1
                or "static" not in suite.findmethod(methodid, eff=eff)["access"]):
            parser.error("--array-length requires a static method taking (int[], int).")
        array_lengths = {0: arguments.array_length}
        print(f"Analysis scenario: non-null int[{arguments.array_length}]; integer input unknown", file=sys.stderr)
    ai = AbstractInterpreter.initial(bc, methodid, None, domain, array_lengths=array_lengths)

    final = set()

    while ai.worklist:
        _pc, finals = ai.step()
        final |= finals

    confirmed_bounds_error = False
    '''This is for printing errors we find.'''
    for finding in ai.findings.values():
        length = finding.array_length
        operation = "write" if finding.is_store else "read"
        print(
            f"Possible array-{operation} bounds error at {finding.pc}: "
            f"index={finding.index}, "
            f"array length={length if length is not None else 'unknown'}",
            file=sys.stderr,
        )
        print(
            "Cause: the index may be negative or greater than or equal to the array length.",
            file=sys.stderr,
        )
        print(
            "Suggested correction: check that 0 <= index < array.length before "
            f"{'writing' if finding.is_store else 'reading'}.",
            file=sys.stderr,
        )
        candidates = boundary_inputs(finding)
        if finding.input_offset is None:
            print(
                "Boundary tests unavailable: the input shape or index expression is not supported.",
                file=sys.stderr,
            )
        elif finding.input_multiplier == 0:
            print(
                "Boundary tests unavailable: multiplying by zero makes the index constant.",
                file=sys.stderr,
            )
        elif not candidates:
            print(
                "Boundary tests unavailable: the array length is not a known supported constant.",
                file=sys.stderr,
            )
        else:
            print(
                f"Candidate boundary inputs: {candidates}",
                file=sys.stderr,
            )
            scenario_length = arguments.array_length if finding.pc.method == methodid else None
            results = ([] if arguments.no_boundary_tests else
                       run_boundary_tests(bc, finding, array_length=scenario_length))
            ai.boundary_results[finding.pc] = results
            # A callee tested alone does not confirm an outcome for its caller.
            if finding.pc.method == methodid:
                confirmed_bounds_error |= any(r.confirmed_bounds_error for r in results)
            if arguments.no_boundary_tests:
                print("Boundary tests disabled.", file=sys.stderr)
            elif not results:
                print(
                    "Boundary tests unavailable: concrete array input requires --array-length "
                    "for the entry method.",
                    file=sys.stderr,
                )
            for result in results:
                print(
                    f"Boundary test input={result.input_value}: "
                    f"arguments={result.arguments.encode()}; "
                    f"outcome={result.outcome}; steps={result.steps}; "
                    f"reached access={result.reached_access}; "
                    f"confirmed bounds error={result.confirmed_bounds_error}",
                    file=sys.stderr,
                )

    if not final and not ai.worklist:
        final.add("*")

    for f in jpamb.QUERIES:
        if f == "out of bounds" and confirmed_bounds_error:
            print(f"{f};confirmed")
        elif f not in final:
            print(f"{f};no")
        else:
            print(f"{f};maybe")
