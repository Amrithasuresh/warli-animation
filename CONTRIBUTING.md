# Contributing

Open an issue describing the problem, expected result and scope. Fork or create a feature branch; keep changes focused. Use descriptive commits (e.g. feat: add geometric tree asset). Submit a pull request with rationale, testing steps, screenshots or preview frames for visual changes, and licensing provenance for new assets.

## Engineering
Use Python type hints, docstrings, explicit units, deterministic seeds and small reusable functions. Avoid machine-specific paths. Prefer Blender's bundled Python for bpy code; isolate pure math for ordinary Python tests. Never claim tests passed without running them. Rust changes should use cargo fmt, clippy and test when that backend exists.

## Review
Check shot duration, frame bounds, asset IDs, continuity, visual legibility and cultural provenance. Require human review for artistic choices, new dependencies and license changes. Do not commit secrets, generated frame sequences or large binaries. Be respectful; critique work rather than people. Report sensitive security issues privately to the maintainer.
