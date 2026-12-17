"""Orthographic camera helpers; pure timing functions work without bpy."""
from math import isfinite


def frame_count(seconds: float, fps: int = 24) -> int:
    """Return an exact whole-frame duration; reject fractional frames."""
    if not isinstance(fps, int) or isinstance(fps, bool) or fps <= 0:
        raise ValueError("fps must be a positive integer")
    if not isfinite(seconds) or seconds <= 0:
        raise ValueError("duration must be finite and positive")
    count = seconds * fps
    if not isfinite(count) or count != int(count):
        raise ValueError("duration must correspond to whole frames")
    return int(count)


def linear_position(start: float, end: float, frame: int,
                    first: int, last: int) -> float:
    """Interpolate between inclusive endpoint frames."""
    if last <= first or not first <= frame <= last:
        raise ValueError("invalid frame range")
    return start + (end - start) * (frame - first) / (last - first)


def create_orthographic_camera(scene, *, name="WarliCamera",
                               location=(0, -15, 0), scale=14):
    """Create a camera looking along +Y, with Z up."""
    import bpy
    from mathutils import Vector
    if not isfinite(scale) or scale <= 0:
        raise ValueError("scale must be finite and positive")
    data = bpy.data.cameras.new(name)
    data.type = "ORTHO"
    data.ortho_scale = scale
    camera = bpy.data.objects.new(name, data)
    scene.collection.objects.link(camera)
    camera.location = location
    camera.rotation_euler = Vector((0, 1, 0)).to_track_quat("-Z", "Y").to_euler()
    scene.camera = camera
    return camera


def animate_translation(camera, start, end, *, first=1, last=144):
    """Insert linear location keys on a fresh camera (Blender 4.0.2)."""
    if last <= first:
        raise ValueError("last must be greater than first")
    if camera.animation_data and camera.animation_data.action:
        raise ValueError("use a camera without an existing action")
    for frame, location in ((first, start), (last, end)):
        camera.location = location
        camera.keyframe_insert(data_path="location", frame=frame)
    for curve in camera.animation_data.action.fcurves:
        if curve.data_path == "location":
            for key in curve.keyframe_points:
                key.interpolation = "LINEAR"


def horizontal_pan(camera, start_x, end_x, *, first=1, last=144):
    """Translate horizontally without changing camera orientation."""
    _, y, z = camera.location
    animate_translation(camera, (start_x, y, z), (end_x, y, z),
                        first=first, last=last)
