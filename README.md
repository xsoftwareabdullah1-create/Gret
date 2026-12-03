# Gret

## Official website

The Gret project website is published with GitHub Pages from the `website/` directory.

- Website: https://xsoftwareabdullah1-create.github.io/Gret/
- [Documentation](https://xsoftwareabdullah1-create.github.io/Gret/docs.html)
- [First steps](https://xsoftwareabdullah1-create.github.io/Gret/tutorial.html)
- [Install Gret](https://xsoftwareabdullah1-create.github.io/Gret/downloads.html)

The Pages deployment workflow is `.github/workflows/pages.yml`. One-time setup: a repository owner must open Settings → Pages and set Build and deployment → Source to GitHub Actions. Then the workflow deploys website changes automatically. The website labels current implementation separately from planned language features.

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
- Bytecode opcode 1 prints text; opcode 2 evaluates an arithmetic expression; opcode 3 requests a native Android button window; opcode 4 reads terminal input.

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
bash scripts/install-termux.sh
python -m unittest discover -s tests -v
gret examples/hello.grt
# or, without installing the command:
python compiler/gret.py examples/hello.grt
cmake -S . -B build
cmake --build build
./build/gret-vm examples/hello.grbc
```

## VS Code and VSCodroid

The Gret extension provides `.grt` file association, syntax highlighting, source run, native Android app run, bytecode compilation, bytecode interpretation, and native C++ VM commands. VSCodroid is a VS Code OSS-based Android editor, so install the packaged `.vsix` extension using its Extensions view / install-from-VSIX action if that build exposes it.

On Android, the compiler and VM must be available to the integrated terminal. Install Python, CMake, and Clang in the VSCodroid/Termux shell, then build the VM using the Android / Termux commands above. In Gret settings, set `gret.pythonPath` to the Python executable visible in that terminal and `gret.vmPath` to the absolute path of the built `gret-vm` executable. The default values are `python3` and `gret-vm`.

See [docs/VSCODROID.md](docs/VSCODROID.md) for the Android setup. Extension installation and execution must still be tested on the actual VSCodroid APK/device.

## Language design rule

Gret's creator decides every language command and syntax. Do not add new language constructs without the creator defining their syntax and semantics.


## Native Android button window

The creator-defined `button(input(click))` statement opens a native Android Activity using the Gret Native Runtime companion APK. It does not generate an HTML file and does not use a browser or JavaScript. Install the companion APK from the `gret-native-android-runtime` GitHub Actions artifact, then run the `.grt` source file in Termux/VSCodroid on Android.

```gret
void {
    button(input(click))
}
```

## Comments and terminal REPL

Use the creator-defined `~~~` marker for a comment. Text after the marker on that line is ignored:

```gret
~~~ This is a comment
void {
    gret.use("hello") ~~~ this trailing comment is ignored
}
```

On Termux, install Gret once with `bash scripts/install-termux.sh`, then run `gret` with no filename to open the interactive terminal REPL. Enter a complete `void { ... }` block; type `exit` or `quit` to leave. To run a saved file, use `gret filename.grt`.

## Terminal input

The creator-defined input form is:

```gret
void {
    gret.input(take("take your first num"()))
    gret.input(take("your second num"()))
    gret.input(take("choose what do you want to do"()))
}
```

Run this with `gret filename.grt` or the Gret REPL. Each prompt reads one line from the terminal, in order. The current input implementation collects the entered text during execution; Gret does not yet have creator-defined variables or expression syntax for using those values in calculations. Input is terminal-only for now and cannot be combined with the native Android button window.
