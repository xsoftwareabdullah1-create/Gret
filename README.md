# Gret

Gret is an independent programming language. Source files use **.grt**.

## First creator-defined program

```gret
void {
    gret.use("hii")
}
```

Expected output:

```text
hii
```

Only syntax explicitly approved by Gret's creator is implemented. Unknown commands are rejected; no new Gret commands are invented.

## Independent toolchain

The active bootstrap toolchain is **Python + C++**, with no JavaScript dependency:

- **Python compiler/frontend:** tokenizes and parses Gret source, then emits Gret bytecode.
- **Python interpreter:** directly executes approved Gret source.
- **Python bytecode interpreter:** executes compiled `.grbc` files.
- **C++17 virtual machine:** independently executes the same `.grbc` bytecode.
- **Shared bytecode format:** `GRETBC01` header, output opcode, UTF-8 payload, end marker.

The C++ VM is a native executable. It does not invoke Node.js or a JavaScript runtime. The compiler and interpreters currently support only the creator-approved example above; this is an early bootstrap, not yet a full general-purpose language.

## Repository layout

| Directory | Responsibility | Status |
|---|---|---|
| `compiler/` | Python lexer, parser, compiler and interpreters | Active |
| `runtime/` | C++17 native bytecode VM | Active |
| `tests/` | Automated compiler and bytecode tests | Active |
| `examples/` | Gret source examples | Active |
| `Grammar/` | Gret grammar reference | Active, minimal |
| `Include/` | Public runtime headers and embedding API | Reserved |
| `Objects/` | Built-in values and object model | Reserved |
| `Modules/` | Native modules and extension interface | Reserved |
| `Lib/` | Gret standard library | Reserved |
| `Programs/` | Toolchain command-line programs | Reserved |
| `Tools/` | Developer and release tools | Reserved |
| `Platforms/` | Platform-specific support | Reserved |
| `PC/` | Windows-specific build support | Reserved |
| `InternalDocs/` | Internal architecture documentation | Active |
| `docs/` | User-facing technical documentation | Active |

Reserved directories define future architectural boundaries; they are not claims that those subsystems are already implemented. See [InternalDocs/structure.md](InternalDocs/structure.md).

## Build and test on PC

Requirements: Python 3.10+, a C++17 compiler, and CMake.

```sh
python3 -m unittest discover -s tests -v
python3 compiler/gret.py run examples/hello.grt
python3 compiler/gret.py compile examples/hello.grt
cmake -S . -B build
cmake --build build --config Release
./build/gret-vm examples/hello.grbc
```

On Windows, the VM executable is typically `build/Release/gret-vm.exe`; on Linux/macOS it is `build/gret-vm`.

## Android / Termux

```sh
pkg update
pkg install git python cmake clang
git clone https://github.com/xsoftwareabdullah1-create/Gret.git
cd Gret
python -m unittest discover -s tests -v
python compiler/gret.py run examples/hello.grt
python compiler/gret.py compile examples/hello.grt
cmake -S . -B build
cmake --build build
./build/gret-vm examples/hello.grbc
```

## VS Code

The extension provides:
- Gret: Run Current File
- Gret: Compile Current File
- Gret: Run Gret Bytecode
- Gret: Run Bytecode with C++ VM

Set `gret.pythonPath` if Python is not named `python3`, and `gret.vmPath` to the C++ VM executable. Package with:

```sh
npm install --global @vscode/vsce
vsce package
```

## VSCodroid

VSCodroid compatibility is not yet verified. It needs VSIX extension support, Python 3, and a C++ VM executable built for the Android device.

## Language design rule

Gret's creator decides every language command and syntax. Do not add new language constructs without the creator defining their syntax and semantics.
