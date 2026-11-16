import os
import sys
from collections import deque
from collections.abc import Iterable
from dataclasses import dataclass, field

from abstractions import (
    Interval,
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
    domains = {"sign": SignSet, "interval": Interval, "combined": SignInterval}
    if name not in domains:
        raise ValueError("JPAMB_DOMAIN must be sign, interval, or combined")
    return domains[name]


@dataclass(frozen=True)
class State(sexpr.AsSExpr):
    locals: tuple[chooseDomain, ...]
    stack: tuple[chooseDomain, ...]
    origins: tuple[int | None, ...] = field(default=(), repr=False)

    def __post_init__(self):
        assert isinstance(self.locals, tuple)
        assert isinstance(self.stack, tuple)
        if not self.origins:
            object.__setattr__(self, "origins", (None,) * len(self.stack))
        assert len(self.origins) == len(self.stack)

    def __sexpr__(self):
        # Origins are internal metadata; keep the existing locals/stack trace format.
        return [
            sexpr.item("state"),
            sexpr.option("locals", sexpr.sexpr(self.locals)),
            sexpr.option("stack", sexpr.sexpr(self.stack)),
        ]

    def __str__(self):
        return f"{', '.join(map(str, self.locals))}/{':'.join(map(str, self.stack))}"

    def __or__(self, other):
        assert isinstance(other, State), f"Expected State but got {other!r}"
        assert len(self.stack) == len(other.stack), "Stacks should be equal lenght"
        assert len(self.locals) == len(other.locals), "Locals should be equal lenght"

        return State(
            tuple(s1 | s2 for s1, s2 in zip(self.locals, other.locals)),
            tuple(s1 | s2 for s1, s2 in zip(self.stack, other.stack)),
            tuple(a if a == b else None for a, b in zip(self.origins, other.origins)),
        )

    def push(self, value: chooseDomain, origin: int | None = None):
        assert isinstance(value, chooseDomain), f"Expected abstract value but got {value}"
        return State(self.locals, self.stack + (value,), self.origins + (origin,))

    def pop(self, number=1):
        return self.stack[-number:], State(
            self.locals, self.stack[:-number], self.origins[:-number]
        )

    def load(self, index):
        return self.locals[index]

    def store(self, index, value):
        return State(
            tuple(self.locals[:index]) + (value,) + tuple(self.locals[index + 1 :]),
            self.stack,
            # A stack copy of the OLD local must not refine its NEW value.
            tuple(None if origin == index else origin for origin in self.origins),
        )

    def refine_local(self, index: int, value: chooseDomain):
        value = self.locals[index] & value
        if value.is_bottom():
            return None
        return State(
            self.locals[:index] + (value,) + self.locals[index + 1:],
            tuple(
                current & value if origin == index else current
                for current, origin in zip(self.stack, self.origins)
            ),
            self.origins,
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

def manystep(
    bc: jpamb.Bytecode,
    pc: PC,
    state: State,
    domain: type[chooseDomain] = SignInterval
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
            yield (pc + 1, state.push(va, i))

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
                value = domain.from_sign("0" if v == 0 else "+")

            else:
                raise NotImplementedError(f"unsupported push type {t}")

            yield (pc + 1, state.push(value))

        case jvm.NewArray(type=jvm.Int(), dim=1):
            [size],after = state.pop(1)
            if True in size.compare(zero, jvm.CmpOpr.Lt):
                yield "negative array size"
            if True in size.compare(zero, jvm.CmpOpr.Ge):
                reference = domain.from_sign("+")
                yield (pc+1, after.push(reference))

        case jvm.ArrayStore(type=jvm.Int()):
            [reference, index, value], after = state.pop(3)
            if reference.is_bottom() or index.is_bottom() or value.is_bottom():
                return
            if True in reference.compare(zero, jvm.CmpOpr.Eq):
                yield "null pointer"
            if True in reference.compare(zero, jvm.CmpOpr.Gt):
                yield "out of bounds"
                if True in index.compare(zero, jvm.CmpOpr.Ge):
                    yield (pc+1,after)

        case jvm.ArrayLength():
            [reference], after = state.pop(1)
            if True in reference.compare(zero, jvm.CmpOpr.Eq):
                yield "null pointer"
            if True in reference.compare(zero, jvm.CmpOpr.Gt):
                length = domain.from_sign("0+")
                yield (pc+1, after.push(length))

        case jvm.ArrayLoad(type=jvm.Int() | jvm.Char()):
            [reference, index], after = state.pop(2)
            if reference.is_bottom() or index.is_bottom():
                return
            if True in reference.compare(zero, jvm.CmpOpr.Eq):
                yield "null pointer"
            if True in reference.compare(zero, jvm.CmpOpr.Gt):
                yield "out of bounds"
                if True in index.compare(zero, jvm.CmpOpr.Ge):
                    yield(pc+1,after.push(domain.top()))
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
            yield (pc+1, state.push(value, state.origins[-1]))
        
        case jvm.Return(type=None):
            yield "ok"

        case jvm.Return(type=t):
            # Hack -- we assume that we always return.
            yield "ok"

        case jvm.New(classname=jvm.ClassName("java.lang.AssertionError")):
            # Hack -- if we create an assertion error, we probably also throw it.
            yield "assertion error"

        case jvm.Store(index=i):
            [value], after = state.pop(1)
            yield (pc+1, after.store(i,value))

        case jvm.InvokeStatic(method=method):
            nargs = len(method.extension.params)

            if nargs:
                args, after = state.pop(nargs)
            else:
                args, after = (), state

            callee = bc.getmethod(method)
            locals_ = [domain.bot()] * callee.max_locals

            for i, arg in enumerate(args):
                locals_[i] = arg

            yield (
                PC(method, 0),
                State(tuple(locals_), ())
            )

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
    domain: type[chooseDomain] = SignInterval
) -> dict[PC, State]:
    method = bc.getmethod(methodid)
    locals = [domain.bot()] * method.max_locals

    if inputs is None:
        for i, p in enumerate(methodid.extension.params):
            locals[i] = domain.top()
    else:
        for i, x in enumerate(inputs.values):
            match x:
                case jpamb.case.Boolean(value=value):
                    locals[i] = domain.abstract([StackInt(int(value))])
                case jpamb.case.Int(value=value):
                    locals[i] = domain.abstract([StackInt(int(value))])
                case jpamb.case.Array():
                    locals[i] = domain.from_sign("+")
                case jpamb.case.String():
                    locals[i] = domain.from_sign("+")

                case _:
                    raise NotImplementedError(f"Unsupported value {x!r}")

    state = State(tuple(locals), ())
    return {PC(methodid, 0): state}


@dataclass
class AbstractInterpreter:
    bc: jpamb.Bytecode
    worklist: deque[PC]
    states: dict[PC, State]
    domain: type[chooseDomain] = SignInterval
    #abstraction: abstraction
    @staticmethod
    def initial(bc: jpamb.Bytecode, methodid: jvm.AbsMethodID, inputs, domain=SignInterval):
        states = initialstate(bc, methodid, inputs, domain)
        worklist = deque(states.keys())

        return AbstractInterpreter(bc, worklist, states, domain)

    def step(self) -> tuple[PC, set[str]]:
        pc = self.worklist.popleft()

        print(f"Stepping {pc}:\n > {self.bc[pc]}", file=sys.stderr)

        finals = set()

        for res in manystep(self.bc, pc, self.states[pc], self.domain):
            if isinstance(res, str):
                finals.add(res)
            else:
                pc_, st = res

                before = self.states.get(pc_, None)
                if before is None:
                    after = st
                else:
                    after = before | st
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

        x = jpamb.emit_step(x, pc, ai.states, depth=1)
        steps -= 1

    if not found_final:
        jpamb.emit_step(x, pc, "*", depth=1)


def analyse():
    """The static analysis"""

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

    steps = 300

    ai = AbstractInterpreter.initial(bc, methodid, None, domain) #signset/interval

    final = set()

    while steps > 0 and ai.worklist:
        _pc, finals = ai.step()
        final |= finals
        steps -= 1

    if not final and not ai.worklist:
        final.add("*")

    for f in jpamb.QUERIES:
        if f not in final:
            print(f"{f};no")
        else:
            print(f"{f};maybe")
