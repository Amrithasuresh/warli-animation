"""Five-second C01 stop and notice; Blender 4.0.2."""
import argparse
import sys
from pathlib import Path
import bpy

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"python"))
from warli_animation.blender_assets import create_village, polygon
from warli_animation.characters import create_character
from warli_animation.cameras import create_orthographic_camera
from warli_animation.locomotion import camera_follow_sampled
from warli_animation.actions import StopNotice, animate_stop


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
    config = StopNotice()
    sx = -3+1.4*config.target_x
    polygon("Seed",[(sx-.055,-1.97),(sx,-1.91),(sx+.055,-1.97),(sx,-1.99)],collection=scene.collection,depth=-.12)
    scene.frame_start = 1
    scene.frame_end = animate_stop(boy,config)
    camera = create_orthographic_camera(scene,location=(0,-15,-.65),scale=4.5)
    camera_follow_sampled(camera,boy,last=scene.frame_end)
    scene.render.fps = 24
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 8
    scene.cycles.use_denoising = False
    scene.view_settings.view_transform = "Standard"
    scene.render.resolution_x,scene.render.resolution_y = 1920,1080
    scene.render.resolution_percentage = args.resolution
    scene.render.image_settings.file_format = "PNG"
    out = ROOT/"renders"/("stop_preview" if args.preview else "stop_frames")
    out.mkdir(parents=True,exist_ok=True)
    if args.preview:
        for frame in (1,37,49,61,73,97,120):
            scene.frame_set(frame)
            scene.render.filepath = str(out/f"frame_{frame:04d}.png")
            bpy.ops.render.render(write_still=True)
    else:
        scene.frame_set(1)
        scene.render.filepath = str(out/"frame_")
        bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    main()
