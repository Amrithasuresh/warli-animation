# Lesson 7 — Stop and notice a seed

## Objective
Five seconds, 120 frames at 24 fps. Walk 0–1.5 s, decelerate 1.5–2.5 s, orient toward seed 2.5–3 s, lean 3–4 s, hold 4–5 s. Practice for SH003, not a final shot.

## Mathematics
stop_distance integrates a speed of .2 body heights/s followed by .2*(1-smoothstep(u)), where u is elapsed braking time in seconds. Distance at rest is .4 body heights. The derivative reaches zero smoothly. The final two steps move one foot at a time to a stable stance. Each swing uses smoothstep horizontally and sine-squared lift vertically. Both ankle targets remain fixed after 2.5 s. IK recomputes the legs as the waist rotates; ankle rotation cancels the accumulated leg rotation.

## Acting
A small waist and neck rotation directs attention toward the seed, then a larger waist and head tilt suggests curiosity. The sign of target_x minus the resting root determines the direction. This is a planar gesture, not true 3D turning or gaze tracking. A one-second hold gives the audience time to read the pose. No facial features are added.

## Run from repository root
    PYTHONPATH=python python3 -m unittest discover -s tests -v
    blender -b --python-exit-code 1 --python tests/blender_stop_smoke.py
    blender -b --python-exit-code 1 --python examples/07-stopping-and-turning/animate_stop.py -- --preview

Inspect renders/stop_preview/. Check that both feet remain stationary after frame 61 and the final pose is held.

## Full render
    blender -b --python-exit-code 1 --python examples/07-stopping-and-turning/animate_stop.py
    ffmpeg -framerate 24 -start_number 1 -i renders/stop_frames/frame_%04d.png -frames:v 120 -c:v libx264 -pix_fmt yuv420p renders/stop.mp4
    xdg-open renders/stop.mp4

Use -- --resolution 25 for faster rendering. Cycles denoising disabled for Blender 4.0.2 builds without OIDN.

## Exercises
Plot stop_distance and estimate its derivative. Compare root position at 2.5 and 5 seconds. Change target_x to -.05 and move the seed to match. Compare the final pose with the neutral pose. Check the feet against world coordinates, not screen coordinates.

## Limitations
Frontal rig, planar orientation only, no collision avoidance or true eye gaze, no physical balance model. Foot lock is sampled at integer frames. Local tests and visual review are required before production use.
