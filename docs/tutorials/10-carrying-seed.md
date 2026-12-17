# Lesson 10 — Carrying the little seed

**Goal:** combine the walking and manipulation lessons. The boy starts in his
seed-inspection pose, takes six alternating steps, stops and raises the seed
again. This is a practice shot, not a change to the approved film's shot list.

## 1. What we are learning

A character does several things at once: its legs walk, its pelvis travels,
its free arm swings, and its other hand keeps hold of an object. Instead of
writing unrelated animations for each body part and overwriting the same
keyframes, we compute a single pose for each frame.

| Time (seconds) | Rendered frames at 24 fps | Action |
|---|---|---|
| 0–0.5 | 1–12 | Feet planted; lower the seed into a carrying pose |
| 0.5–1.25 | 13–30 | Right step; accelerate |
| 1.25–4.25 | 31–102 | Alternate four steps; steady speed |
| 4.25–5 | 103–120 | Last left step; decelerate |
| 5–6 | 121–144 | Feet planted; lift seed for inspection again |

A half-open interval includes its start but excludes its end. Frame 1 means
time 0; frame 144 means 143/24 seconds. The exact mathematical boundary t=6
is useful for composing clips, but is not rendered twice.

## 2. Run the lesson

From the root of your repository, on the development branch:

```bash
git pull --ff-only origin feat/geometric-assets
PYTHONPATH=python python3 -m unittest discover -s tests -v
blender -b --python-exit-code 1 --python tests/blender_carry_smoke.py
blender -b --python-exit-code 1 --python examples/10-carrying-seed/animate_carry.py -- --preview
```

The preview writes ten selected PNGs into `renders/carry_preview/`. To create
all 144 frames, run:

```bash
blender -b --python-exit-code 1 --python examples/10-carrying-seed/animate_carry.py
ffmpeg -framerate 24 -start_number 1 -i renders/carry_frames/frame_%04d.png -frames:v 144 -c:v libx264 -pix_fmt yuv420p renders/carry.mp4
xdg-open renders/carry.mp4
```

The default resolution is 50% of 1920×1080 (960×540). For a slow computer
append `-- --resolution 25` to the Blender render command (480×270).
Keep Cycles denoising disabled on Blender builds without OpenImageDenoiser.
The PNG sequence is separate from the MP4; FFmpeg is required only to encode.

## 3. Read the reusable Python module

Open `python/warli_animation/carrying.py`. It is divided into pure Python
math and a Blender adapter:

- `Carry`: frozen configuration for FPS, foot lift and step length.
- `step_phase`: convert seconds to step progress.
- `carry_distance`: calculate root movement and ease in/out.
- `carry_foot`: return each ankle's world-normalized target and contact flag.
- `carry_sample`: combine joint angles and a hand target in one pose.
- `animate_carry`: apply those poses as Blender keyframes and attach the prop.

The first five can run without Blender. Try this in a terminal:

```bash
PYTHONPATH=python python3 - <<'PY'
from warli_animation.carrying import Carry, carry_distance, carry_sample

config = Carry()
for t in (0, 1, 2, 3, 4, 5, 6):
    root, angles, seed, state = carry_sample(t, config)
    print(t, round(carry_distance(t, config), 3), seed, state)
PY
```

## 4. The mechanics of starting and stopping

Let p be elapsed steps (0 to 6), and d the step length in units of the
character's height. Here d = 0.18 and each step takes 0.75 seconds.

- First step: root distance = d × p² / 2.
- Middle steps: root distance = d × (p − 0.5).
- Last step: root distance = d × (5 − (6 − p)² / 2).

The derivatives agree at the joins: the speed rises from zero, stays
constant and falls back to zero. Travel is 5d = 0.90 body heights, or 1.26
scene units for a boy of height 1.4. The first and last steps travel half
the normal root distance because we start and finish with feet together
(in the rig's normal hip-width stance).

For each swing, interpolate the moving ankle between anchors using
smoothstep(u) = u²(3 − 2u), with u between 0 and 1. Its height rises by
lift × sin²(πu). The other ankle does not move. At the end of a step both
feet are grounded for the instant of contact. The two-link leg IK from
Lesson 5 finds joint angles for these targets; we lower the pelvis slightly
during walking to keep the targets reachable.

## 5. One arm walks, the other carries

The left shoulder swings in alternation with the steps. The right hand
instead solves two-link arm IK from Lesson 9. Its target is **relative to
the shoulder**: when the boy travels, the target travels too. Arm and leg
angles are authored in degrees in the X/Z plane, then converted to
Blender's negative Y-axis rotation.

The seed's inspection pose at t=0 is derived from the analytical end pose
of Lesson 9 at t=6. It lowers to a reachable shoulder-relative target
during the opening hold, moves slightly with the gait, and raises again
during the closing hold.

## 6. Why parenting works for a held object

In Lesson 9 we used world-space keys because the seed changed owners from
the ground to the hand. Here it is held for the entire action. Once the
first pose is evaluated, set the seed origin at the wrist and parent it
with the existing `attach_prop` helper. That helper preserves the seed's
world transform. Blender then computes the child's world position for
every frame from its parent's transform.

The small Y offset places the seed in front of the wrist in the camera's
view. No second set of prop location keys is required. The seed inherits
the wrist rotation; a circular seed mesh hides that rotation visually.
`detach_prop` releases it immediately while preserving its world transform;
the example never releases it. A timed release will need separate state
animation (not animated direct parenting).

## 7. Camera, framing and the exercise scene

The tracking camera follows the horizontal root curve with fixed height
and look-ahead. It does not follow vertical bobbing. This keeps the horizon
stable. The example restages the existing houses to create empty space
around the boy and hides hill outlines for this particular exercise; it
does not alter the common village asset or the screenplay.

Inspect the rendered frames: the seed should stay with the hand, the
support foot should stay still while the background scrolls, and the
character should not jump at the beginning or end.

## 8. Experiments

- Change `Carry(step_length=.12)` in the example and observe a shorter walk.
- Try `Carry(lift=.05)` and compare the swing foot.
- Change `lead=.2` in the camera call to move the character within the frame.
- Temporarily print `carry_foot(2, "R")`; identify x, z, and contact.
- Run the math tests after each change. Try an invalid step length and
  explain why the constructor raises an error.

## 9. Tests and limitations

The unit tests verify speed continuity, foot anchors, reachable arms and
legs, free-arm motion, the held state, and exact analytical continuity
from the previous pickup action. The Blender smoke test checks the actual
world matrices at every frame, including a non-1 start frame, a tracked
camera and immediate detachment.

Development verification: Python 3.12.16 (47 unit tests passed); Blender 4.3.2 in background mode (all 10 smoke scripts passed, pickup rechecked after the grasp-boundary fix). The complete Lesson 10 sequence rendered at 25% resolution and FFmpeg/ffprobe confirmed a 480×270, 24 fps, 144-frame, six-second MP4. Representative rendered frames were visually inspected.
The code uses the same Blender 4.0.2 APIs as previous lessons; exact 4.0.2
execution must still be checked on that installation.

The rig remains a stylized planar character with no finger articulation,
collision detection, weight physics or automatic yaw. The contact solver
locks ankle targets at sampled frames, not the full foot mesh at subframes.
The example uses fresh rigs and props, not a general action-stitching
system. The last rendered pickup frame is one sample before its analytical
end, and the example camera and background staging differ from Lesson 9;
final film shot continuity requires a separate editing pass.
