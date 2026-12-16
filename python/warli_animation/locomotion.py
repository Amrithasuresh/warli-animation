"""Sampled planar walking with analytic two-link IK and planted ankles."""
from dataclasses import dataclass
from math import acos, atan2, cos, sin, pi, degrees, hypot, isfinite
from .characters import JOINTS
from .joints import key_joint


@dataclass(frozen=True)
class Walk:
    cycles: int = 4
    frames_per_cycle: int = 36
    stride: float = .24  # normalized body heights per full cycle
    lift: float = .045
    bob: float = .012

    def __post_init__(self):
        if any(type(v) is not int or v <= 0 for v in (self.cycles,self.frames_per_cycle)):
            raise ValueError("positive integer timing required")
        if self.frames_per_cycle % 2:
            raise ValueError("cycle must have an even number of frames")
        if not all(isfinite(v) and v >= 0 for v in (self.stride,self.lift,self.bob)):
            raise ValueError("invalid gait dimensions")
        if self.stride == 0:
            raise ValueError("stride must be positive")

    @property
    def frames(self):
        return self.cycles*self.frames_per_cycle


def foot_target(t, side, walk):
    """World-normalized ankle target; stance is fixed for half a cycle."""
    if side not in ("L","R") or not isfinite(t):
        raise ValueError("invalid foot or time")
    from math import floor
    shift = 0 if side == "L" else .5
    u = t+shift
    k = floor(u)
    p = u-k
    hip_x = JOINTS["hip_"+side][1][0]
    anchor = hip_x + walk.stride*(k-shift+.25)
    if p <= .5:
        return anchor,.015
    s = 2*p-1
    ease = s*s*(3-2*s)
    return anchor+walk.stride*ease,.015+walk.lift*sin(pi*s)**2


def solve_leg(target, upper, lower):
    """Return local hip and knee angles for a reachable X/Z target."""
    x,z = target
    a,b = hypot(*upper),hypot(*lower)
    d = hypot(x,z)
    if not all(isfinite(v) for v in (x,z,a,b)) or min(a,b,d)<=0:
        raise ValueError("invalid leg")
    c = (d*d-a*a-b*b)/(2*a*b)
    if not -1-1e-9 <= c <= 1+1e-9:
        raise ValueError("unreachable foot target")
    bend = -acos(max(-1,min(1,c)))
    heading = atan2(z,x)-atan2(b*sin(bend),a+b*cos(bend))
    rest_a = atan2(upper[1],upper[0])
    rest_b = atan2(lower[1],lower[0])
    return degrees(heading-rest_a),degrees(bend+rest_a-rest_b)


def walk_sample(t, walk):
    """Return root X/Z displacement and local joint angles in degrees."""
    if not isfinite(t) or not 0 <= t <= walk.cycles:
        raise ValueError("time outside walk")
    x = walk.stride*t
    z = -.055-walk.bob*cos(4*pi*t)
    angles = {}
    for side in ("L","R"):
        hx,hz = JOINTS["hip_"+side][1]
        fx,fz = foot_target(t,side,walk)
        upper = JOINTS["knee_"+side][1]
        lower = JOINTS["ankle_"+side][1]
        a,b = solve_leg((fx-x-hx,fz-z-.46-hz),upper,lower)
        angles["hip_"+side] = a
        angles["knee_"+side] = b
        angles["ankle_"+side] = -a-b
        swing = cos(2*pi*t+(0 if side=="L" else pi))
        angles["shoulder_"+side] = -25*swing
        angles["elbow_"+side] = 12+8*swing
    return (x,z),angles


def animate_walk(character, walk=Walk(), *, first=1):
    """Bake a fresh neutral rig at every rendered frame."""
    root = character.root
    if any(j.animation_data for j in character.joints.values()):
        raise ValueError("use a fresh character")
    height = root.scale.x
    if height <= 0 or any(abs(v-height)>1e-6 for v in root.scale):
        raise ValueError("uniform positive root scale required")
    origin = root.location.copy()
    samples = [walk_sample(i/walk.frames_per_cycle,walk) for i in range(walk.frames)]
    for i,((x,z),angles) in enumerate(samples):
        frame = first+i
        root.location = (origin.x+height*x,origin.y,origin.z+height*z)
        root.keyframe_insert(data_path="location",frame=frame)
        for name,angle in angles.items():
            key_joint(character.joints[name],frame,angle)
    for joint in character.joints.values():
        if joint.animation_data and joint.animation_data.action:
            for curve in joint.animation_data.action.fcurves:
                for key in curve.keyframe_points:
                    key.interpolation = "LINEAR"
    return first+walk.frames-1


def camera_follow(camera, character, walk=Walk(), *, first=1, lead=.7):
    """Track horizontal root motion only, keeping the horizon stable."""
    from .cameras import horizontal_pan
    # Read the authored first root key, not the current last baked pose.
    curve = next(c for c in character.root.animation_data.action.fcurves
                 if c.data_path=="location" and c.array_index==0)
    start = curve.evaluate(first)+lead
    end = curve.evaluate(first+walk.frames-1)+lead
    horizontal_pan(camera,start,end,first=first,last=first+walk.frames-1)
