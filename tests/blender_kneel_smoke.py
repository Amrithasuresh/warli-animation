import sys
from pathlib import Path
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"python"))
from warli_animation.characters import create_character, JOINTS
from warli_animation.postures import animate_kneel

bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
boy=create_character(parent=scene.collection,origin=(-3,-2),height=1.4)
assert animate_kneel(boy)==144
for frame in range(1,145):
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    for side in ("L","R"):
        ankle=boy.joints["ankle_"+side].matrix_world.translation
        knee=boy.joints["knee_"+side].matrix_world.translation
        assert abs(ankle.x-(-3+1.4*JOINTS["hip_"+side][1][0]))<1e-5
        assert abs(ankle.z-(-2+1.4*.015))<1e-5
        assert knee.z>=-2+1.4*.009-1e-5
        if side=="R" and 73<=frame<=97:
            assert abs(knee.z-(-2+1.4*.009))<1e-5
print("Kneel smoke test passed")
