# Lesson 8 — Bending, kneeling and standing

## Goal
Six seconds at 24 fps: standing 0–1, bending 1–2, lowering 2–3, holding 3–4, rising 4–5, standing 5–6. This is a posture exercise for SH004, not a final shot.

## Coordinate system
X is screen horizontal, Z is up, Y is depth. All posture dimensions are normalized to character height. Root scale converts these dimensions into scene units. Ground is local Z=0. The ankle center is .015 above ground (half the foot stroke width); the right knee center is .009 above ground (half the limb stroke width).

## Deriving the kneeling pose
Both ankles stay at their initial X coordinates. The right lower leg has length .115. Given the knee and ankle heights, Pythagoras gives the horizontal knee offset sqrt(.115²-(.015-.009)²). Place the right hip .055 behind the knee and use Pythagoras again to compute its height. Subtract the rotated hip offset and waist height to obtain the root position. The left leg is solved using the existing two-link inverse kinematics. The waist leans 20 degrees, with additional neck and head tilt. Ankle counter-rotation keeps the foot horizontal.

## Interpolation
posture(bend, lower) accepts two weights between zero and one. standing_pose(), bending_pose(), kneeling_pose() are convenient presets. posture_sample(t) uses smoothstep to animate the weights, not the final leg angles. Re-solving IK after interpolation preserves the foot anchors. Rising combines both weights back to zero. animate_kneel bakes the resulting pose at each frame.

## Run from repository root
    PYTHONPATH=python python3 -m unittest discover -s tests -v
    blender -b --python-exit-code 1 --python tests/blender_kneel_smoke.py
    blender -b --python-exit-code 1 --python examples/08-kneeling-animation/animate_kneel.py -- --preview

Inspect renders/kneel_preview/. Check the knee touches the ground, feet stay still and the final pose matches the initial pose.

## Full render
    blender -b --python-exit-code 1 --python examples/08-kneeling-animation/animate_kneel.py
    ffmpeg -framerate 24 -start_number 1 -i renders/kneel_frames/frame_%04d.png -frames:v 144 -c:v libx264 -pix_fmt yuv420p renders/kneel.mp4
    xdg-open renders/kneel.mp4

Use -- --resolution 25 for faster rendering. Denoising disabled for Blender 4.0.2 builds without OIDN.

## Exercises
Print standing_pose() and kneeling_pose() and compare the root and joint angles. Plot the root height over time. Use forward kinematics to verify the ankle coordinates. Try a longer hold by adjusting the schedule and duration together.

## Verification and limitations
Three mathematical tests passed before commit in a local Python harness using reconstructed dependency functions and joint offsets; the full repository could not be cloned in that environment. Blender was unavailable, so the integration test and render remain unverified. This is a stylized one-knee pose with fixed feet, not a physical balance simulation. Contact is checked at joint centers with stroke allowances, not mesh collision. Subframe interpolation is approximate. No separate standing-up clip or object handling yet.
