"""Deterministic recursive Warli-inspired tree geometry and time-lapse growth."""
from dataclasses import dataclass
from math import cos, sin, radians, isfinite
from random import Random

from .actions import smoothstep
from .cameras import frame_count


@dataclass(frozen=True)
class TreeSpec:
    """Size sets scene-unit lengths; depth counts levels after the trunk."""
    size: float = 3.2
    depth: int = 3
    seed: int = 17

    def __post_init__(self):
        if not isfinite(self.size) or self.size <= 0:
            raise ValueError("size must be finite and positive")
        if type(self.depth) is not int or not 1 <= self.depth <= 4:
            raise ValueError("depth must be an integer from 1 to 4")
        if type(self.seed) is not int:
            raise ValueError("seed must be an integer")


@dataclass(frozen=True)
class Growth:
    seconds: float = 7
    fps: int = 24

    def __post_init__(self):
        if frame_count(self.seconds,self.fps) < 2:
            raise ValueError("growth needs at least two frames")

    @property
    def frames(self):
        return frame_count(self.seconds,self.fps)


@dataclass(frozen=True)
class Branch:
    id: str
    parent: str | None
    level: int
    start: tuple[float,float]
    angle: float
    length: float
    width: float

    @property
    def end(self):
        a=radians(self.angle)
        return self.start[0]+self.length*cos(a),self.start[1]+self.length*sin(a)


@dataclass(frozen=True)
class Leaf:
    id: str
    branch: str
    angle: float
    length: float
    width: float
    fraction: float


@dataclass(frozen=True)
class Tree:
    spec: TreeSpec
    branches: tuple[Branch,...]
    leaves: tuple[Leaf,...]


def generate_tree(spec=TreeSpec()):
    """Generate a rooted tree: three initial branches, then two per fork.

    IDs are stable paths (T, T.0, T.0.0, ...). A local PRNG introduces
    small angle/length variation without affecting global random state.
    """
    rng=Random(spec.seed)
    branches=[]
    leaves=[]

    def grow(id,parent,level,start,angle,length,width):
        branch=Branch(id,parent,level,start,angle,length,width)
        branches.append(branch)
        terminal=level==spec.depth
        # Young forks carry a temporary leaf pair. Mature twigs carry
        # two pairs along the stem and a single terminal leaf.
        sites=((.44,-60),(.44,60),(.77,-50),(.77,50),(1.,0)) if terminal else ((1.,-55),(1.,55))
        for i,(fraction,offset) in enumerate(sites):
            leaf_length=spec.size*(.105 if terminal else .10)*(.87**max(0,level-1))
            leaf_angle=angle+offset
            leaves.append(Leaf(f"{id}.leaf{i}",id,leaf_angle,leaf_length,leaf_length*.40,fraction))
        if terminal:
            return
        # Make a broad initial canopy, then keep the upward child angles
        # inside a safe range so no branches grow back toward the ground.
        split=(-48,0,48) if level==0 else (-25,25)
        for i,delta in enumerate(split):
            child_angle=max(18,min(162,angle+delta+rng.uniform(-5,5)))
            child_length=length*rng.uniform(.69,.76)
            grow(f"{id}.{i}",id,level+1,branch.end,child_angle,
                 child_length,width*.57)

    grow("T",None,0,(0.,0.),90.,spec.size*.37,spec.size*.058)
    return Tree(spec,tuple(branches),tuple(leaves))


@dataclass(frozen=True)
class BranchState:
    start: tuple[float,float]
    tip: tuple[float,float]
    extension: float
    thickness: float


@dataclass(frozen=True)
class LeafState:
    anchor: tuple[float,float]
    scale: float


@dataclass(frozen=True)
class GrowthState:
    branches: dict[str,BranchState]
    leaves: dict[str,LeafState]


def _check_progress(progress):
    if not isfinite(progress) or not 0<=progress<=1:
        raise ValueError("progress must be in [0,1]")


def branch_window(level,depth):
    """Normalized growth intervals; each parent finishes before its children."""
    if level==0:
        return -.06,.22
    step=.58/depth
    return .22+(level-1)*step,.22+level*step


def sample_growth(tree, progress):
    """Evaluate the length of every branch and leaves at its moving tip."""
    _check_progress(progress)
    branch_states={}
    leaf_states={}
    by_id={branch.id:branch for branch in tree.branches}
    for b in tree.branches:
        start_time,end_time=branch_window(b.level,tree.spec.depth)
        extension=smoothstep((progress-start_time)/(end_time-start_time))
        # Only a fully grown parent's tip can sprout a child. Hidden children
        # are located at the parent's current tip as well.
        start=b.start if b.parent is None else branch_states[b.parent].tip
        dx,dz=(b.end[0]-b.start[0],b.end[1]-b.start[1])
        tip=(start[0]+dx*extension,start[1]+dz*extension)
        branch_states[b.id]=BranchState(start,tip,extension,.16+.84*extension)

    for leaf in tree.leaves:
        b=by_id[leaf.branch]
        state=branch_states[b.id]
        _,end=branch_window(b.level,tree.spec.depth)
        if b.level==0:
            scale=smoothstep(.35+progress/.13)
        else:
            scale=smoothstep((state.extension-.48)/.52)
        if b.level<tree.spec.depth:
            # The temporary leaf pair yields to the next generation.
            fade_duration=.12 if b.level==0 else .58/tree.spec.depth*.65
            scale*=1-smoothstep((progress-end)/fade_duration)
        anchor=tuple(a+(b-a)*leaf.fraction for a,b in zip(state.start,state.tip))
        leaf_states[leaf.id]=LeafState(anchor,scale if state.extension>0 else 0.)
    return GrowthState(branch_states,leaf_states)


def _linear_rgb(hex_color):
    values=[int(hex_color[i:i+2],16)/255 for i in (1,3,5)]
    return tuple(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in values)


# Palette anchors from the project's existing style guide. Interpolate
# in linear color space, not gamma-coded 8-bit RGB.
PALETTE=((0.,"#75412E"),(.27,"#AD6746"),(.58,"#603323"),(.9,"#87462F"),(1.,"#87462F"))


def daylight_color(progress):
    """A gentle artistic day/dusk cycle (linear RGB), not a solar simulation."""
    _check_progress(progress)
    for (ta,ca),(tb,cb) in zip(PALETTE,PALETTE[1:]):
        if ta<=progress<=tb:
            q=smoothstep((progress-ta)/(tb-ta))
            return tuple(a+(b-a)*q for a,b in zip(_linear_rgb(ca),_linear_rgb(cb)))
    raise ValueError("progress outside palette")


@dataclass
class GrowingTree:
    tree: Tree
    collection: object
    branches: dict
    leaves: dict
    origin: tuple
    depth: float


def create_growing_tree(tree, *, parent, origin=(0.,0.), depth=-.08, name="GrowingTree"):
    """Create mature local meshes without animation or camera side effects."""
    from .blender_assets import group, polygon
    if len(origin)!=2 or not all(isfinite(v) for v in (*origin,depth)):
        raise ValueError("invalid tree origin or depth")
    col=group(name,parent)
    branches={}
    leaves={}
    for b in tree.branches:
        w=b.width
        obj=polygon(name+"."+b.id,[(0,-w/2),(b.length,-w*.27),
                    (b.length,w*.27),(0,w/2)],collection=col)
        obj.location=(origin[0]+b.start[0],depth,origin[1]+b.start[1])
        obj.rotation_euler.y=-radians(b.angle)
        branches[b.id]=obj
    by_id={b.id:b for b in tree.branches}
    for leaf in tree.leaves:
        l,w=leaf.length,leaf.width
        obj=polygon(name+"."+leaf.id,[(0,0),(.25*l,-.40*w),(.65*l,-.50*w),
                    (l,0),(.65*l,.50*w),(.25*l,.40*w)],
                    collection=col,color="#E6D6B9")
        b=by_id[leaf.branch]
        anchor=tuple(a+(z-a)*leaf.fraction for a,z in zip(b.start,b.end))
        obj.location=(origin[0]+anchor[0],depth-.015,origin[1]+anchor[1])
        obj.rotation_euler.y=-radians(leaf.angle)
        obj.hide_render=obj.hide_viewport=b.level<tree.spec.depth
        leaves[leaf.id]=obj
    return GrowingTree(tree,col,branches,leaves,tuple(origin),depth)


def _interpolate_keys(obj):
    for curve in obj.animation_data.action.fcurves:
        for key in curve.keyframe_points:
            key.interpolation="CONSTANT" if curve.data_path.startswith("hide_") else "LINEAR"


def animate_growth(asset, timing=Growth(), *, first=1):
    """Bake scale, placement and visibility; no mesh regeneration per frame."""
    if type(first) is not int or first<1:
        raise ValueError("first must be a positive integer")
    objects=[*asset.branches.values(),*asset.leaves.values()]
    if any(obj.parent or obj.animation_data for obj in objects):
        raise ValueError("use fresh independent tree meshes")
    ox,oz=asset.origin

    def update(obj,point,scale,show,frame,depth):
        obj.location=(ox+point[0],depth,oz+point[1])
        obj.scale=scale
        obj.hide_render=obj.hide_viewport=not show
        for prop in ("location","scale","hide_render","hide_viewport"):
            obj.keyframe_insert(data_path=prop,frame=frame)

    for i in range(timing.frames):
        state=sample_growth(asset.tree,i/timing.frames)
        frame=first+i
        for id,b in state.branches.items():
            update(asset.branches[id],b.start,(b.extension if b.extension>0 else .0001,1,b.thickness),
                   b.extension>0,frame,asset.depth)
        for id,l in state.leaves.items():
            scale=l.scale if l.scale>0 else .0001
            update(asset.leaves[id],l.anchor,(scale,1,scale),l.scale>0,frame,asset.depth-.015)
    for obj in objects:
        _interpolate_keys(obj)
    return first+timing.frames-1


def animate_daylight(backdrop,timing=Growth(),*,first=1):
    """Animate a unique copy of a flat emission backdrop material."""
    if type(first) is not int or first<1:
        raise ValueError("first must be a positive integer")
    if not backdrop.data.materials:
        raise ValueError("backdrop requires an emission material")
    mat=backdrop.data.materials[0].copy()
    backdrop.data.materials[0]=mat
    node=next((n for n in mat.node_tree.nodes if n.type=="EMISSION"),None)
    if node is None:
        raise ValueError("backdrop requires an emission node")
    color=node.inputs["Color"]
    for i in range(timing.frames):
        color.default_value=(*daylight_color(i/timing.frames),1)
        color.keyframe_insert(data_path="default_value",frame=first+i)
    for curve in mat.node_tree.animation_data.action.fcurves:
        for key in curve.keyframe_points:
            key.interpolation="LINEAR"
    return first+timing.frames-1
