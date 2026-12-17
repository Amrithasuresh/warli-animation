import sys
from pathlib import Path
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"python"))
from warli_animation.blender_assets import create_village
from warli_animation.environment import animate_sun, animate_bird, flight_offset

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
village = create_village(parent=scene.collection)
bpy.context.view_layer.update()
sun = village.children["Sun"]
disk = next(o for o in sun.objects if o.name.startswith("disk"))
before = disk.matrix_world.translation.copy()
root = animate_sun(sun)
bird = animate_bird(village.children["Bird.0"])
for frame in (1,72,144):
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    t = (frame-1)/143
    assert abs(root.location.z - (-1.5+1.5*t)) < 1e-5
    assert abs(disk.matrix_world.translation.z-before.z-root.location.z) < 1e-5
    x,z = flight_offset(t,2)
    assert abs(bird.location.x-x) < 1e-5
    assert abs(bird.location.z-z) < 1e-5
print("Environment smoke test passed")
