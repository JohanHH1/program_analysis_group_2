"""Checks for random integer-array arguments."""

import random

import dynamic

import jpamb
import jvm


def test_random_integer_array_arguments_are_valid_and_reproducible():
    method = jpamb.parse_methodid("jpamb.cases.Arrays.getElement:([II)I")
    first = [dynamic.fuzz_input(random.Random(seed), method) for seed in range(20)]
    repeated = [dynamic.fuzz_input(random.Random(seed), method) for seed in range(20)]

    assert first == repeated
    for inputs in first:
        array, index = inputs.values
        assert inputs.parameter_types() == method.extension.params
        assert isinstance(array, jpamb.case.Array) and isinstance(
            array.contains, jvm.Int
        )
        assert 0 <= len(array.values) <= 10
        assert all(-(1 << 31) <= value < (1 << 31) for value in array.values)
        assert isinstance(index, jpamb.case.Int)
        assert -(1 << 31) <= index.value < (1 << 31)


def test_random_integer_array_arguments_execute_on_get_element():
    method = jpamb.parse_methodid("jpamb.cases.Arrays.getElement:([II)I")
    suite, effect = jpamb.setup()
    bc = jpamb.Bytecode(suite, effect, {})
    for seed in range(10):
        inputs = dynamic.fuzz_input(random.Random(seed), method)
        state = dynamic.initial(bc, method, inputs)
        for _ in range(100):
            _, state = dynamic.step(bc, state)
            if isinstance(state, str):
                break
        assert state in {"ok", "out of bounds"}


def test_random_integer_upper_bound_fits_java_int():
    class UpperBoundRandom:
        def randint(self, lower, upper):
            return upper

    method = jpamb.parse_methodid("jpamb.cases.Arrays.getElement:([II)I")
    array, index = dynamic.fuzz_input(UpperBoundRandom(), method).values
    assert all(value == (1 << 31) - 1 for value in array.values)
    assert index.value == (1 << 31) - 1
