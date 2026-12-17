import sys
from pathlib import Path
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"python"))
from warli_animation.characters import create_character
from warli_animation.blender_assets import create_circle
from warli_animation.manipulation import animate_pickup, pickup_sample, attach_prop, detach_prop

bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
boy=create_character(parent=scene.collection,origin=(-3,-2),height=1.4)
seed=create_circle("Seed",(0,0),.025,collection=scene.collection)
assert animate_pickup(boy,seed)==144
for frame in range(1,145):
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    _,_,(x,z),state=pickup_sample((frame-1)/24)
    assert abs(seed.location.x-(-3+1.4*x))<1e-5
    assert abs(seed.location.z-(-2+1.4*z))<1e-5
    if state=="held":
        wrist=boy.joints["wrist_R"].matrix_world.translation
        assert abs(seed.location.x-wrist.x)<1e-5
        assert abs(seed.location.z-wrist.z)<1e-5
prop=create_circle("AttachmentTest",(0,0),.02,collection=scene.collection)
prop.location=(1,0,2)
bpy.context.view_layer.update()
before=prop.matrix_world.copy()
attach_prop(prop,boy.joints["wrist_R"])
bpy.context.view_layer.update()
assert (prop.matrix_world.translation-before.translation).length<1e-5
detach_prop(prop)
bpy.context.view_layer.update()
assert prop.parent is None
assert (prop.matrix_world.translation-before.translation).length<1e-5
print("Pickup smoke test passed")
