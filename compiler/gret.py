#!/usr/bin/env python3
"""Gret's independent Python bootstrap compiler and interpreter."""
from __future__ import annotations

import argparse
import ast
import operator
import re
import struct
import json
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

MAGIC = b"GRETBC01"


@dataclass(frozen=True)
class Output:
    value: str


@dataclass(frozen=True)
class Calculate:
    expression: str


@dataclass(frozen=True)
class Input:
    prompt: str


@dataclass(frozen=True)
class ButtonClick:
    label: str = "Click"


def calculate(expression: str) -> int | float:
    """Evaluate only numeric literals and the approved arithmetic operators."""
    try:
        tree = ast.parse(expression, mode="eval")
    except SyntaxError as exc:
        raise ValueError(f"invalid calculation: {expression!r}") from exc

    binary = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Mod: operator.mod,
    }
    unary = {ast.UAdd: operator.pos, ast.USub: operator.neg}

    def visit(node):
        if isinstance(node, ast.Expression):
            return visit(node.body)
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            literal = ast.get_source_segment(expression, node)
            if not literal or not re.fullmatch(r"\d+(?:\.\d+)?", literal):
                raise ValueError("use ordinary decimal numeric literals")
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in binary:
            left, right = visit(node.left), visit(node.right)
            try:
                return binary[type(node.op)](left, right)
            except ZeroDivisionError as exc:
                raise ValueError("division or modulo by zero") from exc
        if isinstance(node, ast.UnaryOp) and type(node.op) in unary:
            return unary[type(node.op)](visit(node.operand))
        raise ValueError("calculations allow only numbers, +, -, *, /, %, and parentheses")

    return visit(tree)


def strip_comments(source: str) -> str:
    """Remove creator-defined ~~~ line comments, including trailing comments."""
    return re.sub(r"~~~[^\r\n]*", "", source)


def parse(source: str) -> list[Output | Calculate | Input | ButtonClick]:
    source = strip_comments(source)
    tokens: list[tuple[str, str]] = []
    i = 0
    while i < len(source):
        ch = source[i]
        if ch.isspace():
            i += 1
        elif ch in '{}();':
            tokens.append((ch, ch))
            i += 1
        elif ch == '"':
            i += 1
            value = []
            while i < len(source) and source[i] != '"':
                if source[i] == "\\":
                    i += 1
                    if i >= len(source):
                        raise ValueError("unfinished escape in string")
                    escapes = {"n": "\n", "r": "\r", "t": "\t", '"': '"', "\\": "\\"}
                    if source[i] not in escapes:
                        raise ValueError(f"unsupported string escape: \\{source[i]}")
                    value.append(escapes[source[i]])
                else:
                    value.append(source[i])
                i += 1
            if i >= len(source):
                raise ValueError("unterminated string literal")
            i += 1
            tokens.append(("STRING", "".join(value)))
        elif ch.isascii() and (ch.isalpha() or ch == "_"):
            start = i
            while i < len(source) and source[i].isascii() and (source[i].isalnum() or source[i] in "_."):
                i += 1
            tokens.append(("IDENT", source[start:i]))
        else:
            raise ValueError(f"unexpected character: {ch!r}")

    pos = 0

    def take(expected_kind: str, expected_label: str | None = None) -> str:
        nonlocal pos
        if pos >= len(tokens) or tokens[pos][0] != expected_kind:
            got = tokens[pos] if pos < len(tokens) else "end of file"
            raise ValueError(f"expected {expected_label or expected_kind}, got {got}")
        value = tokens[pos][1]
        pos += 1
        return value

    if take("IDENT", "'void'") != "void":
        raise ValueError("program must start with 'void'")
    take("{", "'{'")
    program: list[Output | Calculate | Input | ButtonClick] = []
    while pos < len(tokens) and tokens[pos][0] != "}":
        command = take("IDENT", "Gret command")
        if command == "button":
            take("(", "'('")
            if take("IDENT", "'input'") != "input":
                raise ValueError("button expects input(click)")
            take("(", "'('")
            if take("IDENT", "'click'") != "click":
                raise ValueError("button currently supports input(click)")
            take(")", "')'")
            take(")", "')'")
            program.append(ButtonClick())
        elif command == "gret.input":
            take("(", "'('")
            if take("IDENT", "'take'") != "take":
                raise ValueError("gret.input expects take(prompt())")
            take("(", "'('")
            prompt = take("STRING", "input prompt string")
            take("(", "'('")
            take(")", "')'")
            take(")", "')'")
            take(")", "')'")
            program.append(Input(prompt))
        elif command == "gret.use":
            take("(", "'('")
            value = take("STRING", "quoted string")
            take(")", "')'")
            if pos < len(tokens) and tokens[pos][0] == ";":
                pos += 1
            if len(value) >= 2 and value[0] == "'" and value[-1] == "'":
                expression = value[1:-1]
                calculate(expression)
                program.append(Calculate(expression))
            else:
                program.append(Output(value))
        else:
            raise ValueError(f"unknown command {command!r}; supported commands: gret.use, gret.input(take(...())), and button(input(click))")
        if pos < len(tokens) and tokens[pos][0] == ";":
            pos += 1
    take("}", "'}'")
    if pos != len(tokens):
        raise ValueError("unexpected content after void block")
    return program


def encode(program: list[Output | Calculate | Input | ButtonClick]) -> bytes:
    data = bytearray(MAGIC)
    for instruction in program:
        opcode = 3 if isinstance(instruction, ButtonClick) else (4 if isinstance(instruction, Input) else (2 if isinstance(instruction, Calculate) else 1))
        raw = (instruction.expression if opcode == 2 else (instruction.value if opcode == 1 else (instruction.prompt if opcode == 4 else instruction.label))).encode("utf-8")
        if len(raw) > 0xFFFFFFFF:
            raise ValueError("instruction too large for Gret bytecode")
        data.append(opcode)
        data.extend(struct.pack("<I", len(raw)))
        data.extend(raw)
    data.append(0)
    return bytes(data)


def decode(data: bytes) -> list[Output | Calculate | Input | ButtonClick]:
    if not data.startswith(MAGIC):
        raise ValueError("invalid Gret bytecode header")
    pos = len(MAGIC)
    result: list[Output | Calculate | Input | ButtonClick] = []
    while True:
        if pos >= len(data):
            raise ValueError("truncated Gret bytecode")
        opcode = data[pos]
        pos += 1
        if opcode == 0:
            if pos != len(data):
                raise ValueError("trailing data after Gret bytecode end")
            return result
        if opcode not in (1, 2, 3, 4):
            raise ValueError(f"unknown Gret bytecode opcode: {opcode}")
        if pos + 4 > len(data):
            raise ValueError("truncated instruction length")
        length = struct.unpack_from("<I", data, pos)[0]
        pos += 4
        if pos + length > len(data):
            raise ValueError("truncated instruction data")
        try:
            value = data[pos:pos + length].decode("utf-8")
        except UnicodeDecodeError as exc:
            raise ValueError("invalid UTF-8 in bytecode") from exc
        pos += length
        instruction = Output(value) if opcode == 1 else (Calculate(value) if opcode == 2 else (ButtonClick(value) if opcode == 3 else Input(value)))
        if opcode == 2:
            calculate(value)
        if opcode == 3 and value != "Click":
            raise ValueError("invalid Gret button bytecode label")
        result.append(instruction)


def execute(program: list[Output | Calculate | Input | ButtonClick]) -> list[str]:
    input_values: list[str] = []
    for instruction in program:
        if isinstance(instruction, ButtonClick):
            raise ValueError("button(input(click)) requires the Gret web target; run the .grt source file")
        if isinstance(instruction, Input):
            input_values.append(input(instruction.prompt))
            continue
        value = instruction.value if isinstance(instruction, Output) else calculate(instruction.expression)
        print(value)
    return input_values


def launch_android_native(program: list[Output | Calculate | Input | ButtonClick], title: str) -> None:
    """Launch the installed Gret Android companion and render native Android widgets."""
    if any(isinstance(item, Input) for item in program):
        raise ValueError("gret.input is terminal-only; it cannot be combined with the Android native button window")
    am = shutil.which("am")
    if not am:
        raise ValueError("Android Activity Manager 'am' was not found. Run Gret inside the Android/Termux environment.")
    package = "com.gret.runtime"
    activity = f"{package}/.MainActivity"
    items = []
    for instruction in program:
        if isinstance(instruction, Output):
            items.append({"type": "text", "value": instruction.value})
        elif isinstance(instruction, Calculate):
            items.append({"type": "text", "value": str(calculate(instruction.expression))})
        elif isinstance(instruction, ButtonClick):
            items.append({"type": "button", "value": "Click"})
    payload = json.dumps(items, ensure_ascii=False, separators=(",", ":"))
    result = subprocess.run(
        [am, "start", "-n", activity, "--es", "gret_title", title, "--es", "gret_program", payload],
        check=False, capture_output=True, text=True,
    )
    if result.returncode != 0:
        detail = (result.stderr or result.stdout).strip()
        raise ValueError(
            "Could not launch Gret Native Runtime. Install android-runtime/app/build/outputs/apk/debug/app-debug.apk "
            f"first. Android says: {detail or 'Activity launch failed'}"
        )



def repl() -> int:
    """Interactive terminal loop. Each entry is a complete void block."""
    print("Gret interactive mode. Type help for commands.")
    print("REPL controls: help, clear, exit, quit")
    while True:
        try:
            line = input("gret> ")
            command = line.strip().lower()
            if command in {"exit", "quit"}:
                return 0
            if command in {"help", "?"}:
                print("Gret REPL commands:")
                print("  help, ?       Show this help")
                print("  clear         Clear the terminal")
                print("  exit, quit    Leave the REPL")
                print("Gret programs must use a void block:")
                print('  void { gret.use("Hello") }')
                print("  void { gret.use(\"'22+3'\") }  # prints 25")
                print("Supported statements: gret.use(...), gret.input(take(...())), button(input(click))")
                continue
            if command == "clear":
                # Terminal control only; this is not a Gret source-language command.
                print("\033[2J\033[H", end="", flush=True)
                continue
            if not line.strip():
                continue

            lines = [line]
            first = line.strip()
            if not first.startswith("void"):
                program = parse(line)
            else:
                source = "\n".join(lines)
                while source.count("{") > source.count("}"):
                    lines.append(input("....> "))
                    source = "\n".join(lines)
                program = parse(source)

            if any(isinstance(item, ButtonClick) for item in program):
                print("Save the program as a .grt file and run it in Android to open the native Gret window.")
            else:
                execute(program)
        except EOFError:
            print()
            return 0
        except KeyboardInterrupt:
            print("\nUse exit to leave Gret.")
        except ValueError as exc:
            print(f"Gret error: {exc}", file=sys.stderr)


def main() -> int:
    parser = argparse.ArgumentParser(prog="gret", description="Gret compiler and interpreter")
    sub = parser.add_subparsers(dest="command", required=False)
    for name in ("run", "compile", "exec"):
        cmd = sub.add_parser(name)
        cmd.add_argument("file")
        if name == "compile":
            cmd.add_argument("-o", "--output")
    argv = sys.argv[1:]
    if not argv:
        return repl()
    # Convenience form: `gret program.grt` means `gret run program.grt`.
    if argv and argv[0] not in {"run", "compile", "exec", "-h", "--help"} and not argv[0].startswith("-"):
        argv.insert(0, "run")
    args = parser.parse_args(argv)
    path = Path(args.file)
    try:
        if args.command in ("run", "compile") and path.suffix != ".grt":
            raise ValueError("Gret source files must use the .grt extension")
        if args.command == "run":
            program = parse(path.read_text(encoding="utf-8"))
            if any(isinstance(item, ButtonClick) for item in program):
                launch_android_native(program, path.stem)
                print("Opened Gret native Android window.")
            else:
                execute(program)
        elif args.command == "compile":
            output = Path(args.output) if args.output else path.with_suffix(".grbc")
            output.write_bytes(encode(parse(path.read_text(encoding="utf-8"))))
            print(f"Compiled Gret bytecode: {output}")
        else:
            execute(decode(path.read_bytes()))
    except (OSError, ValueError, OverflowError) as exc:
        print(f"Gret error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
