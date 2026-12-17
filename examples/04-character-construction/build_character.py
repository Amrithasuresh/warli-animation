"""Render a four-second wave, or four preview stills."""
import argparse
import sys
from pathlib import Path
import bpy

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"python"))
from warli_animation.characters import create_character, animate_wave
from warli_animation.blender_assets import polygon, EARTH, create_line
from warli_animation.cameras import create_orthographic_camera


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview",action="store_true")
    parser.add_argument("--resolution",type=int,default=50)
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    if not 1 <= args.resolution <= 100:
        parser.error("resolution must be 1–100")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    col = scene.collection
    polygon("Background",[(-5,-3),(5,-3),(5,4),(-5,4)],collection=col,color=EARTH,depth=1)
    create_line("Ground",(-3,0),(3,0),.012,collection=col,depth=.1)
    boy = create_character(parent=col,height=1.4)
    animate_wave(boy)
    create_orthographic_camera(scene,location=(0,-15,.72),scale=3.4)
    scene.frame_start,scene.frame_end = 1,96
    scene.render.fps = 24
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 8
    scene.cycles.use_denoising = False
    scene.view_settings.view_transform = "Standard"
    scene.render.resolution_x,scene.render.resolution_y = 1920,1080
    scene.render.resolution_percentage = args.resolution
    scene.render.image_settings.file_format = "PNG"
    out = ROOT/"renders"/("character_preview" if args.preview else "character_frames")
    out.mkdir(parents=True,exist_ok=True)
    if args.preview:
        for frame in (1,24,48,96):
            scene.frame_set(frame)
            scene.render.filepath = str(out/f"frame_{frame:04d}.png")
            bpy.ops.render.render(write_still=True)
    else:
        scene.frame_set(1)
        scene.render.filepath = str(out/"frame_")
        bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    main()
