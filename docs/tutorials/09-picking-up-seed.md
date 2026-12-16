# Lesson 9 — Picking up and examining a seed

## Goal
Six seconds, 144 frames at 24 fps. Notice 0–1, crouch 1–2, reach 2–3, grasp and lift 3–4, rise 4–5, examine 5–6. This is a practice shot for SH004/SH005.

## Hand inverse kinematics
A shoulder, elbow and wrist form a two-link chain just like a hip, knee and ankle. hand_angles reuses solve_leg with arm offsets. The solver returns absolute upper-arm rotation and relative elbow rotation; subtract waist rotation to obtain the local shoulder angle. Use forward kinematics to verify the wrist reaches its target.

## Reach and posture
The shallow Lesson 8 kneel cannot reliably reach the ground with the current arm proportions. This exercise uses a deeper 60-degree forward crouch, with both ankles fixed. It is not a knee-contact pose. The seed is at (.38,.025) in normalized coordinates. Root displacement and lean interpolate smoothly; leg IK maintains foot anchors. The hand moves from its rest position to the seed, then toward a shoulder-relative carrying position. During examination the hand rises further.

## Object ownership
Before 3 seconds the seed is in state ground, after that it is held. At the transition the wrist and seed coincide in X/Z. The example bakes the prop position at every frame instead of changing Blender parenting mid-animation. This makes random frame access deterministic. A slight Y offset keeps the prop visible. attach_prop and detach_prop are separate immediate operations preserving world transforms for unanimated props; they are not animated constraint switches. There is no release event in this shot.

## Run
    PYTHONPATH=python python3 -m unittest discover -s tests -v
    blender -b --python-exit-code 1 --python tests/blender_pickup_smoke.py
    blender -b --python-exit-code 1 --python examples/09-picking-up-seed/animate_pickup.py -- --preview
    blender -b --python-exit-code 1 --python examples/09-picking-up-seed/animate_pickup.py
    ffmpeg -framerate 24 -start_number 1 -i renders/pickup_frames/frame_%04d.png -frames:v 144 -c:v libx264 -pix_fmt yuv420p renders/pickup.mp4
    xdg-open renders/pickup.mp4

Preview files are in renders/pickup_preview. Use -- --resolution 25 for faster rendering. Denoising remains disabled for Blender 4.0.2 builds without OIDN.

## Exercises
Print pickup_sample(2.9), pickup_sample(3), pickup_sample(3.1). Compare wrist and prop coordinates. Draw the ownership state diagram. Explain why world-space baking avoids parenting discontinuities. Try changing the carry offset, checking reachability before rendering.

## Verification and limitations
An independent Python numerical harness checked arm targets and leg reach/knee clearance before commit using reconstructed equations. The actual repository test suite and Blender integration test were not executed. No finger rig, physical grasp, collision simulation or animated release. The prop follows wrist translation, not rotation. This is a stylized planar crouch, not a production shot.
