import sys
from pathlib import Path
import bpy
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "python"))
from warli_animation.blender_assets import create_circle
from warli_animation.characters import create_character
from warli_animation.carrying import Carry, animate_carry, carry_sample, carry_foot
from warli_animation.cameras import create_orthographic_camera
from warli_animation.locomotion import camera_follow_sampled
from warli_animation.manipulation import detach_prop

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
boy = create_character(parent=scene.collection, origin=(-3, -2), height=1.4)
boy.root.location.y = -.1
seed = create_circle("Seed", (0, 0), .035, collection=scene.collection)
config = Carry()
first = 11  # Check that actions work at an offset on the timeline.
last = animate_carry(boy, seed, config, first=first)
assert last == first + 143
assert seed.parent == boy.joints["wrist_R"]
assert seed.animation_data is None
camera = create_orthographic_camera(scene)
camera_follow_sampled(camera, boy, first=first, last=last, lead=.2)

for frame in range(first, last+1):
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    t = (frame-first)/config.fps
    _, _, (x,z), state = carry_sample(t, config)
    assert state == "held"
    position = seed.matrix_world.translation
    wrist = boy.joints["wrist_R"].matrix_world.translation
    assert abs(position.x - (-3+1.4*x)) < 1e-5
    assert abs(position.z - (-2+1.4*z)) < 1e-5
    assert abs(position.x-wrist.x) < 1e-5
    assert abs(position.z-wrist.z) < 1e-5
    assert abs(position.y-wrist.y+.02) < 1e-5
    for side in ("L", "R"):
        fx,fz,_ = carry_foot(t,side,config)
        ankle = boy.joints["ankle_"+side].matrix_world.translation
        assert abs(ankle.x-(-3+1.4*fx)) < 1e-5
        assert abs(ankle.z-(-2+1.4*fz)) < 1e-5
    assert abs(camera.location.x-boy.root.location.x-.2) < 1e-5

before = seed.matrix_world.copy()
detach_prop(seed)
bpy.context.view_layer.update()
assert seed.parent is None
assert (seed.matrix_world.translation-before.translation).length < 1e-5
print("Carry smoke test passed")
