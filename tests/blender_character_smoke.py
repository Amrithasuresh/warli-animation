import sys
from pathlib import Path
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"python"))
from warli_animation.characters import create_character, animate_wave, JOINTS
from warli_animation.joints import chain_endpoint

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
boy = create_character(parent=scene.collection,height=1)
assert len(boy.joints) == len(JOINTS)+1
for label,(parent,offset) in JOINTS.items():
    assert boy.joints[label].parent == boy.joints[parent]
animate_wave(boy)
for frame,a,b in [(1,0,0),(24,65,80),(48,65,100),(96,0,0)]:
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    shoulder = boy.joints["shoulder_R"].matrix_world.translation
    wrist = boy.joints["wrist_R"].matrix_world.translation
    expected = chain_endpoint((shoulder.x,shoulder.z),[(.035,-.16),(0,-.14)],[a,b])
    assert abs(wrist.x-expected[0]) < 1e-5
    assert abs(wrist.z-expected[1]) < 1e-5
print("Character smoke test passed")
