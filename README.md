# Gret

Gret is an independent programming language. Source files use **.grt**.

## Creator-defined examples

Text output:

```gret
void {
    gret.use("hii")
}
```

Calculation:

```gret
void {
    gret.use("'22+3'")
}
```

The calculation prints `25`. Gret supports `+`, `-`, `*`, `/`, and `%` with normal arithmetic precedence. Parentheses and unary signs are supported. Division produces a floating-point result. Calculation expressions are restricted to numeric literals and arithmetic; they cannot execute Python, call functions, or access variables.

A normal string such as `gret.use("hii")` remains text output. The single-quoted expression inside the Gret string selects calculation.

## Independent toolchain

The active bootstrap toolchain is **Python + C++**, with no JavaScript dependency:

- Python frontend, source interpreter, and bytecode compiler.
- Python bytecode interpreter.
- Standalone C++17 VM executing the same bytecode.
- Bytecode opcode 1 prints text; opcode 2 evaluates an arithmetic expression.

This is a working early bootstrap, not yet a full general-purpose language. Only creator-approved Gret commands and syntax are implemented.

## Repository layout

`compiler/` contains the Python frontend and interpreters; `runtime/` contains the C++ VM; `Grammar/` documents the approved grammar; `tests/` contains tests. `Include/`, `Objects/`, `Modules/`, `Lib/`, `Programs/`, `Tools/`, `Platforms/`, and `PC/` are reserved architectural areas, not yet implemented subsystems. See [InternalDocs/structure.md](InternalDocs/structure.md).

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

## Android / Termux

```sh
pkg update
pkg install git python cmake clang
git clone https://github.com/xsoftwareabdullah1-create/Gret.git
cd Gret
python -m unittest discover -s tests -v
python compiler/gret.py run examples/hello.grt
cmake -S . -B build
cmake --build build
./build/gret-vm examples/hello.grbc
```

## VS Code

The extension provides run, compile, bytecode execution, and native VM commands. Configure `gret.pythonPath` and `gret.vmPath` if required. VSCodroid compatibility has not yet been verified.

## Language design rule

Gret's creator decides every language command and syntax. Do not add new language constructs without the creator defining their syntax and semantics.
