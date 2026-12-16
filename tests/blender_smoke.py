"""Run with Blender, not ordinary Python."""
import sys
from pathlib import Path
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"python"))
from warli_animation.blender_assets import create_village
bpy.ops.wm.read_factory_settings(use_empty=True)
village=create_village(parent=bpy.context.scene.collection)
assert len(village.children)==10
assert all(o.type=="MESH" and len(o.data.polygons)>0 for o in village.all_objects)
assert all(len(o.data.materials)==1 for o in village.all_objects)
print("Village smoke test passed")
