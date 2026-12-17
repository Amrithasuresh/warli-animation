# Lesson 1 — Draw a village with Python

## Setup (Linux/macOS)
Install Git, Python 3.11+ and Blender 4.0.2 (static render confirmed by maintainer; newer versions require verification). Ensure blender is on PATH (or use its full executable path).

    git clone https://github.com/Amrithasuresh/warli-animation.git
    cd warli-animation
    git switch feat/geometric-assets
    PYTHONPATH=python python3 -m unittest discover -s tests -v
    blender -b --python-exit-code 1 --python tests/blender_smoke.py
    blender -b --python-exit-code 1 --python examples/01-village-sunrise/build_village.py

The final command should produce renders/village.png. Run in a fresh background process: the example resets the Blender session. No additional pip dependencies are required. Ordinary Python cannot import bpy unless separately installed.

## Coordinates
A point (x,z) is horizontal and vertical position. Blender stores (x,y,z); we use y for depth. Camera at (0,-15,0) looks toward +Y. A mesh is vertices plus faces; a collection groups related objects.

## Circle
For radius r and angle a, x=cx+r*cos(a), z=cz+r*sin(a). Divide a full turn (2*pi radians) into 64 angles to approximate a circle. No duplicate endpoint is needed because the mesh face closes the polygon.

## Triangle
Three noncollinear vertices form one face. The cross product of two edges gives twice the signed area; zero means no area.

## Line
A line has no visible thickness by itself. Compute its direction (dx,dz), length L=sqrt(dx^2+dz^2), and perpendicular (-dz/L,dx/L). Offset both endpoints by half the desired width on each side to create a rectangle.

## From geometry to Blender
geometry.py returns lists of points. blender_assets.py maps points to 3D vertices, creates a mesh and assigns an emission material. Emission gives a flat color without lighting. Each house is several strokes grouped into a collection; trees use branches and circular leaf clusters. create_village combines four houses, one tree, one sun, four birds, hills and a ground line.

## Exercises
1. Change the circle segment count from 64 to 8 and inspect the shape.
2. Change a house size from 1.5 to 2.0; observe how its proportions remain constant.
3. Move a bird by changing its center coordinates.
4. Add a second tree with a unique name.
5. Run tests after changes; compare the still render with the style guide.

## Troubleshooting
The Cycles example disables denoising to support Linux builds without OpenImageDenoise. If you see an OIDN error, update your checkout or set scene.cycles.use_denoising = False.
ModuleNotFoundError for bpy: run the script with Blender, not system Python. Missing warli_animation: run from repository root and set PYTHONPATH=python for unit tests. Black or missing render: inspect camera orientation, scene collection and render logs. If blender is not found, use the executable's full path.

## Limitations
This is a static prototype, not SH001's six-second animation. Mesh strokes have square ends; no handmade texture, character rig, camera keyframes or cultural review yet. Visual quality requires human review.
