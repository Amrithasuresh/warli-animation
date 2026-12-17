"""Planar hand IK and deterministic prop ownership for C01."""
from dataclasses import dataclass
from math import isfinite
from .characters import JOINTS
from .joints import rotate, chain_endpoint, key_joint
from .locomotion import solve_leg
from .actions import smoothstep

@dataclass(frozen=True)
class Pickup:
    fps: int = 24
    def __post_init__(self):
        if type(self.fps) is not int or self.fps < 12:
            raise ValueError("fps must be integer >= 12")
    @property
    def frames(self):
        return 6*self.fps

SEED = (.38,.025)

def hand_angles(shoulder,target,waist,side="R"):
    """Solve a two-link arm in world X/Z, then convert to local angles."""
    if side not in ("L","R"):
        raise ValueError("invalid side")
    a,b=solve_leg((target[0]-shoulder[0],target[1]-shoulder[1]),
                  JOINTS["elbow_"+side][1],JOINTS["wrist_"+side][1])
    return a-waist,b

def shoulder_position(root,lean):
    x,z=rotate(JOINTS["shoulder_R"][1],lean)
    return root[0]+x,root[1]+.46+z

def pickup_sample(t):
    """Return root, joint angles, seed center and ownership state."""
    if not isfinite(t) or not 0<=t<=6:
        raise ValueError("time outside shot")
    w=smoothstep(t-1) if t<=4 else 1-smoothstep(t-4)
    root=(.12*w,-.055-.175*w)
    lean=-60*w
    angles={"waist":lean,"neck":-8*w,"head":-10*w-12*smoothstep(t-5)}
    for side in ("L","R"):
        hx,hz=rotate(JOINTS["hip_"+side][1],lean)
        a,b=solve_leg((JOINTS["hip_"+side][1][0]-root[0]-hx,
                       .015-root[1]-.46-hz),
                       JOINTS["knee_"+side][1],JOINTS["ankle_"+side][1])
        angles["hip_"+side]=a-lean
        angles["knee_"+side]=b
        angles["ankle_"+side]=-a-b
    angles["shoulder_L"]=15*w
    angles["elbow_L"]=15*w
    shoulder=shoulder_position(root,lean)
    if t<3:
        rest=chain_endpoint(shoulder,[JOINTS["elbow_R"][1],JOINTS["wrist_R"][1]],[lean,0])
        q=smoothstep(t-2)
        target=tuple(a+(b-a)*q for a,b in zip(rest,SEED))
    else:
        grasp=shoulder_position((.12,-.23),-60)
        q=smoothstep(t-3)
        v=smoothstep(t-5)
        offset=(.16+.03*v,-.12+.14*v)
        target=tuple(s+(g-h)*(1-q)+o*q for s,g,h,o in zip(shoulder,SEED,grasp,offset))
    # At the ownership switch use the exact authored ground coordinate.
    if t == 3:
        target = SEED
    angles["shoulder_R"],angles["elbow_R"]=hand_angles(shoulder,target,lean)
    return root,angles,SEED if t<3 else target,"ground" if t<3 else "held"

def attach_prop(prop,joint):
    """Immediate parenting preserving world transform; not a timed switch."""
    import bpy
    bpy.context.view_layer.update()
    world=prop.matrix_world.copy()
    prop.parent=joint
    prop.matrix_world=world

def detach_prop(prop):
    """Immediate release preserving world transform."""
    import bpy
    bpy.context.view_layer.update()
    world=prop.matrix_world.copy()
    prop.parent=None
    prop.matrix_world=world

def animate_pickup(character,prop,config=Pickup(),*,first=1):
    """Bake ownership as world-space prop keys, avoiding animated reparenting."""
    root=character.root
    if prop.parent or prop.animation_data or any(j.animation_data for j in character.joints.values()):
        raise ValueError("use fresh character and unparented prop")
    h=root.scale.x
    if h<=0 or any(abs(v-h)>1e-6 for v in root.scale):
        raise ValueError("uniform positive scale required")
    origin=root.location.copy()
    samples=[pickup_sample(i/config.fps) for i in range(config.frames)]
    for i,((x,z),angles,(px,pz),state) in enumerate(samples):
        frame=first+i
        root.location=(origin.x+h*x,origin.y,origin.z+h*z)
        root.keyframe_insert(data_path="location",frame=frame)
        for name,angle in angles.items():
            key_joint(character.joints[name],frame,angle)
        prop.location=(origin.x+h*px,origin.y-.02,origin.z+h*pz)
        prop.keyframe_insert(data_path="location",frame=frame)
    for obj in [*character.joints.values(),prop]:
        if obj.animation_data and obj.animation_data.action:
            for curve in obj.animation_data.action.fcurves:
                for key in curve.keyframe_points:
                    key.interpolation="LINEAR"
    return first+config.frames-1
