import sys
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"python"))
from warli_animation.characters import create_character,create_elder,JOINTS
from warli_animation.interactions import joint_position,grip_position
from warli_animation.exchange import (Exchange, create_exchange_props, animate_exchange,
    exchange_sample, ELDER, BOY, GIVER_GRIP, RECEIVER_GRIP, LIP, DROPLETS, spout_at)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
elder=create_elder(parent=scene.collection)
boy=create_character(parent=scene.collection)
props=create_exchange_props(parent=scene.collection)
assert elder.root.name=="C02.root" and boy.root.name=="C01.root"
assert bpy.data.objects.get("C02.head.bun") is not None
assert bpy.data.objects.get("C01.head.bun") is None
first=11
origin=(-3,-.1,-2)
last=animate_exchange(elder,boy,props,Exchange(),first=first,origin=origin)
assert last==first+215


def check_xz(position,point):
    assert abs(position.x-origin[0]-point[0])<1e-5
    assert abs(position.z-origin[2]-point[1])<1e-5


for frame in range(first,last+1):
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    t=(frame-first)/24
    s=exchange_sample(t)
    check_xz(props.cup.matrix_world.translation,s.cup)
    lip=props.cup.matrix_world @ Vector((LIP[0],0,LIP[1]))
    check_xz(lip,spout_at(t))
    for actor,placement,pose,side,grip,states in (
        (elder,ELDER,s.elder,"R",GIVER_GRIP,("giver","shared")),
        (boy,BOY,s.boy,"L",RECEIVER_GRIP,("shared","receiver"))):
        wrist=actor.joints["wrist_"+side].matrix_world.translation
        check_xz(wrist,placement.world(joint_position(pose,"wrist_"+side)))
        if s.owner in states:
            grip_world=props.cup.matrix_world @ Vector((grip[0],0,grip[1]))
            assert abs(wrist.x-grip_world.x)<1e-5
            assert abs(wrist.z-grip_world.z)<1e-5
        for foot in ("L","R"):
            check_xz(actor.joints["ankle_"+foot].matrix_world.translation,
                     placement.world((JOINTS["hip_"+foot][1][0],.015)))
            assert actor.joints["knee_"+foot].matrix_world.translation.z >= origin[2]+.009*placement.height-1e-5
    if s.shoulder_contact:
        assert (elder.joints["wrist_R"].matrix_world.translation -
                boy.joints["shoulder_L"].matrix_world.translation).length<1e-5
    for obj,d in zip(props.drops,DROPLETS):
        p=d.position(t)
        assert obj.hide_render==(p is None)
        if p is not None:
            check_xz(obj.location,p)
    assert props.wet.hide_render==(s.wetness==0)

print("Exchange smoke test passed")
