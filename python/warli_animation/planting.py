"""Plant a seed, change prop ownership and pour stylized water."""
from dataclasses import dataclass
from math import isfinite
from .actions import smoothstep
from .characters import JOINTS
from .joints import rotate, key_joint, set_joint_angle
from .locomotion import solve_leg
from .manipulation import hand_angles, pickup_sample, shoulder_position
from .water import emit_droplets, wet_fraction

DURATION = 8
CROUCH = (.12, -.23)
LEAN = -60
STAGING = (.25, .025)
BED = (.44, .025)
POT_REST = (.60, .09)  # grip point, pot base is .09 below it
SPOUT = (.045, .10)
SET_SEED = 1.2
TAKE_SEED = 2.8
PLANT_SEED = 3.3
COVERED = 4.15
TAKE_POT = 4.75
PUT_POT = 7.5
DROP_COUNT = 9


@dataclass(frozen=True)
class Plant:
    fps: int = 24

    def __post_init__(self):
        if type(self.fps) is not int or self.fps < 12:
            raise ValueError("fps must be an integer >= 12")

    @property
    def frames(self):
        return DURATION * self.fps


def blend(a, b, u):
    """Smoothly blend planar positions using a clamped smoothstep."""
    q = smoothstep(u)
    return tuple(x + (y - x) * q for x, y in zip(a, b))


def posture_at(t):
    """Lower the pelvis without moving the feet; hold the crouch."""
    w = smoothstep(t / SET_SEED)
    return (.12 * w, -.055 - .175 * w), LEAN * w


# These are hand positions, NOT shoulder or elbow angles.
HAND_PATH = (
    (SET_SEED, STAGING),
    (1.45, (.44, .10)), (1.65, (.40, .035)),
    (1.85, (.50, .04)), (2.00, (.48, .11)),
    (2.15, (.40, .035)), (2.35, (.50, .04)),
    (2.55, (.47, .11)), (TAKE_SEED, STAGING),
    (3.0, (.30, .13)), (PLANT_SEED, BED),
    (3.55, (.39, .07)), (3.85, (.49, .075)),
    (COVERED, (.44, .11)),
    (TAKE_POT, POT_REST),
    (5.30, (.57, .16)), (6.95, (.57, .16)),
    (PUT_POT, POT_REST), (7.8, (.38, .13)), (DURATION, (.38, .13)),
)


def wrist_target(t):
    """Follow a reachable shoulder-relative descent then world-space gestures."""
    if not isfinite(t) or not 0 <= t <= DURATION:
        raise ValueError("time outside planting action")
    if t < SET_SEED:
        root, lean = posture_at(t)
        shoulder = shoulder_position(root, lean)
        old_root, old_angles, old_seed, _ = pickup_sample(6)
        old_shoulder = shoulder_position(old_root, old_angles["waist"])
        crouch_shoulder = shoulder_position(CROUCH, LEAN)
        offset = blend(tuple(a-b for a,b in zip(old_seed,old_shoulder)),
                       tuple(a-b for a,b in zip(STAGING,crouch_shoulder)), t/SET_SEED)
        return tuple(a+b for a,b in zip(shoulder,offset))
    for (ta, a), (tb, b) in zip(HAND_PATH, HAND_PATH[1:]):
        if ta <= t <= tb:
            return blend(a,b,(t-ta)/(tb-ta))
    raise ValueError("time outside hand path")


def pot_pose(t):
    """Grip location, world-planar angle and ownership; no animated parenting."""
    if not isfinite(t) or not 0 <= t <= DURATION:
        raise ValueError("time outside planting action")
    if not TAKE_POT <= t < PUT_POT:
        return POT_REST, 0., "ground"
    tilt = 65 * smoothstep((t-5.30)/.30) * smoothstep((6.95-t)/.40)
    return wrist_target(t), tilt, "held"


def spout_at(t):
    """Map the local pot lip into world-normalized coordinates."""
    (x,z), angle, _ = pot_pose(t)
    dx,dz = rotate(SPOUT, angle)
    return x+dx, z+dz


DROPLETS = emit_droplets(spout_at, (BED[0], .05),
                         start=5.6, count=DROP_COUNT, interval=.1, fall_time=.34)


@dataclass(frozen=True)
class PlantSample:
    root: tuple
    angles: dict
    wrist: tuple
    seed: tuple
    seed_state: str
    pot: tuple
    pot_angle: float
    pot_state: str
    hole: float
    cover: float
    wetness: float


def plant_sample(t):
    """Evaluate independent character, seed, pot and soil state at time t."""
    wrist = wrist_target(t)
    root, lean = posture_at(t)
    w = -lean/60
    angles = {"waist": lean, "neck": -8*w, "head": -12+2*w,
              "shoulder_L": 15*w, "elbow_L": 15*w}
    for side in ("L", "R"):
        hx,hz = rotate(JOINTS["hip_"+side][1], lean)
        a,b = solve_leg((JOINTS["hip_"+side][1][0]-root[0]-hx,
                         .015-root[1]-.46-hz),
                        JOINTS["knee_"+side][1], JOINTS["ankle_"+side][1])
        angles["hip_"+side] = a-lean
        angles["knee_"+side] = b
        angles["ankle_"+side] = -a-b
    angles["shoulder_R"], angles["elbow_R"] = hand_angles(
        shoulder_position(root, lean), wrist, lean)
    if t < SET_SEED or TAKE_SEED <= t < PLANT_SEED:
        seed, state = wrist, "held"
    elif t < TAKE_SEED:
        seed, state = STAGING, "staged"
    else:
        seed, state = BED, "covered" if t >= COVERED else "planted"
    pot, angle, ownership = pot_pose(t)
    return PlantSample(root, angles, wrist, seed, state, pot, angle, ownership,
                       smoothstep((t-1.65)/.70),
                       smoothstep((t-3.3)/(COVERED-3.3)),
                       wet_fraction(t, DROPLETS))


@dataclass
class PlantProps:
    """Blender objects; seed/pot origin must be their grip point."""
    seed: object
    pot: object
    hole: object
    cover: object
    wet: object
    drops: tuple


def create_planting_props(*, parent):
    """Create original Warli-inspired flat geometric props in local units."""
    from .blender_assets import group, polygon, create_circle, create_line
    col = group("PlantingProps", parent)
    seed = create_circle("Seed", (0,0), .025, collection=col, color="#E6D6B9")
    # The left side of the pot is at the wrist; the left lip is SPOUT.
    pot = polygon("ClayPot", [(.04,-.09),(.14,-.09),(.18,-.04),(.18,.02),
                 (.14,.065),(.12,.08),(.14,.10),SPOUT,(.065,.08),
                 (.065,.065),(.025,.045),(0,0),(.005,-.04)],
                  collection=col)
    rim = create_line("PotRim", (.052,.091),(.132,.091),.008,
                      collection=col, color="#87462F", depth=-.006)
    rim.parent = pot
    band = create_line("PotBand", (.014,-.025),(.17,-.025),.009,
                       collection=col, color="#87462F", depth=-.006)
    band.parent = pot
    hole = create_circle("Hole", (0,0), 1, collection=col, color="#603323")
    cover = create_circle("CoveredSoil", (0,0), 1, collection=col, color="#AD6746")
    wet = create_circle("WetSoil", (0,0), 1, collection=col, color="#603323")
    drops = tuple(create_circle("Water.%02d"%i, (0,0), .013, collection=col)
                  for i in range(DROP_COUNT))
    return PlantProps(seed,pot,hole,cover,wet,drops)


def animate_plant(character, props, config=Plant(), *, first=1):
    """Bake poses, world-space prop transfers and finite droplet lifetimes."""
    root = character.root
    objects = [props.seed, props.pot, props.hole, props.cover, props.wet, *props.drops]
    if type(first) is not int or first < 1:
        raise ValueError("first must be a positive integer")
    if len(props.drops) != DROP_COUNT or len({id(o) for o in objects}) != len(objects):
        raise ValueError("provide distinct planting objects and the expected drop count")
    if (any(j.animation_data for j in character.joints.values()) or
            any(o.parent or o.animation_data for o in objects)):
        raise ValueError("use a fresh character and unparented, unanimated props")
    h = root.scale.x
    if (not isfinite(h) or h <= 0 or any(abs(v-h)>1e-6 for v in root.scale)
            or root.parent or any(abs(v)>1e-6 for v in root.rotation_euler)):
        raise ValueError("use an unparented, unrotated, uniformly scaled root")
    origin = root.location.copy()

    def place(obj, point, depth, frame):
        x,z = point
        obj.location = (origin.x+h*x,origin.y+depth,origin.z+h*z)
        obj.keyframe_insert(data_path="location",frame=frame)

    def visible(obj, show, frame):
        obj.hide_render = not show
        obj.keyframe_insert(data_path="hide_render",frame=frame)
        obj.hide_viewport = not show
        obj.keyframe_insert(data_path="hide_viewport",frame=frame)

    def patch(obj, center, depth, radii, progress, frame):
        place(obj,center,depth,frame)
        # Hide zero-size patches; grow them as authored state increases.
        q = max(.001, progress)
        obj.scale = (h*radii[0]*q,h,h*radii[1]*q)
        obj.keyframe_insert(data_path="scale",frame=frame)
        visible(obj,progress>0,frame)

    props.seed.scale = props.pot.scale = (h,)*3
    for drop in props.drops:
        drop.scale = (h,)*3
    samples = [plant_sample(i/config.fps) for i in range(config.frames)]
    for i,s in enumerate(samples):
        t,frame = i/config.fps,first+i
        x,z = s.root
        place(root,(x,z),0,frame)
        for name, angle in s.angles.items():
            key_joint(character.joints[name],frame,angle)
        place(props.seed,s.seed,-.04,frame)
        visible(props.seed,s.seed_state!="covered",frame)
        place(props.pot,s.pot,-.035,frame)
        set_joint_angle(props.pot,s.pot_angle)
        props.pot.keyframe_insert(data_path="rotation_euler",index=1,frame=frame)
        patch(props.hole,(BED[0],.008),-.025,(.10,.023),s.hole,frame)
        patch(props.cover,(BED[0],.025),-.06,(.10,.048),s.cover,frame)
        patch(props.wet,(BED[0],.035),-.07,(.092,.032),s.wetness,frame)
        for obj,drop in zip(props.drops,DROPLETS):
            point = drop.position(t)
            visible(obj,point is not None,frame)
            # Keep a defined transform even on hidden frames.
            place(obj,point if point is not None else (drop.end if t >= drop.impact else drop.start),-.08,frame)
    for obj in [*character.joints.values(),*objects]:
        if obj.animation_data and obj.animation_data.action:
            for curve in obj.animation_data.action.fcurves:
                for key in curve.keyframe_points:
                    key.interpolation = "CONSTANT" if curve.data_path.startswith("hide_") else "LINEAR"
    return first+config.frames-1
