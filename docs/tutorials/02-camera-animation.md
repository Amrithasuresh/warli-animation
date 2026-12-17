# Lesson 2 — Six-second camera movement

## Prerequisites
Complete lesson 1. Blender 4.0.2 with Python 3.12.3 on the host successfully rendered the static village after disabling Cycles denoising (maintainer report). Camera code targets Blender 4.0.2's action.fcurves API; newer versions need verification. No pip packages are required. Use a fresh background Blender process because examples reset the scene.

## Run tests and preview
From the repository root on the feature branch:

    PYTHONPATH=python python3 -m unittest discover -s tests -v
    blender -b --python-exit-code 1 --python tests/blender_camera_smoke.py
    blender -b --python-exit-code 1 --python examples/02-camera-animation/animate_camera.py -- --preview

Inspect renders/camera_preview/frame_0001.png, frame_0072.png and frame_0144.png. Objects should shift left in the picture as the camera moves right. The village is deliberately stationary.

## Keyframes and interpolation
At frame 1 the camera is (-2,-15,0); at frame 144 it is (2,-15,0). X changes, Y and Z remain fixed. The camera looks along +Y. Orthographic projection keeps object sizes constant. This is a lateral camera translation, technically a truck rather than a rotational pan. We retain horizontal_pan as a convenient API name.

A keyframe records a property at a specified frame. Linear interpolation computes x = -2 + 4*(frame-1)/143. There are 143 intervals between 144 sampled frames; playback at 24 fps lasts exactly six seconds. Blender stores keyframes in F-curves, one curve per location component.

## Full render and encode
    blender -b --python-exit-code 1 --python examples/02-camera-animation/animate_camera.py
    ffmpeg -framerate 24 -start_number 1 -i renders/camera_frames/frame_%04d.png -frames:v 144 -c:v libx264 -pix_fmt yuv420p renders/village_animation.mp4
    xdg-open renders/village_animation.mp4

Default resolution is 480x270 (25%). Use -- --resolution 50 for 960x540. FFmpeg is optional for PNG rendering, required for the MP4 command. Install via your OS package manager if missing. Use a clean output directory when changing settings; reruns overwrite matching PNG files. Preview files are separate from full frames.

## Exercises
Change the start/end X coordinates to -1 and 1; compare speed. Reverse the coordinates to reverse movement. Change orthographic scale to see framing changes. Try a vertical translation using animate_translation with changing Z. Run tests after editing.

## Troubleshooting and acceptance
OIDN errors: both examples explicitly disable Cycles denoising. No GPU is required. Check three preview images before rendering all 144 frames. Acceptance: 144 PNGs, six-second MP4, smooth horizontal motion, no black background edges. Camera smoke test and actual animation rendering remain to be verified on Blender 4.0.2. Sun and birds are static until lesson 3; this is not the final SH001.
