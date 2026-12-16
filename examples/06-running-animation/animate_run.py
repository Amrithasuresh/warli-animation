"""Six-second C01 walk-run-walk; Blender 4.0.2."""
import argparse
import sys
from pathlib import Path
import bpy

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"python"))
from warli_animation.blender_assets import create_village
from warli_animation.characters import create_character
from warli_animation.cameras import create_orthographic_camera
from warli_animation.locomotion import RunTransition, animate_transition, camera_follow_sampled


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
    config = RunTransition()
    scene.frame_start = 1
    scene.frame_end = animate_transition(boy,config)
    camera = create_orthographic_camera(scene,location=(0,-15,-.65),scale=8)
    camera_follow_sampled(camera,boy,last=scene.frame_end)
    scene.render.fps = 24
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 8
    scene.cycles.use_denoising = False
    scene.view_settings.view_transform = "Standard"
    scene.render.resolution_x,scene.render.resolution_y = 1920,1080
    scene.render.resolution_percentage = args.resolution
    scene.render.image_settings.file_format = "PNG"
    out = ROOT/"renders"/("run_preview" if args.preview else "run_frames")
    out.mkdir(parents=True,exist_ok=True)
    if args.preview:
        for frame in (1,25,49,61,85,121,144):
            scene.frame_set(frame)
            scene.render.filepath = str(out/f"frame_{frame:04d}.png")
            bpy.ops.render.render(write_still=True)
    else:
        scene.frame_set(1)
        scene.render.filepath = str(out/"frame_")
        bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    main()
