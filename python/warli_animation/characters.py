"""Reusable articulated Warli-inspired humans; no armature required."""
from dataclasses import dataclass
from math import isfinite
from .joints import create_joint, set_joint_angle, key_joint

# Normalized proportions: sole at 0, top of hair at 1.
JOINTS = {
    "waist": ("root",(0,.46)),
    "neck": ("waist",(0,.25)),
    "head": ("neck",(0,.12)),
    "shoulder_L": ("waist",(-.13,.21)),
    "shoulder_R": ("waist",(.13,.21)),
    "elbow_L": ("shoulder_L",(-.035,-.16)),
    "elbow_R": ("shoulder_R",(.035,-.16)),
    "wrist_L": ("elbow_L",(0,-.14)),
    "wrist_R": ("elbow_R",(0,-.14)),
    "hip_L": ("waist",(-.065,-.20)),
    "hip_R": ("waist",(.065,-.20)),
    "knee_L": ("hip_L",(-.015,-.13)),
    "knee_R": ("hip_R",(.015,-.13)),
    "ankle_L": ("knee_L",(0,-.115)),
    "ankle_R": ("knee_R",(0,-.115)),
}


@dataclass
class Character:
    collection: object
    root: object
    joints: dict


def create_character(name="C01", *, parent, origin=(0,0), height=1.4, style="boy"):
    """Build a human with shared local joints; height is in scene units."""
    if style not in ("boy", "elder"):
        raise ValueError("unknown character style")
    if not isfinite(height) or height <= 0:
        raise ValueError("height must be finite and positive")
    from .blender_assets import group, create_circle, create_triangle, create_line
    col = group(name,parent)
    root = create_joint(name+".root",origin,collection=col)
    root.scale = (height,)*3
    joints = {"root":root}
    for label,(ancestor,offset) in JOINTS.items():
        joints[label] = create_joint(name+"."+label,offset,collection=col,parent=joints[ancestor])

    def attach(obj,label):
        # Mesh vertices already use the joint's local coordinates.
        obj.parent = joints[label]
        return obj

    def stroke(label,a,b,width=.018):
        return attach(create_line(name+"."+label+".stroke",a,b,width,collection=col),label)

    skirt = .17 if style == "elder" else .12
    for a,b,c in [((0,0),(-.145,.22),(.145,.22)),
                  ((0,0),(-skirt,-.20),(skirt,-.20))]:
        attach(create_triangle(name+".torso",a,b,c,collection=col),"waist")
    stroke("neck",(0,0),(0,.12))
    attach(create_circle(name+".head.disk",(0,0),.085,collection=col),"head")
    if style == "elder":
        attach(create_circle(name+".head.bun",(-.074,.095),.055,collection=col),"head")
    else:
        for x in (-.035,0,.035):
            stroke("head",(x,.075),(x,.15),.012)
    for label,(ancestor,offset) in JOINTS.items():
        if label.startswith(("elbow","wrist","knee","ankle")):
            stroke(ancestor,(0,0),offset)
    for side,sign in (("L",-1),("R",1)):
        attach(create_circle(name+".hand."+side,(0,0),.018,collection=col),"wrist_"+side)
        stroke("ankle_"+side,(0,0),(.055*sign,0),.03)
    return Character(col,root,joints)


def create_elder(*, parent, origin=(0,0), height=1.8):
    """C02: same joint topology, wider lower triangle and large hair bun."""
    return create_character("C02", parent=parent, origin=origin, height=height, style="elder")


def set_pose(character, angles):
    """Set specified local joint angles in degrees; others remain unchanged."""
    for name,angle in angles.items():
        if name == "root" or name not in character.joints:
            raise ValueError("unknown or non-pose joint: "+name)
        if not isfinite(angle):
            raise ValueError("angle must be finite")
    for name,angle in angles.items():
        set_joint_angle(character.joints[name],angle)


def animate_wave(character):
    """Four-second right-screen arm wave, frames 1–96 at 24 fps."""
    shoulder = character.joints["shoulder_R"]
    elbow = character.joints["elbow_R"]
    for frame,a,b in [(1,0,0),(24,65,80),(36,65,45),(48,65,100),
                      (60,65,45),(72,65,80),(96,0,0)]:
        key_joint(shoulder,frame,a)
        key_joint(elbow,frame,b)
    for joint in (shoulder,elbow):
        for curve in joint.animation_data.action.fcurves:
            for key in curve.keyframe_points:
                key.interpolation = "BEZIER"
                key.handle_left_type = key.handle_right_type = "AUTO_CLAMPED"
