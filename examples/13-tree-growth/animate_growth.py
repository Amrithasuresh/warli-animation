"""Seven-second fixed-camera seedling-to-tree time-lapse; Blender 4.0.2 target."""
import argparse
import sys
from pathlib import Path
import bpy

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"python"))
from warli_animation.blender_assets import polygon, create_house, create_circle, create_line
from warli_animation.cameras import create_orthographic_camera
from warli_animation.growth import (TreeSpec,Growth,generate_tree,create_growing_tree,
                                     animate_growth,animate_daylight)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--preview",action="store_true")
    parser.add_argument("--resolution",type=int,default=50)
    parser.add_argument("--seed",type=int,default=17)
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    if not 1<=args.resolution<=100:
        parser.error("resolution must be 1–100")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    col=scene.collection
    backdrop=polygon("TimeLapseBackdrop",[(-8,-5),(8,-5),(8,5),(-8,5)],
                     collection=col,color="#87462F",depth=1)
    create_house("LeftHouse",(-2.85,-2),.85,parent=col)
    create_house("RightHouse",(2.85,-2),.85,parent=col)
    create_line("Ground",(-5,-2),(5,-2),.027,collection=col)
    bed=create_circle("SeedBed",(0,0),1,collection=col,color="#603323",depth=-.025)
    bed.location=(0,0,-1.985)
    bed.scale=(.28,1,.05)
    tree=generate_tree(TreeSpec(seed=args.seed))
    asset=create_growing_tree(tree,parent=col,origin=(0,-2))
    timing=Growth()
    scene.frame_start=1
    scene.frame_end=animate_growth(asset,timing)
    animate_daylight(backdrop,timing)
    create_orthographic_camera(scene,location=(0,-15,-.22),scale=7.4)
    scene.render.fps=timing.fps
    scene.render.engine="CYCLES"
    scene.cycles.samples=8
    scene.cycles.use_denoising=False
    scene.view_settings.view_transform="Standard"
    scene.render.resolution_x,scene.render.resolution_y=1920,1080
    scene.render.resolution_percentage=args.resolution
    scene.render.image_settings.file_format="PNG"
    out=ROOT/"renders"/("growth_preview" if args.preview else "growth_frames")
    out.mkdir(parents=True,exist_ok=True)
    if args.preview:
        for frame in (1,18,37,54,72,90,108,126,145,168):
            scene.frame_set(frame)
            scene.render.filepath=str(out/f"frame_{frame:04d}.png")
            bpy.ops.render.render(write_still=True)
    else:
        scene.frame_set(1)
        scene.render.filepath=str(out/"frame_")
        bpy.ops.render.render(animation=True)


if __name__=="__main__":
    main()
