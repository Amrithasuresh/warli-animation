# Lesson 5 — Walking with planted feet

## Goal
Six seconds, 24 fps, 144 frames, four cycles of 36 frames. C01 walks right through the existing village while an orthographic camera tracks horizontal motion. This is an SH002 practice shot, not final cinematography.

## Why inverse kinematics?
Forward kinematics computes a foot from joint angles. Inverse kinematics computes angles from a desired foot position. A planted foot must remain stationary in world coordinates even while the root moves. We solve a two-link triangle using the cosine rule, then subtract the authored rest angles of each leg. The ankle counter-rotates to keep the foot horizontal. No Blender IK constraints or external packages are needed.

## Timing and units
Time t=(frame-1)/36 is measured in cycles. Stride is distance per full cycle in normalized body heights, not per step. The example uses .30 and height 1.4. Root X= stride*t; root Z=-.055-.012*cos(4*pi*t). The negative offset bends the legs and leaves reach for the stride. The two feet are half a cycle apart. Each has a fixed stance anchor for half a cycle, then a smoothstep horizontal swing and sine-squared vertical lift. Arms swing in opposition to their corresponding legs. The final sampled frame is just before the fourth cycle boundary; playback is exactly six seconds.

## Geometry and limitations
The existing frontal rig has outward-facing feet, so this is a stylized lateral walk, not a true side-profile gait. Ankle height .015 matches half the foot stroke thickness. The solver rejects unreachable targets rather than silently stretching legs. Large stride or bob changes may require reducing stride or lowering the root. The ankle is locked at integer rendered frames; linear interpolation between samples can introduce small subframe errors. No heel-toe roll, collision detection or start/stop transitions yet.

## Run
From repository root:
    PYTHONPATH=python python3 -m unittest discover -s tests -v
    blender -b --python-exit-code 1 --python tests/blender_walk_smoke.py
    blender -b --python-exit-code 1 --python examples/05-walking-animation/animate_walk.py -- --preview

Inspect renders/walk_preview/ at frames 1, 10, 19, 28, 72 and 144. Compare feet against the stationary ground and houses rather than the moving screen. The camera leads the boy by .7 scene units and does not follow vertical bob.

## Full render
    blender -b --python-exit-code 1 --python examples/05-walking-animation/animate_walk.py
    ffmpeg -framerate 24 -start_number 1 -i renders/walk_frames/frame_%04d.png -frames:v 144 -c:v libx264 -pix_fmt yuv420p renders/walk.mp4
    xdg-open renders/walk.mp4

Default 960x540; -- --resolution 25 gives 480x270. Fresh background Blender process required. Denoising disabled for builds without OIDN.

## Exercises
Change stride from .30 to .20 and compare travel. Change lift to .025 and inspect swing. Change camera lead to 0. Use chain_endpoint to verify an IK result. Observe how camera tracking makes the background move left even though it is stationary in world coordinates.

## Acceptance
All sampled ankle positions match the mathematical targets; camera X minus root X stays .7. Check 144 frames and six-second video, no visible stance sliding, coherent limbs, stable horizon. Local Blender 4.0.2 render and tests are required before declaring success.
