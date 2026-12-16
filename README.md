# Warli Animation

An experimental, Python-first framework for creating Warli-inspired animated films using Blender. The first reference production is **The Little Seed**, a dialogue-free 120-second film about patience and intergenerational kindness.

## Status
Pre-alpha: geometric asset library and camera-only example implemented on the development branch. Static village rendered successfully by the maintainer on Blender 4.0.2 with denoising disabled; camera animation awaits verification.

## Goals
- Reusable geometric assets, articulated characters, camera choreography and environmental effects.
- Declarative, renderer-independent shot descriptions with stable identifiers.
- Beginner-friendly tutorials explaining geometry, Python, keyframes and rendering.
- Respect the living Warli artistic tradition; distinguish contemporary adaptations from traditional practice.

## Start here
- [Roadmap](ROADMAP.md)
- [Architecture](docs/architecture.md)
- [Style guide](docs/warli-style-guide.md)
- [Cultural references](docs/cultural-references.md)
- [Reference film](projects/the-little-seed/screenplay.md)
- [First exercise](examples/01-village-sunrise/README.md)
- [Lesson 1: geometry](docs/tutorials/01-geometric-assets.md)
- [Lesson 2: camera animation](docs/tutorials/02-camera-animation.md)
- [Contributing](CONTRIBUTING.md)

## Planned toolchain
Blender 4.0.2 (initial compatibility target), its bundled Python and bpy, Git, YAML, and optionally FFmpeg. Rust is a future independent backend, not a requirement. Blender 4.5 LTS compatibility remains to be verified.

## License
Original software and repository documentation are intended to be MIT licensed; see LICENSE. Third-party artwork, recordings and cultural material retain their own rights. No external art assets are bundled in this initial version.
