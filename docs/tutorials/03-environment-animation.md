# Lesson 3 — Animate the sun and birds

The maintainer reported that lesson 2's animation looks good on Blender 4.0.2. This lesson keeps the same six-second camera move and adds independent asset motion.

## Parent-child transforms
A collection organizes objects but does not itself have a transform. An Empty is an invisible object with location, rotation and scale. Parent the sun disk and rays to one Empty, preserving their world transforms; then move the Empty. Each bird receives its own Empty. Houses, hills and tree remain stationary.

## Timing
Frames 1–144 at 24 fps. Normalized time t=(frame-1)/143 ranges from 0 to 1. Sun Z offset = -1.5 + 1.5*t. Bird X offset = distance*t. Bird Z offset = amplitude*(sin(2*pi*cycles*t+phase)-sin(phase)). Subtracting the initial sine ensures zero starting displacement. Phase staggers the birds. The path is sampled each frame, then keyed with linear interpolation. No wing articulation yet.

## Run from repository root
    PYTHONPATH=python python3 -m unittest discover -s tests -v
    blender -b --python-exit-code 1 --python tests/blender_environment_smoke.py
    blender -b --python-exit-code 1 --python examples/03-environment-animation/animate_environment.py -- --preview

Inspect renders/environment_preview/frame_0001.png, frame_0072.png and frame_0144.png. The sun rises relative to the hills and birds move relative to the houses. Some birds may leave the camera framing. The hills are outlines, not occluding silhouettes; the sun is not masked behind them.

## Full animation
    blender -b --python-exit-code 1 --python examples/03-environment-animation/animate_environment.py
    ffmpeg -framerate 24 -start_number 1 -i renders/environment_frames/frame_%04d.png -frames:v 144 -c:v libx264 -pix_fmt yuv420p renders/environment.mp4
    xdg-open renders/environment.mp4

Default 480x270; pass -- --resolution 50 for 960x540. Run in a fresh Blender process; the script resets the scene. Cycles denoising is disabled. Output is separate from lesson 2.

## Exercises
Change rise to .8, distance to -2, amplitude to .3, or cycles to 1. Compare the resulting motion. Learn why moving a parent preserves the shape of an asset.

## Acceptance
Check 144 frames, six seconds, no detached rays, coherent bird silhouettes and stationary houses. This is a practice shot, not final art. Tests and render require local verification; no wing flapping, horizon occlusion, sound or final cultural review yet.
