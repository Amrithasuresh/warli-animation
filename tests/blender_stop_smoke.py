import sys
from pathlib import Path
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"python"))
from warli_animation.characters import create_character
from warli_animation.cameras import create_orthographic_camera
from warli_animation.locomotion import camera_follow_sampled
from warli_animation.actions import animate_stop, stop_foot

bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
boy=create_character(parent=scene.collection,origin=(-3,-2),height=1.4)
assert animate_stop(boy)==120
camera=create_orthographic_camera(scene)
camera_follow_sampled(camera,boy,last=120)
for frame in range(1,121):
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    for side in ("L","R"):
        x,z=stop_foot((frame-1)/24,side)
        ankle=boy.joints["ankle_"+side].matrix_world.translation
        assert abs(ankle.x-(-3+1.4*x))<1e-5
        assert abs(ankle.z-(-2+1.4*z))<1e-5
    assert abs(camera.location.x-boy.root.location.x-.7)<1e-5
print("Stop smoke test passed")
