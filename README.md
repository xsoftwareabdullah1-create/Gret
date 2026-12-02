# Gret

Gret is an independent programming language project. Source files use the **`.grt`** extension.

## First confirmed program

```gret
void {
    gret.use("hii")
}
```

Output:

```text
hii
```

Only syntax explicitly decided by the language creator is implemented: `void { ... }` and `gret.use("...")`. Unknown commands are rejected rather than assigned invented meanings.

## Toolchain

- Python interpreter (`gret.py`)
- C++17 native compiler backend (generates C++ and invokes `g++` or `clang++`)
- Lexer and parser with line-aware errors
- Unit tests
- VS Code-compatible language extension for `.grt` syntax highlighting and Run/Compile commands

## Requirements

- Python 3.8+
- `g++` or `clang++` with C++17 support for native compilation

## Run with the interpreter

```sh
python3 gret.py run examples/hello.grt
```

## Compile to a native executable

```sh
python3 gret.py compile examples/hello.grt --cxx clang++ -o hello
./hello
```

On Windows, run `hello.exe`.

## Tests

```sh
python3 -m unittest discover -s tests -v
```

## VS Code and VSCodroid

This repository includes a VS Code language extension:

- `package.json` — extension manifest and commands
- `syntaxes/gret.tmLanguage.json` — syntax highlighting
- `language-configuration.json` — brackets, comments and quotes
- `extension.js` — Run Current File and Compile Current File commands

Open this repository as a workspace in VS Code/VSCodroid. Open a `.grt` file to activate Gret language mode. Use the Command Palette and choose **Gret: Run Current File** or **Gret: Compile Current File**.

The extension expects `gret.py` in the workspace root by default. You can set `gret.toolchainPath`, `gret.pythonPath`, and `gret.compilerPath` in editor settings.

For a distributable VS Code extension package, install Node.js and run `npx @vscode/vsce package` from the repository root.

## Termux

```sh
pkg update
pkg install python clang
python gret.py run examples/hello.grt
python gret.py compile examples/hello.grt --cxx clang++ -o hello
./hello
```

See `docs/architecture.md` for the compiler/interpreter pipeline.

Gret's creator decides all language commands and syntax. Do not introduce new language commands without approval.
