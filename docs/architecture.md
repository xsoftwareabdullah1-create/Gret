# Gret compiler architecture

## Active execution pipeline

```text
.grt source -> Python lexer/parser -> Gret instruction list
                                  |-> Python source interpreter
                                  |-> .grbc bytecode compiler
                                           |-> Python bytecode interpreter
                                           |-> C++17 native VM
                                  |-> standalone offline HTML output
```

JavaScript is not part of the Gret compiler or interpreter. The offline HTML target uses native browser HTML/CSS, has no JavaScript, and loads no external resources.

## Approved commands and semantics

- `gret.use("text")` prints the text unchanged.
- `gret.use("'arithmetic expression'")` evaluates a numeric expression and prints its result.
- `button(input(click))` creates a native HTML button in the offline browser target. Clicking it reveals `Button clicked` using a local fragment and CSS.

Arithmetic supports numeric literals, `+`, `-`, `*`, `/`, `%`, unary signs, and parentheses. Multiplication/division/modulo bind more tightly than addition/subtraction. Division by zero and invalid expressions are errors. The expression evaluator is deliberately restricted; it does not use Python eval and does not allow names, function calls, imports, or other Python syntax.

## Bytecode

The file begins with the eight-byte `GRETBC01` header. Each instruction contains a one-byte opcode, a little-endian 32-bit payload length, and UTF-8 payload. Opcode 1 prints text; opcode 2 evaluates an arithmetic expression; opcode 3 represents the creator-approved button; opcode 0 ends the program. The Python frontend writes standalone HTML for button programs. The C++ VM recognizes opcode 3 and reports that GUI instructions must use the web target.

## Bootstrap status

Python owns the frontend, compiler, source interpreter, bytecode interpreter, and HTML output. C++17 owns an independent native bytecode VM. This is not yet a self-hosted or optimizing compiler. New Gret commands remain creator-defined.
