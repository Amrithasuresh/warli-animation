# Lesson 13 — Recursive tree growth and time-lapse

**Goal:** learn recursion, hierarchical geometry, deterministic pseudo-random
numbers, staged animation, moving attachments and animated color. We use
a fixed camera to transform the existing seedling into a mature tree.

This seven-second exercise matches the planned duration of SH016. The
screenplay and shot list are unchanged. The scene suggests passing time
through growth and a shifting earthen palette; it does not yet model
literal seasons, leaf fall, or years of botanical development.

## 1. Plan the growth

The default tree has a trunk, three primary branches, six secondary
branches, and twelve terminal twigs. It ends with sixty mature leaves
(five per terminal twig), while temporary young leaf pairs appear and
fade during growth.

| Time (seconds, approximate) | Action |
|---|---|
| 0–1.54 | A tiny existing sprout grows a tall trunk |
| 1.54–2.89 | Three primary branches emerge |
| 2.89–4.25 | Six secondary branches grow |
| 4.25–5.6 | Twelve smaller twigs grow; mature leaves develop |
| 5.6–7 | Mature tree holds while the backdrop returns to daytime |

At 24 FPS this is 168 rendered frames. Frame 1 corresponds to t=0 and
frame 168 to t=167/24. Internally use progress = t / duration. All growth
has finished by 80% of the shot; the final hold prevents truncating
the mature pose at a cut.

## 2. Render the lesson

Run from the repository root on the development branch:

```bash
git pull --ff-only origin feat/geometric-assets
PYTHONPATH=python python3 -m unittest discover -s tests -v
blender -b --python-exit-code 1 --python tests/blender_growth_smoke.py
blender -b --python-exit-code 1 --python examples/13-tree-growth/animate_growth.py -- --preview
```

The stills are in `renders/growth_preview/`. To render the full clip:

```bash
blender -b --python-exit-code 1 --python examples/13-tree-growth/animate_growth.py
ffmpeg -framerate 24 -start_number 1 -i renders/growth_frames/frame_%04d.png -frames:v 168 -c:v libx264 -pix_fmt yuv420p renders/growth.mp4
xdg-open renders/growth.mp4
```

Default resolution is 960×540 (50% of 1920×1080). To render smaller
images, append `-- --resolution 25` to the render command. For
selected stills use `-- --preview --resolution 25`.

Use `-- --seed 42` to generate a different deterministic tree shape.
For example, `-- --preview --seed 42 --resolution 25` renders a variant
to the same preview folder. Move your previous renders first if you
want to keep them. Cycles denoising stays disabled for builds lacking
OpenImageDenoiser.

## 3. Recursion: a function that calls itself

In a computer science tree, the root has children. A child may itself
have children, and so on. In our animation those abstract nodes are
literal branches. A recursive function follows this structure.

Here is a miniature example:

```python
def grow(name, depth):
    print(name)
    if depth == 0:         # base case: stop recursing
        return
    grow(name + ".0", depth - 1)
    grow(name + ".1", depth - 1)

grow("T", 2)
```

The recursive case calls the same function with a smaller depth. The
base case prevents infinite recursion. The real generator starts
with three primary branches, then creates two at each later fork.

For depth d after the trunk, the number of segments is
1 + 3 × (2^d − 1). A larger depth increases the geometry exponentially;
the implementation limits depth to 1–4 for manageable exercise renders.

## 4. Generate geometry without Blender

The pure functions in `python/warli_animation/growth.py` can be imported
from a regular Python shell:

```bash
PYTHONPATH=python python3 - <<'PY'
from warli_animation.growth import TreeSpec, generate_tree, sample_growth

tree = generate_tree(TreeSpec(size=3.2, depth=3, seed=17))
print("Branches:", len(tree.branches))
print("Leaf meshes:", len(tree.leaves))
for branch in tree.branches[:5]:
    print(branch.id, branch.parent, branch.start, branch.end)

for p in (0, 0.25, 0.5, 0.75, 1):
    state = sample_growth(tree, p)
    print(p, sum(b.extension > 0 for b in state.branches.values()))
PY
```

Each Branch stores a stable path ID, parent ID, level, start, angle,
length and width. The first segment is T. Its children are T.0, T.1,
T.2. Each child's start equals the endpoint of its parent. The branch
endpoint follows simple trigonometry:

- end_x = start_x + length × cos(angle)
- end_z = start_z + length × sin(angle)

Angles are in degrees in the project specification; Python sin/cos
take radians. All branch vectors point upward. Width and length decrease
at every level. The leaf polygons attach to defined fractions along a
branch, and the branches use tapered quadrilateral meshes.

## 5. Deterministic randomness

The constructor creates a local Python random.Random(seed). This
introduces modest variation in branch angles and lengths with no
global random-state changes. The same seed and parameters produce
the same geometry every time, making renders reproducible.

```python
from warli_animation.growth import TreeSpec, generate_tree

a = generate_tree(TreeSpec(seed=17))
b = generate_tree(TreeSpec(seed=17))
c = generate_tree(TreeSpec(seed=42))
assert a == b
assert a != c
```

The seed for random numbers is not the physical seed in the story.

## 6. Animate the geometry

Every segment has a growth interval. Its extension is calculated
using the same smoothstep function as earlier character exercises:

```python
u = (progress - start) / (end - start)
u = max(0, min(1, u))
extension = u*u*(3 - 2*u)
```

Scale the local X direction of the mesh by extension, keeping the
base anchored to the parent. Scale its local Z thickness gradually
as it grows. At zero extension the segment is hidden. Once the
parent is complete, its children become visible and extend from
its tip. Their anchors remain connected throughout.

Leaves are sampled separately. Young pairs follow the moving tip
and fade as the next generation grows. Mature twigs have two leaf
pairs along their stems and one leaf at the tip. Each leaf's anchor
follows the growing branch and its scale increases smoothly.

The Blender factory `create_growing_tree` builds independent meshes
once. It also provides a static mature tree before animation.
`animate_growth` then sets location, local scale and visibility keys
on those meshes. Neither function changes the camera or renders.
There is no need to regenerate geometry or run physics every frame.

## 7. Convey time passing without camera movement

The fixed orthographic frame lets the viewer compare the seedling
with its later size. Two small houses supply visual scale; the
initial seedling is deliberately small in the wide frame.

The backdrop moves through the project's existing warm, night,
and terracotta colors. `daylight_color` samples a smooth color
trajectory in linear RGB. The Blender adapter copies the backdrop
material before animating it, so shared materials elsewhere in the
scene are not changed. This is a symbolic passage-of-time cue,
not a physical daylight simulator or a seasonal change.

## 8. Experiments

- Generate trees with depth 1, 2, 3 and 4 in Python. Compare their
  branch counts with the formula.
- Change seed from 17 to 42 and observe variation in the canopy.
- Change TreeSpec.size in the example; adjust camera scale separately
  if the mature tree no longer fits.
- Change Growth.seconds or fps in a custom example. The number of
  rendered frames changes but the normalized growth intervals do not.
- Look at the preview before and after the main branches split.
  Verify that no child appears disconnected from its parent.
- Try an invalid depth such as 100 and explain why it is rejected.

When changing the example's duration or frame rate, update the preview
frame selections and FFmpeg options accordingly.

## 9. Tests and limitations

Unit tests verify deterministic topology, stable IDs, branch counts,
parent-child connections, shrinking branch dimensions, growing lengths,
moving leaf anchors, palette continuity and input validation. Blender
tests verify actual evaluated world transforms, visibility, scale and
material color at every rendered frame, including an offset start frame.

This is an original Warli-inspired geometric design, not a claim of
botanical realism or cultural authenticity. Leaves do not simulate
wind, seasonal shedding or individual plant physiology. Palette changes
suggest elapsed time but do not represent distinct seasons. The camera
and houses are practice staging, not approved final production framing.

Development verification: Python 3.12.16 (76 unit tests passed) and Blender 4.3.2 (all 13 smoke scripts passed). The full sequence rendered at 25% resolution; FFmpeg and ffprobe confirmed a 480×270, 24 FPS, 168-frame, seven-second MP4. Representative rendered frames were inspected. The adapter
uses existing Blender 4.0.2-era APIs; the exact 4.0.2 version still
requires local verification.
