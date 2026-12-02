# Gret bootstrap architecture

## Current pipeline

```text
.grt source
   |
   v
Rust lexer -> Gret parser -> Gret instruction representation
                               |                    |
                               v                    v
                         Gret interpreter     Gret bytecode compiler
                                                    |
                                                    v
                                             .grbc bytecode
                                                    |
                                                    v
                                               Gret VM
```

## Language grammar currently approved

```ebnf
program   = "void", "{", { statement }, "}" ;
statement = "gret.use", "(", string, ")", [ ";" ] ;
```

No additional language commands are implemented. Unknown commands fail with an error.

## Runtime and bytecode

The bootstrap toolchain is a Rust executable using only the Rust standard library. It does not delegate parsing, interpretation, or compilation to Python or C++. JavaScript is an optional generated output target; running that output requires Node.js or another JavaScript runtime.

The compiler emits the Gret bytecode format, beginning with the `GRETBC01` magic header. The initial instruction set contains an output instruction for the one creator-approved statement. The JavaScript backend emits equivalent `console.log(...)` statements with string escaping. Both backends consume the same parsed instruction representation, so they cannot silently diverge in source grammar. The VM validates the header, opcodes, lengths, UTF-8 data, and end marker before completing execution.

## Self-hosting roadmap

The Rust implementation is a bootstrap compiler/interpreter, not yet a self-hosted compiler. Self-hosting requires additional creator-approved Gret language capabilities (for example, data structures, control flow, functions, and file/build facilities). Those must not be added without the creator defining their syntax and semantics.
