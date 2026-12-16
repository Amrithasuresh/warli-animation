# Lesson 4 — An articulated Warli boy

## Objective
Construct C01 from circles, opposing triangles and strokes, then wave for four seconds (96 frames at 24 fps). This is an independent exercise, not a film shot. Blender 4.0.2 is the target; no extra Python packages.

## Hierarchy
Root -> waist -> neck -> head; waist -> shoulder -> elbow -> wrist (each side); waist -> hip -> knee -> ankle (each side). There are 16 Empty objects including the root. Meshes are attached in local coordinates, so rotating a joint moves its descendants. Root scale sets overall height. L/R labels refer to screen sides in the neutral frontal pose. The rig uses forward kinematics, not bones or inverse kinematics.

## Mathematics
A planar point (x,z) rotated by angle a becomes (x*cos(a)-z*sin(a), x*sin(a)+z*cos(a)). Blender uses radians and a right-handed 3D coordinate system, so rotation around Y is negative for this convention. The wrist position is the shoulder position plus the rotated upper-arm vector plus the forearm vector rotated by the sum of shoulder and elbow angles. This is why elbow rotation does not move the shoulder.

## Python design
joints.py contains pure rotation and chain calculations, plus Blender adapters imported only when needed. characters.py defines normalized joint offsets and builds meshes using the existing asset factories. Character stores collection, root and named joints. create_character accepts origin and height. set_pose accepts a dictionary of local angles. animate_wave keys shoulder_R and elbow_R at seven frames; clamped Bezier interpolation softens changes.

## Run from repository root
    PYTHONPATH=python python3 -m unittest discover -s tests -v
    blender -b --python-exit-code 1 --python tests/blender_character_smoke.py
    blender -b --python-exit-code 1 --python examples/04-character-construction/build_character.py -- --preview

Inspect renders/character_preview/frame_0001.png, frame_0024.png, frame_0048.png and frame_0096.png. Check shoulder attachment, elbow bend, hand position and unchanged legs. The first and last poses should match.

## Render and encode
    blender -b --python-exit-code 1 --python examples/04-character-construction/build_character.py
    ffmpeg -framerate 24 -start_number 1 -i renders/character_frames/frame_%04d.png -frames:v 96 -c:v libx264 -pix_fmt yuv420p renders/character_wave.mp4
    xdg-open renders/character_wave.mp4

Default resolution 960x540; use -- --resolution 25 for 480x270. The example resets the Blender session; run in background mode. Cycles denoising is disabled for builds without OIDN.

## Exercises
Change height to 1.0 or 2.0. Change shoulder and elbow angles independently. Predict wrist location with chain_endpoint. Add a second character with a unique name and different origin. Experiment with keyframe spacing to change speed.

## Limitations and review
A frontal geometric prototype, not a culturally reviewed final model sheet. No IK, foot locking, joint limits, side view, collision handling or walk cycle yet. Nominal height includes hair; feet are approximate. Tests and visual rendering require local verification. Preserve lesson 3 unchanged.
