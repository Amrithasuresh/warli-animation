import sys
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"python"))
from warli_animation.characters import create_character, JOINTS
from warli_animation.planting import (Plant, plant_sample, create_planting_props,
    animate_plant, DROPLETS, SPOUT, spout_at)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
boy = create_character(parent=scene.collection,origin=(-3,-2),height=1.4)
boy.root.location.y = -.1
props = create_planting_props(parent=scene.collection)
config = Plant()
first = 11
last = animate_plant(boy,props,config,first=first)
assert last == first+191


def assert_xz(position, expected):
    x,z = expected
    assert abs(position.x-(-3+1.4*x)) < 1e-5
    assert abs(position.z-(-2+1.4*z)) < 1e-5


for frame in range(first,last+1):
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    t = (frame-first)/config.fps
    s = plant_sample(t)
    wrist = boy.joints["wrist_R"].matrix_world.translation
    assert_xz(wrist,s.wrist)
    assert_xz(props.seed.location,s.seed)
    assert_xz(props.pot.matrix_world.translation,s.pot)
    assert props.seed.hide_render == (s.seed_state=="covered")
    assert props.seed.hide_viewport == props.seed.hide_render
    lip = props.pot.matrix_world @ Vector((SPOUT[0],0,SPOUT[1]))
    assert_xz(lip,spout_at(t))
    for side in ("L","R"):
        assert_xz(boy.joints["ankle_"+side].matrix_world.translation,
                  (JOINTS["hip_"+side][1][0],.015))
    for obj,drop in zip(props.drops,DROPLETS):
        point = drop.position(t)
        assert obj.hide_render == (point is None)
        assert obj.hide_viewport == obj.hide_render
        if point is not None:
            assert_xz(obj.location,point)
    assert props.hole.hide_render == (s.hole==0)
    assert props.cover.hide_render == (s.cover==0)
    assert props.wet.hide_render == (s.wetness==0)
    assert abs(props.wet.scale.x - 1.4*.092*max(.001,s.wetness)) < 1e-5

print("Planting smoke test passed")
