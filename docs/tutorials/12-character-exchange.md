# Lesson 12 — Two characters and a shared cup

**Goal:** coordinate two articulated figures of different heights, offer
and receive one object without a discontinuity, reuse the water system,
and animate a comforting hand on a second character's shoulder.

The exercise lasts nine seconds, the planned length of SH011. It starts
with a pre-filled cup rather than animating the separate large-vessel
filling step. This is a practice scene; neither the screenplay nor the
shot manifest is changed.

## 1. Timeline

| Time (s) | Action |
|---|---|
| 0–0.8 | Elder holds a cup; boy waits |
| 0.8–2.2 | Elder offers it; boy reaches toward it |
| 2.2–2.9 | Both hold opposite sides of the cup |
| 2.9–3.6 | Elder releases; boy draws cup toward himself |
| 3.6–4.6 | Boy bends and lowers the cup toward the soil |
| 4.6–4.95 | Boy tilts cup |
| 4.95–6.01 | Seven droplets fall; soil darkens |
| 6.01–6.95 | Boy levels cup and places it on ground |
| 6.95–7.65 | Boy straightens |
| 7.2–8.2 | Elder leans and reaches toward boy's shoulder |
| 8.2–9 | Comforting shoulder contact and hold |

The last two gestures overlap intentionally. At 24 FPS this is 216
rendered frames; frame 1 represents time 0 and frame 216 represents
215/24 seconds. Exact analytical t=9 is useful as a clip boundary.
Events between rendered samples take effect at the next sample.

## 2. Run the lesson

From the repository root on the development branch:

```bash
git pull --ff-only origin feat/geometric-assets
PYTHONPATH=python python3 -m unittest discover -s tests -v
blender -b --python-exit-code 1 --python tests/blender_exchange_smoke.py
blender -b --python-exit-code 1 --python examples/12-character-exchange/animate_exchange.py -- --preview
```

Review the selected stills in `renders/exchange_preview/`. Render all
216 frames and encode the clip:

```bash
blender -b --python-exit-code 1 --python examples/12-character-exchange/animate_exchange.py
ffmpeg -framerate 24 -start_number 1 -i renders/exchange_frames/frame_%04d.png -frames:v 216 -c:v libx264 -pix_fmt yuv420p renders/exchange.mp4
xdg-open renders/exchange.mp4
```

Default resolution is 960×540. To render smaller images append
`-- --resolution 25` (480×270); for selected stills combine the flags
`-- --preview --resolution 25`. Denoising remains disabled for older
Blender builds without OpenImageDenoiser. FFmpeg is needed only to
encode PNGs into MP4.

## 3. One skeleton, two characters

The boy (C01) and elder (C02) share the same named joint topology and
normalized limb lengths. The new `create_elder` factory in
`characters.py` uses the existing character factory with the elder
style. Her lower triangle is wider and her head has a large hair bun
instead of three hair strokes. These are our film's symbolic character
designs, not claims about authentic traditional representations.

The character manifest gives relative heights 70 and 90. At our chosen
scale the boy is 1.4 scene units tall and elder is 1.8 units tall, a ratio
of 90/70. Existing calls to create_character still create the boy. The
new factory is neutral by default; the action gives the elder her slight
forward lean.

## 4. A shared coordinate system

Earlier lessons mostly used one character's normalized body-height units.
Two actors cannot use the same normalized numbers to mean the same world
point, because their root origins and heights differ.

`interactions.Placement(origin, height)` converts an actor-local point
to a shared world point and back:

- world_x = origin_x + height × local_x
- world_z = origin_z + height × local_z
- local_x = (world_x - origin_x) / height
- local_z = (world_z - origin_z) / height

Try the pure Python conversion:

```bash
PYTHONPATH=python python3 - <<'PY'
from warli_animation.interactions import Placement
elder = Placement((0, 0), 1.8)
boy = Placement((1.14, 0), 1.4)
point = (0.65, 0.93)
print(elder.local(point))
print(boy.local(point))
print(elder.world(elder.local(point)))
PY
```

Notice that the local coordinates differ, yet both actors refer to
the same world point.

`joint_position(pose, name)` uses forward kinematics: it walks the
ancestry of a joint and accumulates rotations and offsets. The result
is normalized; use Placement.world to find the actual world location.

`aim_world` does the inverse operation for an arm: convert the target
to the actor's normalized coordinates, then call the analytic two-link
IK solver. The returned pose changes only the chosen arm.

## 5. Why left-facing poses need a different IK bend

Two different elbow or knee bends can reach an identical endpoint.
The original leg solver selects one branch. For a character bending
leftward, reflecting target and segment offsets across the X axis
and negating returned angles selects the mirrored branch.

The new `planted_pose(..., facing=-1)` uses this for the boy. Without the
mirrored branch his ankle could still be at the correct location while
his knee dips through the ground. The tests now check ankle anchors
**and** knee clearance. Left-arm reaching uses the same reflection
idea, keeping the earlier action modules unchanged.

## 6. One cup, two grip points and three ownership states

The cup's origin is its center. The local grips are
GIVER_GRIP=(-0.06,0) and RECEIVER_GRIP=(0.06,0), in scene units. The world
grip is the cup's center plus the rotated local grip. During transfer
both characters use distinct points, not the exact center of the cup.

`Handoff(contact=2.2, release=2.9)` determines ownership:

| Time interval | Owner | Contact |
|---|---|---|
| Before 2.2 | giver | Elder right wrist on left grip |
| 2.2–2.9 | shared | Both active wrists on opposite grips |
| 2.9 onward | receiver | Boy left wrist on right grip |

After 6.95 seconds ownership is ground. We pause the cup in the shared
interval so that the viewer sees the acceptance before the elder
withdraws her hand. The exact cup trajectory is continuous across
each boundary. We bake its world location and angle, not an animated
Blender parent switch.

```bash
PYTHONPATH=python python3 - <<'PY'
from warli_animation.exchange import exchange_sample
for t in (0, 2.2, 2.5, 2.9, 5.5, 6.95, 8.2):
    s=exchange_sample(t)
    print(t, s.owner, s.cup, round(s.wetness,2), s.shoulder_contact)
PY
```

## 7. Watering and comforting

We reuse water.py from Lesson 11. Every droplet starts at the cup's
transformed lip, falls toward BED using a quadratic vertical trajectory
and is hidden after impact. Seven drops are emitted at 0.12-second
intervals, each with a 0.34-second fall. The wet patch increases after
each landing.

When the boy sets down the cup, his hand withdraws relative to his
**moving shoulder**, avoiding an overextended arm as he straightens.
The elder's last target is calculated from the boy's actual shoulder
joint with forward kinematics. We interpolate toward that target rather
than approximating its position manually. The last hold lets this
gesture communicate reassurance without a detailed face.

## 8. Experiment

- Print the cup owner at 2.199, 2.2, 2.899 and 2.9 seconds.
- Print both wrist positions at t=2.5; verify their separation is 0.12
  scene units.
- In a Python shell create a different Handoff and inspect its owner
  at boundary times. To change the full exercise timing, adjust the
  coordinated cup/hand paths as well, then rerun tests.
- Change camera scale in the example, render selected frames and check
  whether the grips are readable.
- Try a reachable world target with the aim_world helper. Then try a
  very distant target and explain the resulting ValueError.

## 9. Test and scope notes

Unit tests check the shared coordinate conversions, world-space IK,
ownership, grip continuity, foot and knee positions, spout trajectory,
and final shoulder contact. The Blender smoke test compares evaluated
world matrices with the pure math at every rendered frame, including
an offset starting frame.

Both actors use a frontal, flat body rig and rest in a stylized bent-knee
stance; screen-facing motion is implemented by planar rotations,
not realistic 3D anatomy. The cup is symbolic, and the water effect
has no physical fluid volume. The X/Z hand-to-cup contact is exact at
the sampled frames; the cup is drawn slightly in front along Y to
avoid visual z-fighting. There is no finger animation, collision
solver or automatic motion across arbitrary actor height/spacing.
The sequence has fixed authored placements (plus a common translation)
and is not yet an automatic shot-composition engine. The opening
approach and vessel-filling actions remain for production refinement.

Development verification: Python 3.12.16 (68 unit tests passed) and Blender 4.3.2 (all 12 smoke scripts passed). The complete sequence rendered at 25% resolution; FFmpeg and ffprobe confirmed a 480×270, 24 FPS, 216-frame, nine-second MP4. Representative rendered frames were inspected. The code
uses Blender 4.0.2-era APIs, but exact 4.0.2 runtime verification is
still required.
