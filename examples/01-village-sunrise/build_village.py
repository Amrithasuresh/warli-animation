"""Run in Blender background mode; writes a still preview, not animation."""
import sys
from pathlib import Path
import bpy
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"python"))
from warli_animation.blender_assets import create_village

# Reset only this Blender session. Run in a fresh background process.
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
create_village(parent=scene.collection)
camera_data=bpy.data.cameras.new("VillageCamera")
camera=bpy.data.objects.new("VillageCamera",camera_data)
scene.collection.objects.link(camera)
camera.location=(0,-15,0)
camera.rotation_euler=Vector((0,1,0)).to_track_quat("-Z","Y").to_euler()
camera_data.type="ORTHO"
camera_data.ortho_scale=14
scene.camera=camera
scene.render.engine="CYCLES"
scene.cycles.samples=8
# Flat emission artwork does not require OIDN.
scene.cycles.use_denoising=False
scene.view_settings.view_transform="Standard"
scene.render.resolution_x=1920
scene.render.resolution_y=1080
scene.render.resolution_percentage=50
scene.render.fps=24
scene.render.image_settings.file_format="PNG"
out=ROOT/"renders"
out.mkdir(exist_ok=True)
scene.render.filepath=str(out/"village.png")
bpy.ops.render.render(write_still=True)
