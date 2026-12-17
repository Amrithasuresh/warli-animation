"""Six-second carry action: planted feet, independent arms and a held prop."""
from dataclasses import dataclass
from math import cos, isfinite, pi, sin

from .actions import smoothstep
from .characters import JOINTS
from .joints import key_joint
from .locomotion import solve_leg
from .manipulation import attach_prop, hand_angles, pickup_sample, shoulder_position

START = .5
STEP_TIME = .75
STEPS = 6
STOP = START + STEPS * STEP_TIME
DURATION = 6


@dataclass(frozen=True)
class Carry:
    """A six-second action with six alternating steps (body-height units)."""
    fps: int = 24
    step_length: float = .18
    lift: float = .045

    def __post_init__(self):
        if type(self.fps) is not int or self.fps < 12:
            raise ValueError("fps must be an integer >= 12")
        if not isfinite(self.step_length) or not .10 <= self.step_length <= .20:
            raise ValueError("step length must be .10–.20 body heights")
        if not isfinite(self.lift) or not .03 <= self.lift <= .05:
            raise ValueError("lift must be .03–.05 body heights")

    @property
    def frames(self):
        return DURATION * self.fps


def step_phase(t):
    """Elapsed steps, clamped during the opening and closing holds."""
    if not isfinite(t) or not 0 <= t <= DURATION:
        raise ValueError("time outside carry action")
    return max(0., min(float(STEPS), (t - START) / STEP_TIME))


def carry_distance(t, config=Carry()):
    """Integrate a ramp-up, constant speed and ramp-down in step time."""
    p = step_phase(t)
    if p <= 1:
        distance = .5 * p * p
    elif p <= STEPS - 1:
        distance = p - .5
    else:
        u = STEPS - p
        distance = STEPS - 1 - .5 * u * u
    return config.step_length * distance


def carry_foot(t, side, config=Carry()):
    """Planted ankle anchor plus a smooth swing to the next anchor."""
    if side not in ("L", "R"):
        raise ValueError("invalid side")
    phase = step_phase(t)
    x = 0.
    for i in range(0 if side == "R" else 1, STEPS, 2):
        target = min(i + 1, STEPS - 1) * config.step_length
        if phase < i:
            break
        if phase < i + 1:
            u = phase - i
            return (JOINTS["hip_" + side][1][0] + x + (target - x) * smoothstep(u),
                    .015 + config.lift * sin(pi * u)**2, u == 0)
        x = target
    return JOINTS["hip_" + side][1][0] + x, .015, True


def carry_sample(t, config=Carry()):
    """Return normalized root, local angles, seed center and ownership.

    Start in the final analytical pickup pose. The right arm holds the
    seed while the left arm swings. The legs solve against world anchors.
    """
    phase = step_phase(t)
    x = carry_distance(t, config)
    motion = smoothstep(phase) * smoothstep(STEPS - phase)
    z = -.055 - motion * (.012 + .009 * sin(pi * phase)**2)
    root = (x, z)
    # Blend out of the previous lesson's inspection gesture, then back
    # toward inspection during the final hold.
    carry = smoothstep(t / START) * smoothstep((DURATION - t) / (DURATION - STOP))
    angles = {"waist": 0., "neck": 0., "head": -12 * (1 - carry)}
    for side in ("L", "R"):
        hx, hz = JOINTS["hip_" + side][1]
        fx, fz, _ = carry_foot(t, side, config)
        a, b = solve_leg((fx - x - hx, fz - z - .46 - hz),
                         JOINTS["knee_" + side][1], JOINTS["ankle_" + side][1])
        angles["hip_" + side] = a
        angles["knee_" + side] = b
        angles["ankle_" + side] = -a - b

    swing = motion * sin(pi * phase)
    angles["shoulder_L"] = 19 * swing
    angles["elbow_L"] = 10 * motion + 5 * swing

    # Hand target is relative to the shoulder, NOT a world-fixed point.
    # The inspection offset is taken from the end of Lesson 9.
    old_root, old_angles, old_seed, _ = pickup_sample(6)
    old_shoulder = shoulder_position(old_root, old_angles["waist"])
    dx, dz = (a - b for a, b in zip(old_seed, old_shoulder))
    shoulder = shoulder_position(root, 0.)
    target = (shoulder[0] + dx + (.20 - dx) * carry,
              shoulder[1] + dz + (-.08 - dz) * carry + .006 * swing)
    angles["shoulder_R"], angles["elbow_R"] = hand_angles(shoulder, target, 0.)
    return root, angles, target, "held"


def animate_carry(character, prop, config=Carry(), *, first=1):
    """Bake a fresh planar rig and parent an unanimated prop to its wrist.

    The prop mesh origin must be its grip point. It stays attached for the
    entire action (unlike Lesson 9's changing ownership). Returns the last
    inclusive frame and evaluates the scene at the first frame.
    """
    import bpy

    root = character.root
    if type(first) is not int or first < 1:
        raise ValueError("first must be a positive integer")
    if prop.parent or prop.animation_data or any(j.animation_data for j in character.joints.values()):
        raise ValueError("use fresh character and unparented prop")
    h = root.scale.x
    if (not isfinite(h) or h <= 0 or any(abs(v - h) > 1e-6 for v in root.scale)
            or root.parent or any(abs(v) > 1e-6 for v in root.rotation_euler)):
        raise ValueError("use an unparented, unrotated, uniformly scaled root")
    origin = root.location.copy()
    samples = [carry_sample(i / config.fps, config) for i in range(config.frames)]
    for i, ((x, z), angles, _, _) in enumerate(samples):
        frame = first + i
        root.location = (origin.x + h*x, origin.y, origin.z + h*z)
        root.keyframe_insert(data_path="location", frame=frame)
        for name, angle in angles.items():
            key_joint(character.joints[name], frame, angle)

    for joint in character.joints.values():
        if joint.animation_data and joint.animation_data.action:
            for curve in joint.animation_data.action.fcurves:
                for key in curve.keyframe_points:
                    key.interpolation = "LINEAR"

    bpy.context.scene.frame_set(first)
    px, pz = samples[0][2]
    prop.location = (origin.x + h*px, origin.y - .02, origin.z + h*pz)
    attach_prop(prop, character.joints["wrist_R"])
    bpy.context.view_layer.update()
    return first + config.frames - 1
