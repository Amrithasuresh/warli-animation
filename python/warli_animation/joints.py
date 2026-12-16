"""Planar forward kinematics; positive angles rotate +X toward +Z."""
from math import cos, sin, radians, isfinite


def rotate(point, degrees):
    """Rotate an X/Z vector counterclockwise in the mathematical plane."""
    x,z = point
    if not all(isfinite(v) for v in (x,z,degrees)):
        raise ValueError("coordinates and angle must be finite")
    a = radians(degrees)
    return x*cos(a)-z*sin(a), x*sin(a)+z*cos(a)


def chain_endpoint(origin, offsets, angles):
    """Accumulate local rotations and segment offsets in a planar chain."""
    if len(offsets) != len(angles):
        raise ValueError("one angle per segment required")
    x,z = origin
    total = 0
    for offset, angle in zip(offsets,angles):
        total += angle
        dx,dz = rotate(offset,total)
        x,z = x+dx,z+dz
    return x,z


def create_joint(name, offset, *, collection, parent=None):
    """An Empty whose location is relative to its parent."""
    import bpy
    joint = bpy.data.objects.new(name,None)
    collection.objects.link(joint)
    joint.parent = parent
    joint.location = (offset[0],0,offset[1])
    joint.rotation_mode = "XYZ"
    joint.empty_display_size = .06
    return joint


def set_joint_angle(joint, degrees):
    """Convert mathematical X/Z rotation to Blender's negative Y rotation."""
    if not isfinite(degrees):
        raise ValueError("angle must be finite")
    joint.rotation_euler.y = -radians(degrees)


def key_joint(joint, frame, degrees):
    set_joint_angle(joint,degrees)
    joint.keyframe_insert(data_path="rotation_euler",index=1,frame=frame)
