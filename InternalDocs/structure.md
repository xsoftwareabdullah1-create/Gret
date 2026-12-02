# Gret repository structure

Gret is organized as an independent language implementation, inspired by the separation of concerns used by mature language projects. This is Gret's own architecture; it does not copy CPython implementation code.

## Active implementation

- `compiler/`: Python bootstrap frontend, compiler, source interpreter, and bytecode interpreter.
- `runtime/`: standalone C++17 bytecode VM.
- `tests/`: compiler and bytecode tests.
- `examples/`: creator-approved `.grt` examples.
- `.github/workflows/`: automated build, test, and VS Code extension packaging.

## Language and runtime expansion areas

- `Grammar/`: authoritative grammar reference.
- `Include/`: future public runtime headers and embedding API.
- `Objects/`: future built-in value and object model.
- `Modules/`: future native modules and extension interface.
- `Lib/`: future Gret standard library.
- `Programs/`: future command-line tool entry points.
- `Tools/`: developer and release tooling.
- `Platforms/`: platform-specific support.
- `PC/`: Windows-specific build support, if needed.

These expansion directories document architectural boundaries; they do not imply that those subsystems are already implemented. Keep the active implementation and documented status explicit.
