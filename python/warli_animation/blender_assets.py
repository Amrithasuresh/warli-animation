"""Blender mesh adapter and reusable Warli-inspired asset factories."""
import bpy
from math import cos, sin, tau
from .geometry import circle, triangle, line, positive

WHITE = "#F5EAD5"
EARTH = "#87462F"


def material(hex_color):
    """Convert sRGB hex to linear RGB for a flat emission shader."""
    name = "Warli_" + hex_color
    existing = bpy.data.materials.get(name)
    if existing:
        return existing
    rgb = [int(hex_color[i:i+2], 16)/255 for i in (1,3,5)]
    rgb = [v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4 for v in rgb]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    nodes.clear()
    emission = nodes.new("ShaderNodeEmission")
    emission.inputs["Color"].default_value = (*rgb, 1)
    output = nodes.new("ShaderNodeOutputMaterial")
    mat.node_tree.links.new(emission.outputs[0], output.inputs["Surface"])
    return mat


def polygon(name, points, *, collection, color=WHITE, depth=0):
    """Map (x,z) points into Blender (x,y,z) and link one mesh."""
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([(x,depth,z) for x,z in points], [], [tuple(range(len(points)))])
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    obj.data.materials.append(material(color))
    return obj


def create_circle(name, center, radius, *, collection, **kwargs):
    return polygon(name, circle(center,radius), collection=collection, **kwargs)


def create_triangle(name, a,b,c, *, collection, **kwargs):
    return polygon(name, triangle(a,b,c), collection=collection, **kwargs)


def create_line(name, a,b,width, *, collection, **kwargs):
    return polygon(name, line(a,b,width), collection=collection, **kwargs)


def group(name, parent):
    col = bpy.data.collections.new(name)
    parent.children.link(col)
    return col


def strokes(name, points, width, collection):
    for i,(a,b) in enumerate(zip(points,points[1:])):
        create_line(f"{name}.{i}",a,b,width,collection=collection)


def create_house(name, origin, size, *, parent):
    """Outlined house, roof and doorway; origin is ground center."""
    positive(size,"size")
    col = group(name,parent)
    x,z = origin
    def p(a,b): return (x+a*size,z+b*size)
    w=.035*size
    strokes("wall",[p(-.5,0),p(-.5,.65),p(.5,.65),p(.5,0),p(-.5,0)],w,col)
    strokes("roof",[p(-.65,.65),p(0,1.1),p(.65,.65),p(-.65,.65)],w,col)
    strokes("door",[p(-.13,0),p(-.13,.38),p(.13,.38),p(.13,0)],w,col)
    return col


def create_tree(name, origin, size, *, parent):
    """Branching tree with geometric leaf clusters."""
    positive(size,"size")
    col=group(name,parent)
    x,z=origin
    def p(a,b): return (x+a*size,z+b*size)
    create_line("trunk",p(0,0),p(0,.95),.055*size,collection=col)
    for i,(a,b) in enumerate([(-.38,.8),(.4,.95),(-.15,1.18),(.18,1.15)]):
        create_line(f"branch.{i}",p(0,.5+i*.1),p(a,b),.025*size,collection=col)
        create_circle(f"leaf.{i}",p(a,b),.15*size,collection=col)
    return col


def create_sun(name, center, radius, *, parent):
    positive(radius,"radius")
    col=group(name,parent)
    x,z=center
    create_circle("disk",center,radius,collection=col)
    for i in range(16):
        a=tau*i/16
        def p(r): return (x+r*cos(a),z+r*sin(a))
        create_line(f"ray.{i}",p(radius*1.15),p(radius*1.45),radius*.08,collection=col)
    return col


def create_bird(name, center, size, *, parent):
    positive(size,"size")
    col=group(name,parent)
    x,z=center
    def p(a,b): return (x+a*size,z+b*size)
    strokes("wings",[p(-1,0),p(-.5,.3),p(0,0),p(.5,.3),p(1,0)],.08*size,col)
    return col


def create_village(*, parent):
    """Create a deterministic static village; no camera or rendering."""
    col=group("Village",parent)
    polygon("Background",[(-12,-6),(12,-6),(12,6),(-12,6)],collection=col,color=EARTH,depth=1)
    for i,x in enumerate((-5,-2.7,2.5,5)):
        create_house(f"House.{i}",(x,-2),1.5, parent=col)
    create_tree("Tree",(0,-2),2.4,parent=col)
    create_sun("Sun",(0,2.6),.55,parent=col)
    for i,(x,z) in enumerate([(-5,2),(-4,2.4),(4,2),(5,2.4)]):
        create_bird(f"Bird.{i}",(x,z),.22,parent=col)
    for i,x in enumerate((-5,0,5)):
        strokes(f"Hill.{i}",[(x-2.5,.1),(x,1.5),(x+2.5,.1)],.035,col)
    strokes("Ground",[(-9,-2),(9,-2)],.035,col)
    return col
