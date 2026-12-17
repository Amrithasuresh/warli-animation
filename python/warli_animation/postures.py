"""Planar one-knee contact with fixed ankles and analytic leg IK."""
from dataclasses import dataclass
from math import hypot, sqrt, isfinite
from .characters import JOINTS
from .joints import rotate, key_joint
from .locomotion import solve_leg
from .actions import smoothstep

@dataclass(frozen=True)
class Kneel:
    fps: int = 24
    def __post_init__(self):
        if type(self.fps) is not int or self.fps < 12:
            raise ValueError('fps must be integer >= 12')
    @property
    def frames(self):
        return 6*self.fps


def posture(bend, lower):
    """Return normalized root and angles; right knee contacts at lower=1."""
    if not all(isfinite(v) and 0 <= v <= 1 for v in (bend,lower)):
        raise ValueError('pose weights must be in [0,1]')
    lean=-20*bend
    # Right knee center rests one half stroke above ground.
    knee_z=.009
    knee_x=.065+sqrt(.115**2-(.015-knee_z)**2)
    hx,hz=rotate(JOINTS['hip_R'][1],lean)
    upper=hypot(*JOINTS['knee_R'][1])
    end_x=knee_x-.055-hx
    end_z=knee_z+sqrt(upper**2-.055**2)-.46-hz
    x=lower*end_x
    z=-.055-.015*bend+lower*(end_z+.055+.015*bend)
    angles={'waist':lean,'neck':-8*bend,'head':-10*bend}
    for side in ('L','R'):
        hx,hz=rotate(JOINTS['hip_'+side][1],lean)
        fx=JOINTS['hip_'+side][1][0]
        a,b=solve_leg((fx-x-hx,.015-z-.46-hz),JOINTS['knee_'+side][1],JOINTS['ankle_'+side][1])
        angles['hip_'+side]=a-lean
        angles['knee_'+side]=b
        angles['ankle_'+side]=-a-b
        angles['shoulder_'+side]=20*bend+20*lower
        angles['elbow_'+side]=15*bend
    return (x,z),angles


def standing_pose():
    return posture(0,0)


def bending_pose():
    return posture(1,0)


def kneeling_pose():
    return posture(1,1)


def posture_sample(t):
    if not isfinite(t) or not 0 <= t <= 6:
        raise ValueError('time outside shot')
    if t<=4:
        return posture(smoothstep(t-1),smoothstep(t-2))
    # Reverse the combined lowering and bending over one second.
    u=1-smoothstep(t-4)
    return posture(u,u)


def animate_kneel(character,config=Kneel(),*,first=1):
    root=character.root
    if any(j.animation_data for j in character.joints.values()):
        raise ValueError('use a fresh character')
    h=root.scale.x
    if h<=0 or any(abs(v-h)>1e-6 for v in root.scale):
        raise ValueError('uniform positive scale required')
    origin=root.location.copy()
    samples=[posture_sample(i/config.fps) for i in range(config.frames)]
    for i,((x,z),angles) in enumerate(samples):
        frame=first+i
        root.location=(origin.x+h*x,origin.y,origin.z+h*z)
        root.keyframe_insert(data_path='location',frame=frame)
        for name,angle in angles.items():
            key_joint(character.joints[name],frame,angle)
    for joint in character.joints.values():
        if joint.animation_data and joint.animation_data.action:
            for curve in joint.animation_data.action.fcurves:
                for key in curve.keyframe_points:
                    key.interpolation='LINEAR'
    return first+config.frames-1
