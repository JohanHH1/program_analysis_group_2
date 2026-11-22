"""Check boundary candidate coverage for small array lengths and multipliers."""

from abstractions import Interval, SignInterval
from static import ArrayLoadFinding, boundary_inputs

import jpamb
from jvm.state import PC

method = jpamb.parse_methodid("jpamb.cases.Arrays.getElementAtDoubledIndex:(I)I")
for length in range(1, 21):
    for multiplier in range(-10, 11):
        if multiplier == 0:
            continue
        finding = ArrayLoadFinding(
            PC(method, 21),
            SignInterval.top(),
            Interval(length, length),
            input_offset=0,
            input_multiplier=multiplier,
        )
        candidates = boundary_inputs(finding)
        indices = [value * multiplier for value in candidates]
        assert all(-(1 << 31) <= index < (1 << 31) for index in indices)
        assert any(0 <= index < length for index in indices), (
            length,
            multiplier,
            candidates,
        )
        assert any(index < 0 for index in indices), (length, multiplier, candidates)
        assert any(index >= length for index in indices), (
            length,
            multiplier,
            candidates,
        )
print(
    "400 length/multiplier combinations: valid, below-bound and above-bound candidates all present."
)
