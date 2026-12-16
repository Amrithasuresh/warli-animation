"""Six-second village with independent sun, bird and camera movement."""
import argparse
import sys
from pathlib import Path
import bpy

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"python"))
from warli_animation.blender_assets import create_village
from warli_animation.cameras import create_orthographic_camera, horizontal_pan, frame_count
from warli_animation.environment import animate_sun, animate_bird


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview",action="store_true")
    parser.add_argument("--resolution",type=int,default=25)
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    if not 1 <= args.resolution <= 100:
        parser.error("resolution must be 1–100")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    village = create_village(parent=scene.collection)
    bpy.context.view_layer.update()
    scene.frame_start = 1
    scene.frame_end = frame_count(6,24)
    scene.render.fps = 24
    camera = create_orthographic_camera(scene)
    horizontal_pan(camera,-2,2,last=scene.frame_end)
    animate_sun(village.children["Sun"],rise=1.5)
    for i in range(4):
        animate_bird(village.children[f"Bird.{i}"],distance=1.6+i*.2,phase=i*.7)
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 8
    scene.cycles.use_denoising = False
    scene.view_settings.view_transform = "Standard"
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = args.resolution
    scene.render.image_settings.file_format = "PNG"
    out = ROOT/"renders"/("environment_preview" if args.preview else "environment_frames")
    out.mkdir(parents=True,exist_ok=True)
    if args.preview:
        for frame in (1,72,144):
            scene.frame_set(frame)
            scene.render.filepath = str(out/f"frame_{frame:04d}.png")
            bpy.ops.render.render(write_still=True)
    else:
        scene.frame_set(1)
        scene.render.filepath = str(out/"frame_")
        bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    main()
