"""Independent environmental motion for Blender 4.0.2."""
from math import sin, tau, isfinite


def flight_offset(t: float, distance: float, amplitude: float = .12,
                  cycles: float = 3, phase: float = 0) -> tuple[float, float]:
    """Horizontal displacement and gentle vertical bob, relative to start."""
    if not all(isfinite(v) for v in (t, distance, amplitude, cycles, phase)):
        raise ValueError("parameters must be finite")
    if not 0 <= t <= 1 or amplitude < 0 or cycles < 0:
        raise ValueError("invalid flight parameters")
    return distance*t, amplitude*(sin(tau*cycles*t+phase)-sin(phase))


def asset_root(collection):
    """Parent an unparented static asset to an empty at the world origin."""
    import bpy
    objects = list(collection.all_objects)
    if not objects or any(obj.parent or obj.animation_data for obj in objects):
        raise ValueError("expected a fresh static asset")
    root = bpy.data.objects.new(collection.name + ".Motion", None)
    collection.objects.link(root)
    for obj in objects:
        world = obj.matrix_world.copy()
        obj.parent = root
        obj.matrix_world = world
    return root


def _linear_keys(root, samples):
    for frame, location in samples:
        root.location = location
        root.keyframe_insert(data_path="location", frame=frame)
    for curve in root.animation_data.action.fcurves:
        for key in curve.keyframe_points:
            key.interpolation = "LINEAR"


def animate_sun(collection, *, first=1, last=144, rise=1.5):
    """Move all sun components together, from below their authored position."""
    if last <= first or not isfinite(rise) or rise <= 0:
        raise ValueError("invalid sunrise")
    root = asset_root(collection)
    _linear_keys(root, [(first,(0,0,-rise)), (last,(0,0,0))])
    return root


def animate_bird(collection, *, first=1, last=144, distance=2,
                 amplitude=.12, cycles=3, phase=0):
    """Sample a sinusoidal flight path at every frame."""
    if last <= first:
        raise ValueError("invalid frame range")
    samples = []
    for frame in range(first,last+1):
        x,z = flight_offset((frame-first)/(last-first),distance,amplitude,cycles,phase)
        samples.append((frame,(x,0,z)))
    root = asset_root(collection)
    _linear_keys(root,samples)
    return root
