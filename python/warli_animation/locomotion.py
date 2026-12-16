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


@dataclass(frozen=True)
class RunTransition:
    """Six-second gait schedule, sampled at 24 fps by default."""
    fps: int = 24

    def __post_init__(self):
        if type(self.fps) is not int or self.fps < 12:
            raise ValueError("fps must be an integer >= 12")

    @property
    def frames(self):
        return 6*self.fps


def run_weight(t):
    """Smooth walk/run blend: walk 0–1, run 2–4, walk 5–6."""
    if not isfinite(t):
        raise ValueError("finite time required")
    u = max(0,min(1,t-1,5-t))
    return u*u*(3-2*u)


def gait_phase(t):
    """Integral of cadence: 2/3 cycles/s walking, 1.5 running."""
    def integral(u):
        u = max(0,min(1,u))
        return u**3-.5*u**4
    area = integral(t-1)+max(0,min(2,t-2))+(.5-integral(5-t))
    return 2*t/3+(1.5-2/3)*area


def gait_distance(t):
    """Integral of speed: .20 to .48 body heights per second."""
    return .20*t+.28*(gait_phase(t)-2*t/3)/(1.5-2/3)


def phase_time(p):
    """Invert monotonic phase, including anchors outside the shot."""
    lo,hi = -10-abs(p)*2,10+abs(p)*2
    for _ in range(48):
        mid = (lo+hi)/2
        if gait_phase(mid)<p:
            lo=mid
        else:
            hi=mid
    return (lo+hi)/2


def transition_foot(t,side):
    """Fixed world anchors; duty factor falls from .5 to .36."""
    from math import floor
    if side not in ("L","R"):
        raise ValueError("invalid side")
    shift = 0 if side=="L" else .5
    phase = gait_phase(t)+shift
    k = floor(phase)
    p = phase-k
    start = phase_time(k-shift)
    weight = run_weight(start)
    duty = .5-.14*weight
    def anchor(n):
        a = phase_time(n-shift)
        b = phase_time(n-shift+.5-.14*run_weight(a))
        return JOINTS["hip_"+side][1][0]+(gait_distance(a)+gait_distance(b))/2
    x = anchor(k)
    if p<=duty:
        return x,.015,True
    s = (p-duty)/(1-duty)
    ease = s*s*(3-2*s)
    return x+(anchor(k+1)-x)*ease,.015+(.045+.035*weight)*sin(pi*s)**2,False


def transition_sample(t):
    """Continuous gait phase, planted feet, waist lean and airborne lift."""
    from .joints import rotate
    if not isfinite(t) or not 0<=t<=6:
        raise ValueError("time outside shot")
    w = run_weight(t)
    phase = gait_phase(t)
    x = gait_distance(t)
    feet = {side:transition_foot(t,side) for side in ("L","R")}
    # Raise the root during flight, bounded by the lower foot's lift.
    flight = min(f[1]-.015 for f in feet.values())
    z = -.065-.008*cos(4*pi*phase)+.7*flight
    lean = -12*w
    angles = {"waist":lean}
    for side,(fx,fz,contact) in feet.items():
        hx,hz = rotate(JOINTS["hip_"+side][1],lean)
        a,b = solve_leg((fx-x-hx,fz-z-.46-hz),
                        JOINTS["knee_"+side][1],JOINTS["ankle_"+side][1])
        angles["hip_"+side] = a-lean
        angles["knee_"+side] = b
        angles["ankle_"+side] = -a-b
        swing = cos(2*pi*phase+(0 if side=="L" else pi))
        angles["shoulder_"+side] = -(25+15*w)*swing
        angles["elbow_"+side] = 12+48*w+8*swing
    return (x,z),angles


def animate_transition(character, config=RunTransition(), *, first=1):
    """Bake a neutral rig using the variable-speed gait."""
    root = character.root
    if any(j.animation_data for j in character.joints.values()):
        raise ValueError("use a fresh character")
    h = root.scale.x
    if h<=0 or any(abs(v-h)>1e-6 for v in root.scale):
        raise ValueError("uniform positive scale required")
    origin = root.location.copy()
    samples = [transition_sample(i/config.fps) for i in range(config.frames)]
    for i,((x,z),angles) in enumerate(samples):
        frame = first+i
        root.location = (origin.x+h*x,origin.y,origin.z+h*z)
        root.keyframe_insert(data_path="location",frame=frame)
        for name,angle in angles.items():
            key_joint(character.joints[name],frame,angle)
    for joint in character.joints.values():
        if joint.animation_data and joint.animation_data.action:
            for curve in joint.animation_data.action.fcurves:
                for key in curve.keyframe_points:
                    key.interpolation="LINEAR"
    return first+config.frames-1


def camera_follow_sampled(camera,character,*,first=1,last=144,lead=.7):
    """Track nonlinear horizontal motion at each frame."""
    if camera.animation_data or last<=first:
        raise ValueError("fresh camera and valid range required")
    curve = next(c for c in character.root.animation_data.action.fcurves
                 if c.data_path=="location" and c.array_index==0)
    for frame in range(first,last+1):
        camera.location.x = curve.evaluate(frame)+lead
        camera.keyframe_insert(data_path="location",index=0,frame=frame)
    for c in camera.animation_data.action.fcurves:
        for key in c.keyframe_points:
            key.interpolation="LINEAR"
