"""C02 offers water to C01: two actors, shared grip, water and reassurance."""
from dataclasses import dataclass
from math import isfinite

from .actions import smoothstep
from .interactions import (Placement, Pose, Handoff, aim_world, grip_position,
                           joint_position, planted_pose)
from .joints import key_joint, set_joint_angle
from .water import emit_droplets, wet_fraction

DURATION = 9
ELDER = Placement((0.,0.),1.8)
BOY = Placement((1.14,0.),1.4)
TRANSFER = Handoff(2.2,2.9)
GIVER_GRIP = (-.06,0.)
RECEIVER_GRIP = (.06,0.)
LIP = (-.075,.06)
BED = (.60,.028)
CUP_REST = (.79,.065)
PUT_CUP = 6.95
TOUCH = 8.2
DROP_COUNT = 7


@dataclass(frozen=True)
class Exchange:
    fps: int = 24

    def __post_init__(self):
        if type(self.fps) is not int or self.fps < 12:
            raise ValueError("fps must be integer >= 12")

    @property
    def frames(self):
        return DURATION*self.fps


def mix(a,b,u):
    q = smoothstep(u)
    return tuple(x+(y-x)*q for x,y in zip(a,b))


def cup_pose(t):
    """Cup center, planar rotation and current owner in shared units."""
    if not isfinite(t) or not 0 <= t <= DURATION:
        raise ValueError("time outside exchange")
    if t <= TRANSFER.contact:
        center = mix((.40,.88),(.65,.93),(t-.8)/1.4)
    elif t <= TRANSFER.release:
        center = (.65,.93)
    elif t <= 3.6:
        center = mix((.65,.93),(.82,.74),(t-TRANSFER.release)/.7)
    elif t <= 4.6:
        center = mix((.82,.74),(.76,.24),(t-3.6)/1.)
    elif t <= 6.45:
        center = (.76,.24)
    else:
        center = mix((.76,.24),CUP_REST,(t-6.45)/.5)
    angle = 65*smoothstep((t-4.6)/.35)*smoothstep((6.45-t)/.35)
    owner = "ground" if t >= PUT_CUP else TRANSFER.owner(t)
    return center,angle,owner


def spout_at(t):
    center,angle,_ = cup_pose(t)
    return grip_position(center,angle,LIP)


DROPLETS = emit_droplets(spout_at,BED,start=4.95,count=DROP_COUNT,
                         interval=.12,fall_time=.34)


def resting_hand(pose, placement, side, offset=None):
    """A relaxed reachable wrist near its own shoulder."""
    x,z = joint_position(pose,"shoulder_"+side)
    dx,dz = offset if offset is not None else ((.035 if side=="R" else -.035),-.26)
    return placement.world((x+dx,z+dz))


@dataclass(frozen=True)
class ExchangeSample:
    elder: Pose
    boy: Pose
    cup: tuple
    angle: float
    owner: str
    wetness: float
    shoulder_contact: bool


def exchange_sample(t):
    center,angle,owner = cup_pose(t)
    comfort = smoothstep((t-7.2)/1.)
    crouch = smoothstep(t-3.6)*smoothstep((7.65-t)/.7)
    elder = planted_pose(mix((0.,-.065),(.045,-.11),comfort),
                         -8-14*comfort,neck=-4,head=-6)
    boy = planted_pose(mix((0.,-.065),(-.10,-.22),crouch),
                       8+47*crouch,neck=5*crouch,head=5+5*crouch,facing=-1)
    giver = grip_position(center,angle,GIVER_GRIP)
    receiver = grip_position(center,angle,RECEIVER_GRIP)
    if t <= TRANSFER.release:
        etarget = giver
    else:
        # Blend from the last shared grip to the woman's own rest position.
        etarget = mix(grip_position((.65,.93),0,GIVER_GRIP),
                      resting_hand(elder,ELDER,"R",offset=(-.075,-.25)),
                      (t-TRANSFER.release)/.7)
    # A later separate reaching gesture uses the actual boy shoulder, not
    # a guessed fixed point. Only the elder's active hand changes.
    contact = BOY.world(joint_position(boy,"shoulder_L"))
    etarget = mix(etarget,contact,comfort)
    elder = aim_world(elder,ELDER,"R",etarget)
    if t < TRANSFER.contact:
        # Approach the future shared grip while the giver is approaching it.
        btarget = mix(resting_hand(boy,BOY,"L"),receiver,(t-1.25)/.95)
    elif t <= PUT_CUP:
        btarget = receiver
    else:
        # Interpolate relative to the moving shoulder as the boy stands.
        low = planted_pose((-.10,-.22),55,facing=-1)
        release_shoulder = BOY.world(joint_position(low,"shoulder_L"))
        offset = tuple(a-b for a,b in zip(grip_position(CUP_REST,0,RECEIVER_GRIP),release_shoulder))
        shoulder = BOY.world(joint_position(boy,"shoulder_L"))
        rest = resting_hand(boy,BOY,"L")
        btarget = mix(tuple(a+b for a,b in zip(shoulder,offset)),rest,(t-PUT_CUP)/.7)
    boy = aim_world(boy,BOY,"L",btarget)
    return ExchangeSample(elder,boy,center,angle,owner,
                          wet_fraction(t,DROPLETS),t>=TOUCH)


@dataclass
class ExchangeProps:
    cup: object
    bed: object
    wet: object
    drops: tuple


def create_exchange_props(*, parent):
    """Small original cup and soil patches; all geometry in scene units."""
    from .blender_assets import group, polygon, create_circle, create_line
    col=group("ExchangeProps",parent)
    cup=polygon("Cup",[(-.075,.06),(.075,.06),(.048,-.065),(-.048,-.065)],
                collection=col)
    rim=create_line("CupRim",(-.066,.048),(.066,.048),.01,
                    collection=col,color="#87462F",depth=-.005)
    rim.parent=cup
    bed=create_circle("DrySoil",(0,0),1,collection=col,color="#AD6746")
    wet=create_circle("WetSoil",(0,0),1,collection=col,color="#603323")
    drops=tuple(create_circle("Water.%02d"%i,(0,0),.018,collection=col)
                for i in range(DROP_COUNT))
    return ExchangeProps(cup,bed,wet,drops)


def animate_exchange(elder,boy,props,config=Exchange(),*,first=1,origin=(0,0,0)):
    """Bake a nine-second exchange on fresh rigs at the authored scales.

    origin is the world (X,Y,Z) translation of the complete staged action.
    The rigs must have the declared uniform scales; positions are assigned
    from the shared placements, rather than read from their initial roots.
    """
    if type(first) is not int or first<1 or len(origin)!=3 or not all(isfinite(v) for v in origin):
        raise ValueError("invalid first frame or stage origin")
    objects=[props.cup,props.bed,props.wet,*props.drops]
    if (elder.root==boy.root or len(props.drops)!=DROP_COUNT or
            len({id(o) for o in objects})!=len(objects)):
        raise ValueError("use distinct actors and props")
    for actor,placement in ((elder,ELDER),(boy,BOY)):
        root=actor.root
        if (any(j.animation_data for j in actor.joints.values()) or root.parent or
                any(abs(v-placement.height)>1e-6 for v in root.scale) or
                any(abs(v)>1e-6 for v in root.rotation_euler)):
            raise ValueError("use fresh unrotated rigs at authored heights")
    if any(o.parent or o.animation_data for o in objects):
        raise ValueError("use fresh independent props")
    ox,oy,oz=origin

    def place(obj,point,depth,frame):
        obj.location=(ox+point[0],oy+depth,oz+point[1])
        obj.keyframe_insert(data_path="location",frame=frame)

    def visibility(obj,show,frame):
        obj.hide_render=obj.hide_viewport=not show
        obj.keyframe_insert(data_path="hide_render",frame=frame)
        obj.keyframe_insert(data_path="hide_viewport",frame=frame)

    samples=[exchange_sample(i/config.fps) for i in range(config.frames)]
    for i,s in enumerate(samples):
        t,frame=i/config.fps,first+i
        for actor,placement,pose in ((elder,ELDER,s.elder),(boy,BOY,s.boy)):
            place(actor.root,placement.world(pose.root),0,frame)
            for name,angle in pose.angles.items():
                key_joint(actor.joints[name],frame,angle)
        place(props.cup,s.cup,-.04,frame)
        set_joint_angle(props.cup,s.angle)
        props.cup.keyframe_insert(data_path="rotation_euler",index=1,frame=frame)
        place(props.bed,BED,-.025,frame)
        props.bed.scale=(.14,1,.04)
        place(props.wet,BED,-.05,frame)
        q=max(.001,s.wetness)
        props.wet.scale=(.125*q,1,.033*q)
        props.wet.keyframe_insert(data_path="scale",frame=frame)
        visibility(props.wet,s.wetness>0,frame)
        for obj,d in zip(props.drops,DROPLETS):
            point=d.position(t)
            visibility(obj,point is not None,frame)
            place(obj,point if point is not None else (d.end if t>=d.impact else d.start),-.07,frame)
    for obj in [*elder.joints.values(),*boy.joints.values(),*objects]:
        if obj.animation_data and obj.animation_data.action:
            for curve in obj.animation_data.action.fcurves:
                for key in curve.keyframe_points:
                    key.interpolation="CONSTANT" if curve.data_path.startswith("hide_") else "LINEAR"
    return first+config.frames-1
