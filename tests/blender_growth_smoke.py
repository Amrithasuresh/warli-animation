import sys
from pathlib import Path
import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"python"))
from warli_animation.blender_assets import polygon
from warli_animation.growth import (TreeSpec,Growth,generate_tree,sample_growth,
    create_growing_tree,animate_growth,daylight_color,animate_daylight)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
tree=generate_tree(TreeSpec())
origin=(2.,-2.)
asset=create_growing_tree(tree,parent=scene.collection,origin=origin)
backdrop=polygon("Backdrop",[(-5,-5),(5,-5),(5,5),(-5,5)],
                 collection=scene.collection,color="#87462F")
original_mat=backdrop.data.materials[0]
timing=Growth()
first=11
last=animate_growth(asset,timing,first=first)
assert last==first+167
assert animate_daylight(backdrop,timing,first=first)==last
assert backdrop.data.materials[0]!=original_mat
node=next(n for n in backdrop.data.materials[0].node_tree.nodes if n.type=="EMISSION")


def check(point, expected):
    assert abs(point.x-origin[0]-expected[0])<1e-5
    assert abs(point.z-origin[1]-expected[1])<1e-5


for frame in range(first,last+1):
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    p=(frame-first)/timing.frames
    state=sample_growth(tree,p)
    for b in tree.branches:
        obj=asset.branches[b.id]
        s=state.branches[b.id]
        assert obj.hide_render==(s.extension==0)
        assert obj.hide_viewport==obj.hide_render
        if s.extension>0:
            check(obj.matrix_world.translation,s.start)
            check(obj.matrix_world @ Vector((b.length,0,0)),s.tip)
    for leaf in tree.leaves:
        obj=asset.leaves[leaf.id]
        s=state.leaves[leaf.id]
        assert obj.hide_render==(s.scale==0)
        assert obj.hide_viewport==obj.hide_render
        if s.scale>0:
            check(obj.matrix_world.translation,s.anchor)
            assert abs(obj.scale.x-s.scale)<1e-5
    for a,b in zip(node.inputs["Color"].default_value,(*daylight_color(p),1.)):
        assert abs(a-b)<1e-5

print("Tree growth smoke test passed")
