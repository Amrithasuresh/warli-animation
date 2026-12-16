# Architecture

Story Markdown -> shot YAML -> validation -> asset factory -> action scheduler -> camera setup -> Blender scene -> image sequence -> video assembly.

## Boundaries
- Asset factories return named objects or collections; they do not render.
- Character rigs expose named joints and attachment points.
- Actions accept frame ranges and parameters; object motion and camera motion are independent.
- A shot builder composes assets, actions and camera from a validated manifest.
- Render adapters consume scene settings; output paths are explicit.
- Future Rust backend consumes the same semantic manifest, but parity is not assumed.

## Coordinates and timing
Blender world X is screen horizontal, Z is up, Y is depth; camera looks along +Y with Z up. Use meters as scene units and degrees in authored specifications, radians at Blender API boundaries. Film time uses seconds and half-open intervals [start,end). At 24 fps, Blender frame_start = start_seconds*24+1, frame_end = end_seconds*24 inclusive. Local shots start at frame 1. Avoid duplicate boundary frames. Orthographic scale controls framing; depth alone does not create parallax, so animate layers explicitly when desired.

## Validation and testing
Reject unknown IDs, overlapping or missing shot intervals, nonpositive durations and invalid output dimensions. Unit-test pure geometry and timing outside Blender; smoke-test scene generation in Blender background mode. Review rendered contact sheets for clipping, continuity and legibility. Render PNG sequences before encoding to allow restart after failure. Record Blender version, seed, settings and commit SHA for reproducibility.

## Planned layout
python/warli_animation/{assets,characters,movements,cameras,effects}; rust/; tests/; examples/; projects/. Add implementation directories when they contain real code.
