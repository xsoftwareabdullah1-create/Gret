# Gret compiler architecture

## Active pipeline

```text
.grt source
   |
   v
Python lexer -> Python parser -> Gret instruction representation
          |                         |
          v                         v
   Python interpreter         Python bytecode compiler
          |                         |
          v                         v
       output                 .grbc (GRETBC01)
                                    |
                         +----------+----------+
                         |                     |
                         v                     v
                 Python bytecode VM       C++17 native VM
```

JavaScript is not part of the compiler, interpreter, bytecode format, or runtime.

## Repository boundaries

- `compiler/` owns the current Python bootstrap frontend, compiler, and interpreters.
- `runtime/` owns the standalone native C++ VM.
- `Grammar/` records the creator-approved grammar.
- `Include/`, `Objects/`, `Modules/`, and `Lib/` reserve clear boundaries for future runtime APIs, built-in values, native modules, and standard-library code.
- `Programs/`, `Tools/`, `Platforms/`, and `PC/` reserve toolchain, developer tooling, platform, and Windows-specific responsibilities.

The reserved directories are architecture scaffolding, not implemented features. See [InternalDocs/structure.md](../InternalDocs/structure.md).

## Approved grammar

The authoritative minimal grammar is [Grammar/gret.ebnf](../Grammar/gret.ebnf). It contains only source syntax explicitly approved by Gret's creator. No other commands or language constructs are implemented.

## Bytecode

The binary format begins with the eight-byte `GRETBC01` header. Opcode `1` is followed by a little-endian 32-bit UTF-8 byte length and that many bytes. Opcode `0` ends the program. Both the Python and C++ runtimes validate the header, opcodes, lengths, and end marker.

## Bootstrap status

Python currently owns the frontend, compiler, and source/bytecode interpreter. C++17 owns an independent native bytecode VM. This is a working foundation for the language, not a mature optimizing compiler or self-hosted compiler yet.

Self-hosting can be considered only after Gret's creator defines enough language features and their exact syntax and semantics.
