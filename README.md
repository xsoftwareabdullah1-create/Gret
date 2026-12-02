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

The bootstrap compiler and interpreter are implemented in **Rust** using only the Rust standard library. Gret does not invoke Python, C++, GCC, or Clang to run or compile programs.

- Gret interpreter: parses and executes `.grt` source
- Gret compiler: compiles `.grt` into Gret bytecode (`.grbc`)
- Gret VM: executes the compiled bytecode\n- JavaScript transpiler: converts the same parsed Gret program into JavaScript (`.js`)\n- Both backends share the same lexer, parser, and approved language syntax
- Lexer, parser, bytecode validation, and tests

This is the bootstrap stage. The long-term goal is a self-hosted compiler written in Gret after its creator defines enough language features to express one.

## Build on PC

Install Rust/Cargo, then run:

```sh
cargo test
cargo build --release
```

Executable: `target/release/gret` (Windows: `target/release/gret.exe`).

## Build on Android / Termux

```sh
pkg update
pkg install git rust
git clone https://github.com/xsoftwareabdullah1-create/Gret.git
cd Gret
cargo test
cargo build --release
```

The Termux executable will be at `target/release/gret`. This Gret toolchain does not require Python or a C++ compiler.

## Run and compile

Run source with the Gret interpreter:

```sh
./target/release/gret run examples/hello.grt
```

Compile to Gret bytecode and execute it with the Gret VM:

```sh
./target/release/gret compile examples/hello.grt
./target/release/gret exec examples/hello.grbc
```

## VS Code extension

This repository includes syntax highlighting and these editor commands:

- Gret: Run Current File
- Gret: Compile Current File
- Gret: Run Compiled Bytecode\n- Gret: Transpile Current File to JavaScript

Build the Gret executable and make it available on PATH, or set `gret.executablePath` to its absolute path in editor settings.

To package and install the extension:

```sh
npm install --global @vscode/vsce
vsce package
```

Then install the generated `.vsix` file in VS Code.

## VSCodroid

The same VS Code extension can be used only if the particular VSCodroid build supports VS Code extensions/VSIX and the required extension APIs. This has not yet been tested on VSCodroid. The Gret native executable must also be built for the Android device and its path configured in `gret.executablePath`.

## Language design rule

Gret's creator decides every language command and syntax. Do not add new language constructs without the creator's approval.
