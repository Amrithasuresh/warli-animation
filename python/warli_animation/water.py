"""Deterministic, renderer-independent water droplets in the X/Z plane."""
from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class Droplet:
    """A finite falling trajectory, in normalized body-height units."""
    birth: float
    duration: float
    start: tuple
    end: tuple

    def __post_init__(self):
        if (len(self.start) != 2 or len(self.end) != 2 or
                not all(isfinite(v) for v in (self.birth, self.duration, *self.start, *self.end))
                or self.birth < 0 or self.duration <= 0 or self.start[1] <= self.end[1]):
            raise ValueError("invalid falling droplet")

    @property
    def impact(self):
        return self.birth + self.duration

    def position(self, t):
        """Return None outside [birth, impact); otherwise a falling point."""
        if not isfinite(t):
            raise ValueError("finite time required")
        if not self.birth <= t < self.impact:
            return None
        u = (t - self.birth) / self.duration
        x, z = self.start
        ex, ez = self.end
        return x + (ex - x) * u, z + (ez - z) * u * u


def emit_droplets(spout_at, target, *, start, count, interval, fall_time):
    """Emit a finite, regularly spaced series from a moving spout."""
    if (type(count) is not int or count < 1 or
            not all(isfinite(v) and v > 0 for v in (interval, fall_time))
            or not isfinite(start) or start < 0):
        raise ValueError("invalid emission schedule")
    return tuple(Droplet(start + i * interval, fall_time,
                         tuple(spout_at(start + i * interval)), tuple(target))
                 for i in range(count))


def wet_fraction(t, droplets):
    """Fraction of droplets that have reached their destination."""
    if not isfinite(t) or not droplets:
        raise ValueError("finite time and at least one droplet required")
    return sum(t >= drop.impact for drop in droplets) / len(droplets)
