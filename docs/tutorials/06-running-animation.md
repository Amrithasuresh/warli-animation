# Lesson 6 — Walk, run, walk

## Objective
A six-second procedural gait exercise in Blender 4.0.2. Walk for 0–1 seconds, accelerate 1–2, run 2–4, decelerate 4–5, walk 5–6. No new dependencies.

## Mathematics
run_weight uses smoothstep u²(3−2u), with zero slope at the endpoints. Cadence blends from 2/3 to 1.5 cycles per second; speed blends from .20 to .48 body heights per second. Integrating these curves gives continuous phase and distance rather than resetting the cycle or teleporting the root. phase_time uses bisection to find the time corresponding to a phase.

## Contact and flight
Each foot has a fixed world-space anchor during stance. Duty factor is the fraction of the cycle spent in stance: .5 walking, .36 running. The duty factor and lift are chosen at the beginning of each foot cycle to avoid moving its anchor during a transition. During running, both feet are airborne for part of each cycle. Swing uses smoothstep for horizontal motion and sine squared for vertical lift. The root rises according to the smaller foot lift. This is a stylized kinematic flight, not a gravity simulation.

## Body and arms
The waist leans forward by up to 12 degrees. Rotate the hip offsets by this angle before solving the legs, then subtract the waist rotation from local hip angles. This preserves planted feet despite the leaning torso. Arms swing with greater amplitude and elbow flexion. The ankle counter-rotates to keep the foot horizontal.

## Camera
The earlier camera_follow function assumes constant speed. camera_follow_sampled instead reads every root X key and maintains a fixed .7-unit lead. The camera does not bob vertically.

## Run from repository root
    PYTHONPATH=python python3 -m unittest discover -s tests -v
    blender -b --python-exit-code 1 --python tests/blender_run_smoke.py
    blender -b --python-exit-code 1 --python examples/06-running-animation/animate_run.py -- --preview

Preview frames are in renders/run_preview/. Check the feet, lean, flight and camera.

## Full render
    blender -b --python-exit-code 1 --python examples/06-running-animation/animate_run.py
    ffmpeg -framerate 24 -start_number 1 -i renders/run_frames/frame_%04d.png -frames:v 144 -c:v libx264 -pix_fmt yuv420p renders/run.mp4
    xdg-open renders/run.mp4

Use -- --resolution 25 for faster rendering. Denoising remains disabled for Blender builds without OIDN.

## Exercises
Plot gait_distance and its finite-difference derivative. Compare duty factors .5 and .36. Change camera lead. Inspect the hip and ankle world positions. Keep previous lessons unchanged.

## Limitations
Frontal rig, stylized lateral running, no heel-toe roll or physical dynamics, no collision avoidance, no start from rest or stop at rest. Contact changes are scheduled per foot cycle rather than instantaneously. Integer-frame IK is exact if targets are reachable; subframe interpolation is approximate. Local tests and visual review are required.
