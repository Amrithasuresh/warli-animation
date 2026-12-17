# Lesson 11 — Planting the seed and pouring water

**Goal:** combine planted feet, hand inverse kinematics, repeated prop
ownership changes, vessel rotation, procedural falling droplets and
environment state changes in one eight-second exercise. The duration matches
the planned SH006 planting shot, but this is a practice version; the approved
screenplay and shot manifest remain unchanged.

## 1. Plan the action first

The right hand performs the work, freeing itself by temporarily setting down
the seed before digging. The left arm balances the crouched posture.

| Time (s) | What changes |
|---|---|
| 0–1.2 | Inspection pose becomes a deep forward crouch; set seed down |
| 1.2–2.8 | Two small digging gestures; hole appears; reach back to seed |
| 2.8–3.3 | Pick up seed and place it into the hole |
| 3.3–4.15 | Cover seed with soil |
| 4.15–4.75 | Reach for pot |
| 4.75–5.6 | Lift pot and tilt it |
| 5.6–6.74 | Nine droplets leave the pot and land on the soil |
| 6.74–7.5 | Level pot and set it down |
| 7.5–8 | Withdraw hand and look at watered soil |

Times are seconds. At 24 FPS, the rendered frame count is 8 × 24 = 192.
Frame 1 is time zero; frame 192 is time 191/24. A fractional event time
is evaluated at each sampled frame; for example, the first frame at or
after 2.8 seconds is frame 69. The analytical pose at 8 seconds can be
used as a future clip boundary but is not rendered as an extra frame.

## 2. Render the lesson

Run these commands from the repository root on the development branch:

```bash
git pull --ff-only origin feat/geometric-assets
PYTHONPATH=python python3 -m unittest discover -s tests -v
blender -b --python-exit-code 1 --python tests/blender_plant_smoke.py
blender -b --python-exit-code 1 --python examples/11-planting-and-watering/animate_plant.py -- --preview
```

The preview saves selected stills in `renders/plant_preview/`. To render
the complete sequence and encode it:

```bash
blender -b --python-exit-code 1 --python examples/11-planting-and-watering/animate_plant.py
ffmpeg -framerate 24 -start_number 1 -i renders/plant_frames/frame_%04d.png -frames:v 192 -c:v libx264 -pix_fmt yuv420p renders/plant.mp4
xdg-open renders/plant.mp4
```

The default render size is 960×540; for a faster preview use
`-- --resolution 25` (480×270). For stills at that size combine the
flags, `-- --preview --resolution 25`. Cycles denoising is disabled for
compatibility with builds lacking OpenImageDenoiser. FFmpeg is optional
until encoding the PNGs.

## 3. Understand the modules

- `planting.py`: posture, hand path, object ownership, pot motion, soil state,
  geometric prop factory and Blender baking adapter.
- `water.py`: pure Python falling-droplet trajectories, finite emission
  schedules and wetness calculation. It can be reused for pouring from
  cups or watering a different plant.
- `animate_plant.py`: composes village, character, props, fixed orthographic
  camera and render settings.

Experiment without Blender first:

```bash
PYTHONPATH=python python3 - <<'PY'
from warli_animation.planting import plant_sample
for t in (0, 1.2, 2.8, 3.3, 4.15, 4.75, 6, 7.5, 8):
    s = plant_sample(t)
    print(t, s.seed_state, s.pot_state, round(s.pot_angle), round(s.wetness, 2))
PY
```

## 4. Coordinates and inverse kinematics

The character is defined in normalized body-height units. A boy of height
1.4 converts a normalized X/Z point to scene units by multiplying by 1.4
and adding his world origin. We lower the pelvis and rotate the waist as
in Lesson 9. Each hip and knee is solved against a stationary ankle
anchor. The right shoulder and elbow are solved against a target wrist.

In `HAND_PATH`, each pair is an authored time and a target **position**, not
an angle. For instance, at 3.3 seconds the target is BED = (0.44, 0.025).
The IK solver turns that target into shoulder and elbow angles.

We interpolate the position between consecutive targets with smoothstep:

```python
progress = (t - start_time) / (end_time - start_time)
weight = progress**2 * (3 - 2*progress)
position = start + (end - start) * weight
```

This is scalar pseudocode; the module applies it to both X and Z. Smoothstep
has zero velocity at both ends, so each small digging gesture starts and
finishes deliberately. The first descent blends a shoulder-relative
offset, which guarantees both endpoints are reachable without the target
jumping when the torso bends.

## 5. Object ownership as a state machine

The seed passes through several states: held, staged, held again, planted,
and covered. The pot is ground, held, then ground again.

A state is simply a condition that decides how an object's transform is
calculated. If the seed is held, its position is the calculated wrist
target. If it is staged or planted, its position is a fixed world-normalized
coordinate. At each handoff both positions agree; therefore there is no
teleportation. When covered, the seed stays at BED but becomes invisible
as the soil patch hides it.

Lesson 10 used actual parenting because the prop was held for the entire
clip. Here the seed and pot change owners repeatedly, so we bake world
locations per frame instead. Blender does not need to animate the parent
relationship itself. The seed and pot never occupy the same hand at the
same time.

## 6. Rotate the pot and find its spout

The clay pot is an original flat polygon. Its object origin is the left
edge that touches the wrist. The mouth has an authored local point
SPOUT = (0.045, 0.10). We tilt the pot 65 degrees counterclockwise in
the mathematical X/Z plane to pour toward the soil on its left.

The general rule is: world spout = grip position + rotation(local spout,
pot angle). Rotate the local coordinates using the existing `rotate`
function. Blender's Y rotation uses the opposite sign; our joint adapter
already handles this convention. The rim and decorative band are children
of the pot so they rotate with it automatically.

To check this numerically, import `spout_at` and print its output at 5 and
6 seconds. The Blender test independently transforms the local lip using
the pot's evaluated world matrix.

## 7. What makes the water move?

Instead of running a computationally expensive liquid simulation, we
author a finite series of nine stylized white droplets. Each is emitted
from the actual spout position at its birth time. Births are 0.1 seconds
apart and each fall lasts 0.34 seconds.

Let u = (time - birth) / fall_duration. For 0 ≤ u < 1:

- x = start_x + (end_x - start_x) × u
- z = start_z + (end_z - start_z) × u²

The horizontal coordinate drifts to the soil and the vertical coordinate
falls increasingly quickly, which suggests gravity without solving a
fluid simulation. Before birth and at/after impact a droplet is hidden.
Each impact increments wetness: when 3 of 9 drops have landed, wetness is
3/9 = 1/3. The dark patch grows over the lighter covered soil accordingly.

Try this small example:

```bash
PYTHONPATH=python python3 - <<'PY'
from warli_animation.water import Droplet
d = Droplet(1, .5, (0, 1), (1, 0))
for t in (0.9, 1, 1.25, 1.49, 1.5):
    print(t, d.position(t))
PY
```

The result is None before birth and after impact. At 1.25, progress is 0.5
and the droplet has fallen only 25% of its vertical distance.

## 8. Experiments and review

- Inspect the rendered contact frames: seed staging, hole, covering, pot
  pickup, droplets and darkened soil.
- Change a hand target slightly in HAND_PATH, then rerun the unit tests
  to check that the target remains reachable.
- Make a different `emit_droplets` schedule in a Python shell. To alter
  the full animation's count, update DROP_COUNT consistently with the
  created objects and the emission schedule.
- Change the camera scale to see how a medium shot and close shot differ.

Watch for overlapping silhouettes, unchanged support feet, object jumps
and droplets appearing before the pot tilts.

## 9. Scope, tests and limitations

This is not a physical simulation: soil patches grow by authored
interpolation, the water is procedural, and the geometry does not excavate
a three-dimensional hole. The pot is a flat symbolic mesh, not a solid
vessel with simulated fluid volume. Contact is checked at sampled frames;
there is no finger rig or collision detection. The boy finishes crouched
so a later clip can continue from this pose. The staging and camera are
practice choices, not final film continuity decisions.

Pure tests verify reachability, continuous transfer positions, planted
ankles, monotonic soil state, spout transforms, emission times, and
droplet trajectories. Blender integration checks the evaluated transforms,
visibility, pot tilt and wet patch at all 192 frames, including an offset
start frame.

Development verification: Python 3.12.16 (56 unit tests passed) and Blender 4.3.2 (all 11 smoke scripts passed). The entire sequence rendered at 25% resolution; FFmpeg and ffprobe confirmed a 480×270, 24 FPS, 192-frame, eight-second MP4. Representative frames were visually inspected. The code uses
the existing Blender 4.0.2 API conventions but that exact runtime still
requires local testing.
