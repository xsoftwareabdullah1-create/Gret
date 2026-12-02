# Gret toolchain architecture

Gret currently has a deliberately small language surface, based only on the syntax approved by its creator.

## Pipeline

1. Lexer: converts source text into identifiers, strings, symbols and line-aware tokens.
2. Parser: validates the required `void { ... }` block and parses the currently defined `gret.use("...")` statement.
3. Interpreter: executes the parsed statement directly in Python.
4. Native compiler: emits equivalent C++17 source and invokes an installed C++ compiler.

## Current language grammar

```ebnf
program    = "void", "{", { statement }, "}" ;
statement  = "gret.use", "(", string, ")", [ ";" ] ;
```

No other language commands are defined yet. New syntax must be specified by the language creator before implementation.
