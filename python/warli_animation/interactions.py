"""Renderer-independent world-space coordination of multiple planar rigs."""
from dataclasses import dataclass
from math import isfinite

from .characters import JOINTS
from .joints import rotate
from .locomotion import solve_leg
from .manipulation import hand_angles


@dataclass(frozen=True)
class Placement:
    """An actor's ground origin and height in shared scene units."""
    origin: tuple
    height: float

    def __post_init__(self):
        if (len(self.origin) != 2 or
                not all(isfinite(v) for v in (*self.origin,self.height)) or self.height <= 0):
            raise ValueError("invalid actor placement")

    def world(self, local):
        return tuple(a+self.height*b for a,b in zip(self.origin,local))

    def local(self, world):
        return tuple((a-b)/self.height for a,b in zip(world,self.origin))


@dataclass(frozen=True)
class Pose:
    root: tuple
    angles: dict


def joint_position(pose, name):
    """Normalized forward kinematics including ancestor rotations."""
    if name == "root":
        return pose.root
    # Recover the chain from root to the requested joint.
    chain = []
    while name != "root":
        if name not in JOINTS:
            raise ValueError("unknown joint")
        chain.append(name)
        name = JOINTS[name][0]
    x,z = pose.root
    angle = 0.
    for name in reversed(chain):
        dx,dz = rotate(JOINTS[name][1],angle)
        x,z = x+dx,z+dz
        angle += pose.angles.get(name,0.)
    return x,z


def planted_pose(root, lean, *, neck=0., head=0., facing=1):
    """Set waist/head posture and solve legs against fixed ankle anchors."""
    if facing not in (-1,1):
        raise ValueError("facing must be +1 or -1")
    angles = {"waist":lean,"neck":neck,"head":head}
    for side in ("L","R"):
        hx,hz = rotate(JOINTS["hip_"+side][1],lean)
        target=(JOINTS["hip_"+side][1][0]-root[0]-hx,.015-root[1]-.46-hz)
        upper,lower=JOINTS["knee_"+side][1],JOINTS["ankle_"+side][1]
        # Reflect the entire chain for a character leaning toward screen-left.
        # This selects the opposite knee-bend branch of the analytic IK.
        a,b = solve_leg((facing*target[0],target[1]),
                        (facing*upper[0],upper[1]),(facing*lower[0],lower[1]))
        a,b=facing*a,facing*b
        angles["hip_"+side]=a-lean
        angles["knee_"+side]=b
        angles["ankle_"+side]=-a-b
        angles["shoulder_"+side]=0.
        angles["elbow_"+side]=0.
    return Pose(root,angles)


def aim_world(pose, placement, side, target):
    """Return a pose with a selected wrist at a shared world-space point.

    Both arms use the same analytic IK; reflect the left arm to obtain
    the opposite elbow bend without modifying earlier action modules.
    """
    if side not in ("L","R"):
        raise ValueError("invalid arm side")
    shoulder = joint_position(pose,"shoulder_"+side)
    local = placement.local(target)
    lean = pose.angles["waist"]
    if side == "R":
        a,b = hand_angles(shoulder,local,lean,"R")
    else:
        a,b = hand_angles((-shoulder[0],shoulder[1]),(-local[0],local[1]),-lean,"R")
        a,b = -a,-b
    angles = dict(pose.angles)
    angles["shoulder_"+side],angles["elbow_"+side]=a,b
    return Pose(pose.root,angles)


def grip_position(center, angle, grip):
    """Transform a local object grip into shared world coordinates."""
    dx,dz = rotate(grip,angle)
    return center[0]+dx,center[1]+dz


@dataclass(frozen=True)
class Handoff:
    """Ownership schedule with a deliberate two-hand contact window."""
    contact: float
    release: float

    def __post_init__(self):
        if (not all(isfinite(v) for v in (self.contact,self.release)) or
                not 0 <= self.contact < self.release):
            raise ValueError("invalid handoff interval")

    def owner(self, t):
        if not isfinite(t):
            raise ValueError("finite time required")
        if t < self.contact:
            return "giver"
        if t < self.release:
            return "shared"
        return "receiver"
