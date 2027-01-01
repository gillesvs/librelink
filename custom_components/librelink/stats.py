"""Glucose statistics computed from five-minute slots, always in mg/dL.

Ranges and targets follow the international consensus on time in range
(Battelino et al., Diabetes Care 2019). The glucose management indicator uses
the formula published by Bergenstal et al., Diabetes Care 2018.
"""

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from math import sqrt

SLOT_SECONDS = 300
SLOTS_PER_DAY = 288
MIN_COVERAGE = 70
RANGE_NAMES = ("very_low", "low", "in_range", "high", "very_high")


def range_index(glucose: float) -> int:
    """Return the consensus range of a value, from very low to very high."""
    if glucose < 54:
        return 0
    if glucose < 70:
        return 1
    if glucose <= 180:
        return 2
    return 3 if glucose <= 250 else 4


@dataclass(frozen=True)
class Summary:
    """Statistics of one period."""

    coverage: float
    mean: float
    cv: float
    minimum: float
    maximum: float
    ranges: tuple[float, ...]

    @property
    def gmi(self) -> float:
        """Estimate the laboratory HbA1c, in percent."""
        return 3.31 + 0.02392 * self.mean

    @property
    def reliable(self) -> bool:
        """Tell whether enough of the period was measured to interpret it."""
        return self.coverage >= MIN_COVERAGE

    def as_dict(self) -> dict:
        """Return a JSON representation for the cards."""
        return {
            "coverage": round(self.coverage, 1),
            "mean": round(self.mean, 1),
            "cv": round(self.cv, 1),
            "gmi": round(self.gmi, 2),
            "min": round(self.minimum),
            "max": round(self.maximum),
            "ranges": [round(share, 2) for share in self.ranges],
            "reliable": self.reliable,
        }


def summarize(slots: Mapping[int, int], end: int, count: int) -> Summary | None:
    """Summarize `count` slots ending with slot `end`."""
    values = [
        value
        for slot in range(end - count + 1, end + 1)
        if (value := slots.get(slot)) is not None
    ]
    if not values:
        return None
    size = len(values)
    mean = sum(values) / size
    deviation = sqrt(sum((value - mean) ** 2 for value in values) / size)
    counts = [0] * len(RANGE_NAMES)
    for value in values:
        counts[range_index(value)] += 1
    return Summary(
        coverage=100 * size / count,
        mean=mean,
        cv=100 * deviation / mean,
        minimum=min(values),
        maximum=max(values),
        ranges=tuple(100 * number / size for number in counts),
    )


def profile(
    slots: Mapping[int, int],
    end: int,
    days: int,
    quantiles: tuple[float, ...],
    local_minute: Callable[[int], int],
) -> list[list[float | None]]:
    """Return quantiles for each half hour of the local day."""
    bins: list[list[int]] = [[] for _ in range(48)]
    for slot in range(end - days * SLOTS_PER_DAY + 1, end + 1):
        if (value := slots.get(slot)) is not None:
            bins[local_minute(slot) // 30].append(value)
    for values in bins:
        values.sort()
    return [[quantile(values, share) for values in bins] for share in quantiles]


def quantile(values: list[int], share: float) -> float | None:
    """Interpolate a quantile of sorted values."""
    if not values:
        return None
    position = share * (len(values) - 1)
    lower = int(position)
    upper = min(lower + 1, len(values) - 1)
    return round(
        values[lower] + (values[upper] - values[lower]) * (position - lower), 1
    )
