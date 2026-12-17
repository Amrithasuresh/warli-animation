"""Six-second C01 seed pickup; Blender 4.0.2."""
import argparse
import sys
from pathlib import Path
import bpy

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"python"))
from warli_animation.blender_assets import create_village, create_circle
from warli_animation.characters import create_character
from warli_animation.cameras import create_orthographic_camera
from warli_animation.manipulation import Pickup, animate_pickup


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview",action="store_true")
    parser.add_argument("--resolution",type=int,default=50)
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    if not 1 <= args.resolution <= 100:
        parser.error("resolution must be 1–100")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    create_village(parent=scene.collection)
    boy = create_character(parent=scene.collection,origin=(-3,-2),height=1.4)
    boy.root.location.y = -.1
    config = Pickup()
    seed = create_circle('Seed',(0,0),.035,collection=scene.collection,color='#E6D6B9')
    scene.frame_start = 1
    scene.frame_end = animate_pickup(boy,seed,config)
    create_orthographic_camera(scene,location=(-2.8,-15,-1.15),scale=4.5)
    scene.render.fps = 24
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 8
    scene.cycles.use_denoising = False
    scene.view_settings.view_transform = "Standard"
    scene.render.resolution_x,scene.render.resolution_y = 1920,1080
    scene.render.resolution_percentage = args.resolution
    scene.render.image_settings.file_format = "PNG"
    out = ROOT/"renders"/("pickup_preview" if args.preview else "pickup_frames")
    out.mkdir(parents=True,exist_ok=True)
    if args.preview:
        for frame in (1,25,49,61,73,97,121,144):
            scene.frame_set(frame)
            scene.render.filepath = str(out/f"frame_{frame:04d}.png")
            bpy.ops.render.render(write_still=True)
    else:
        scene.frame_set(1)
        scene.render.filepath = str(out/"frame_")
        bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    main()
