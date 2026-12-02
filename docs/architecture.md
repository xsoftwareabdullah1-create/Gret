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

## Approved grammar

```ebnf
program   = "void", "{", { statement }, "}" ;
statement = "gret.use", "(", string, ")", [ ";" ] ;
```

This grammar contains only the source syntax explicitly approved by Gret's creator. No other commands or language constructs are implemented.

## Bytecode

The binary format begins with the eight-byte `GRETBC01` header. Opcode `1` is followed by a little-endian 32-bit UTF-8 byte length and that many bytes. Opcode `0` ends the program. Both the Python and C++ runtimes validate the header, opcodes, lengths, and end marker.

## Bootstrap status

Python currently owns the frontend, compiler, and source/bytecode interpreter. C++17 owns an independent native bytecode VM. This is a working foundation for the language, not a mature optimizing compiler or self-hosted compiler yet.

Self-hosting can be considered only after Gret's creator defines enough language features and their exact syntax and semantics.
