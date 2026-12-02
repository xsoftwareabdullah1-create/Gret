# Gret

Gret is an independent programming language. Source files use **.grt**.

## First creator-defined program

```gret
void {
    gret.use("hii")
}
```

Output:

```text
hii
```

The language surface is intentionally limited to syntax explicitly approved by Gret's creator. Unknown commands are rejected. Do not invent new Gret commands or syntax.

## Independent toolchain

The bootstrap compiler and interpreter are implemented in **Rust**. The Gret toolchain does not invoke Python, C++, GCC, or Clang to interpret or compile Gret programs.

- Lexer and parser for the currently approved syntax
- Gret interpreter: parses and executes `.grt` source
- Gret compiler: compiles source into Gret bytecode (`.grbc`)
- Gret VM: executes compiled Gret bytecode
- Standard-library-only Rust implementation (no third-party crates)

This is the bootstrap implementation. The long-term goal is a self-hosting Gret compiler written in Gret itself, after the creator defines enough language features to express a compiler.

## Build the Gret toolchain

Install Rust and Cargo, then from this repository:

```sh
cargo build --release
```

The executable is `target/release/gret` (Windows: `target/release/gret.exe`).

## Run source with the Gret interpreter

```sh
./target/release/gret run examples/hello.grt
```

Expected output:

```text
hii
```

## Compile to Gret bytecode and execute it

```sh
./target/release/gret compile examples/hello.grt
./target/release/gret exec examples/hello.grbc
```

The compiler writes Gret bytecode; the Gret VM executes it. This is not a C++ transpilation or a call to another language compiler.

## Tests

```sh
cargo test
```

## VS Code

This repository contains a VS Code extension for `.grt` files with syntax highlighting and commands:

- Gret: Run Current File
- Gret: Compile Current File
- Gret: Run Compiled Bytecode

Build the native Gret executable and make it available on PATH, or set `gret.executablePath` to its absolute path in editor settings. Package the extension from the repository root with:

```sh
npx @vscode/vsce package
```

Install the generated VSIX in VS Code.

## VSCodroid and Android

VSCodroid can use the same extension only if its installed version supports VS Code extensions and the required extension APIs. That compatibility must be tested in VSCodroid; it is not claimed as verified yet.

For Android/Termux, install Rust/Cargo, build Gret for the device, and configure the editor extension to point to the resulting Gret executable. No Python or C++ compiler is needed to run Gret.

## Language design rule

Gret's creator decides every language command and syntax. The implementation must not add new language constructs without the creator's approval.
