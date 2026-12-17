"""Nine-second two-character cup exchange; Blender 4.0.2 target."""
import argparse
import sys
from pathlib import Path
import bpy

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"python"))
from warli_animation.blender_assets import create_village
from warli_animation.characters import create_character,create_elder
from warli_animation.cameras import create_orthographic_camera
from warli_animation.exchange import Exchange,create_exchange_props,animate_exchange


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--preview",action="store_true")
    parser.add_argument("--resolution",type=int,default=50)
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    if not 1<=args.resolution<=100:
        parser.error("resolution must be 1–100")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    village=create_village(parent=scene.collection)
    for label,shift in (("House.0",-3.2),("House.1",-2.3),("Tree",.4)):
        for obj in village.children[label].all_objects:
            obj.location.x+=shift
    for obj in village.objects:
        if obj.name.startswith("Hill."):
            obj.hide_render=True
    elder=create_elder(parent=scene.collection)
    boy=create_character(parent=scene.collection,height=1.4)
    props=create_exchange_props(parent=scene.collection)
    config=Exchange()
    scene.frame_start=1
    scene.frame_end=animate_exchange(elder,boy,props,config,origin=(-3,-.1,-2))
    create_orthographic_camera(scene,location=(-2.43,-15,-1.06),scale=3.9)
    scene.render.fps=config.fps
    scene.render.engine="CYCLES"
    scene.cycles.samples=8
    scene.cycles.use_denoising=False
    scene.view_settings.view_transform="Standard"
    scene.render.resolution_x,scene.render.resolution_y=1920,1080
    scene.render.resolution_percentage=args.resolution
    scene.render.image_settings.file_format="PNG"
    out=ROOT/"renders"/("exchange_preview" if args.preview else "exchange_frames")
    out.mkdir(parents=True,exist_ok=True)
    if args.preview:
        for frame in (1,25,43,54,64,81,100,119,133,146,167,185,198,216):
            scene.frame_set(frame)
            scene.render.filepath=str(out/f"frame_{frame:04d}.png")
            bpy.ops.render.render(write_still=True)
    else:
        scene.frame_set(1)
        scene.render.filepath=str(out/"frame_")
        bpy.ops.render.render(animation=True)


if __name__=="__main__":
    main()
