# Gret compiler architecture

## Active execution pipeline

```text
.grt source -> Python lexer/parser -> Gret instruction list
                                  |-> Python source interpreter
                                  |-> .grbc bytecode compiler
                                           |-> Python bytecode interpreter
                                           |-> C++17 native VM
```

JavaScript is not part of the language implementation or runtime.

## Approved commands and semantics

- `gret.use("text")` prints the text unchanged.
- `gret.use("'arithmetic expression'")` evaluates a numeric expression and prints its result.

Arithmetic supports numeric literals, `+`, `-`, `*`, `/`, `%`, unary signs, and parentheses. Multiplication/division/modulo bind more tightly than addition/subtraction. Division by zero and invalid expressions are errors. The expression evaluator is deliberately restricted; it does not use Python eval and does not allow names, function calls, imports, or other Python syntax.

## Bytecode

The file begins with the eight-byte `GRETBC01` header. Each instruction contains a one-byte opcode, a little-endian 32-bit payload length, and UTF-8 payload. Opcode 1 prints text; opcode 2 evaluates an arithmetic expression; opcode 0 ends the program. Python and C++ VMs implement these operations.

## Bootstrap status

Python owns the frontend, compiler, and Python interpreters. C++17 owns an independent native VM. This is not yet a self-hosted or optimizing compiler. New Gret commands remain creator-defined.
