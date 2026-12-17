# Warli Animation

An experimental, Python-first framework for creating Warli-inspired animated films using Blender. The first reference production is **The Little Seed**, a dialogue-free 120-second film about patience and intergenerational kindness.

## Status
Pre-alpha: lessons 1–13 implemented on the development branch. Python unit tests and Blender 4.3.2 smoke tests pass; exact Blender 4.0.2 compatibility and final visual review remain pending.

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
- [Lesson 3: environment animation](docs/tutorials/03-environment-animation.md)
- [Lesson 4: character construction](docs/tutorials/04-character-construction.md)
- [Lesson 5: walking animation](docs/tutorials/05-walking-animation.md)
- [Lesson 6: running animation](docs/tutorials/06-running-animation.md)
- [Lesson 7: stopping and turning](docs/tutorials/07-stopping-and-turning.md)
- [Lesson 8: kneeling animation](docs/tutorials/08-kneeling-animation.md)
- [Lesson 9: picking up seed](docs/tutorials/09-picking-up-seed.md)
- [Lesson 10: carrying seed](docs/tutorials/10-carrying-seed.md)
- [Lesson 11: planting and watering](docs/tutorials/11-planting-and-watering.md)
- [Lesson 12: character exchange](docs/tutorials/12-character-exchange.md)
- [Lesson 13: tree growth and time-lapse](docs/tutorials/13-tree-growth.md)
- [Contributing](CONTRIBUTING.md)

## Planned toolchain
Blender 4.0.2 (initial compatibility target), its bundled Python and bpy, Git, YAML, and optionally FFmpeg. Rust is a future independent backend, not a requirement. Blender 4.5 LTS compatibility remains to be verified.

## License
Original software and repository documentation are intended to be MIT licensed; see LICENSE. Third-party artwork, recordings and cultural material retain their own rights. No external art assets are bundled in this initial version.
