"""Pure X/Z-plane geometry in scene units, independent of Blender."""
from math import cos, sin, tau, isfinite, hypot
from typing import TypeAlias

Point: TypeAlias = tuple[float, float]


def positive(value: float, name: str) -> None:
    if not isfinite(value) or value <= 0:
        raise ValueError(f"{name} must be finite and positive")


def circle(center: Point, radius: float, segments: int = 64) -> list[Point]:
    """Return a counterclockwise polygon without a duplicate endpoint."""
    positive(radius, "radius")
    if not isinstance(segments, int) or segments < 3:
        raise ValueError("segments must be an integer >= 3")
    x, z = center
    return [(x + radius*cos(tau*i/segments),
             z + radius*sin(tau*i/segments)) for i in range(segments)]


def triangle(a: Point, b: Point, c: Point) -> list[Point]:
    """Return three vertices; reject collinear points."""
    area2 = (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])
    if not isfinite(area2) or area2 == 0:
        raise ValueError("triangle must have nonzero finite area")
    return [a, b, c]


def line(a: Point, b: Point, width: float) -> list[Point]:
    """Return a flat rectangular stroke centered on a segment."""
    positive(width, "width")
    dx, dz = b[0]-a[0], b[1]-a[1]
    length = hypot(dx, dz)
    positive(length, "length")
    nx, nz = -dz/length*width/2, dx/length*width/2
    return [(a[0]+nx,a[1]+nz),(a[0]-nx,a[1]-nz),
            (b[0]-nx,b[1]-nz),(b[0]+nx,b[1]+nz)]
