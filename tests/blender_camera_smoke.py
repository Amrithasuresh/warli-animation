"""Verify evaluated camera keyframes in Blender 4.0.2."""
import sys
from pathlib import Path
import bpy
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "python"))
from warli_animation.cameras import create_orthographic_camera, horizontal_pan, linear_position

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
camera = create_orthographic_camera(scene)
horizontal_pan(camera, -2, 2)
assert scene.camera == camera
assert camera.data.type == "ORTHO"
for frame in (1, 72, 144):
    scene.frame_set(frame)
    assert abs(camera.location.x - linear_position(-2, 2, frame, 1, 144)) < 1e-5
    assert abs(camera.location.y + 15) < 1e-5
    assert abs(camera.location.z) < 1e-5
print("Camera smoke test passed")
