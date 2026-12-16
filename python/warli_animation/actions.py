"""Planar stopping and attention actions; normalized body-height units."""
from dataclasses import dataclass
from math import cos, pi, sin, isfinite
from .characters import JOINTS
from .joints import rotate, key_joint
from .locomotion import Walk, foot_target, solve_leg


@dataclass(frozen=True)
class StopNotice:
    fps: int = 24
    target_x: float = .85

    def __post_init__(self):
        if type(self.fps) is not int or self.fps < 12:
            raise ValueError("fps must be integer >= 12")
        if not isfinite(self.target_x) or abs(self.target_x-.4)<.15:
            raise ValueError("target must be clearly to one side of resting root")

    @property
    def frames(self):
        return 5*self.fps


def smoothstep(u):
    if not isfinite(u):
        raise ValueError("finite progress required")
    u=max(0,min(1,u))
    return u*u*(3-2*u)


def stop_distance(t):
    """Integrate .2 heights/s walking, smooth deceleration 1.5–2.5."""
    if not isfinite(t):
        raise ValueError("finite time required")
    u=max(0,min(1,t-1.5))
    return .2*(min(t,1.5)+u-u**3+.5*u**4)


def stop_foot(t,side):
    """Finish one final swing per foot, then keep both anchors fixed."""
    if side not in ("L","R") or not isfinite(t):
        raise ValueError("invalid foot or time")
    walk=Walk(stride=.30)
    if t<=1.5:
        return foot_target(t/1.5,side,walk)
    start=1.5 if side=="R" else 2.0
    end=2.0 if side=="R" else 2.5
    initial=foot_target(1,side,walk)[0]
    final=.4+JOINTS["hip_"+side][1][0]
    u=max(0,min(1,(t-start)/(end-start)))
    return initial+(final-initial)*smoothstep(u),.015+.035*sin(pi*u)**2


def attention_pose(t,target_x):
    """Screen-plane orientation cue, not a 3D yaw or eye gaze."""
    sign=1 if target_x>.4 else -1
    turn=smoothstep((t-2.5)/.5)
    lean=smoothstep(t-3)
    return {"waist":-sign*(5*turn+15*lean),
            "neck":-sign*8*turn,"head":-sign*12*lean}


def stop_sample(t,config=StopNotice()):
    if not isfinite(t) or not 0<=t<=5:
        raise ValueError("time outside shot")
    x=stop_distance(t)
    settle=smoothstep(t-1.5)
    z=(-.055-.012*cos(4*pi*t/1.5))*(1-settle)-.035*settle
    angles=attention_pose(t,config.target_x)
    lean=angles["waist"]
    # Lower the pelvis during the attention lean to preserve leg reach.
    z -= .025*smoothstep(t-3)
    for side in ("L","R"):
        fx,fz=stop_foot(t,side)
        hx,hz=rotate(JOINTS["hip_"+side][1],lean)
        a,b=solve_leg((fx-x-hx,fz-z-.46-hz),
                      JOINTS["knee_"+side][1],JOINTS["ankle_"+side][1])
        angles["hip_"+side]=a-lean
        angles["knee_"+side]=b
        angles["ankle_"+side]=-a-b
        swing=cos(2*pi*t/1.5+(0 if side=="L" else pi))
        angles["shoulder_"+side]=-25*swing*(1-settle)
        angles["elbow_"+side]=(12+8*swing)*(1-settle)+8*settle
    return (x,z),angles


def animate_stop(character,config=StopNotice(),*,first=1):
    """Bake walk, stop, attention and hold onto a fresh neutral rig."""
    root=character.root
    if any(j.animation_data for j in character.joints.values()):
        raise ValueError("use a fresh character")
    h=root.scale.x
    if h<=0 or any(abs(v-h)>1e-6 for v in root.scale):
        raise ValueError("uniform positive scale required")
    origin=root.location.copy()
    samples=[stop_sample(i/config.fps,config) for i in range(config.frames)]
    for i,((x,z),angles) in enumerate(samples):
        frame=first+i
        root.location=(origin.x+h*x,origin.y,origin.z+h*z)
        root.keyframe_insert(data_path="location",frame=frame)
        for name,angle in angles.items():
            key_joint(character.joints[name],frame,angle)
    for joint in character.joints.values():
        if joint.animation_data and joint.animation_data.action:
            for curve in joint.animation_data.action.fcurves:
                for key in curve.keyframe_points:
                    key.interpolation="LINEAR"
    return first+config.frames-1
