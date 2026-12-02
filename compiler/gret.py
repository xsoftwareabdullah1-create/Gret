#!/usr/bin/env python3
"""Gret's independent Python bootstrap compiler and interpreter.

The grammar intentionally implements only syntax approved by Gret's creator.
Bytecode format is shared with runtime/vm.cpp.
"""
from __future__ import annotations

import argparse
import struct
import sys
from dataclasses import dataclass
from pathlib import Path

MAGIC = b"GRETBC01"


@dataclass(frozen=True)
class Output:
    value: str


def parse(source: str) -> list[Output]:
    # A small tokenizer keeps strings, braces and identifiers unambiguous.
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
            while i < len(source) and (source[i].isascii() and (source[i].isalnum() or source[i] in "_.") ):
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

    take("IDENT", "'void'")
    if tokens[0][1] != "void":
        raise ValueError("program must start with 'void'")
    take("{", "'{'")
    program: list[Output] = []
    while pos < len(tokens) and tokens[pos][0] != "}":
        command = take("IDENT", "Gret command")
        if command != "gret.use":
            raise ValueError(f"unknown command {command!r}; only creator-approved gret.use is defined")
        take("(", "'('")
        value = take("STRING", "quoted string")
        take(")", "')'")
        if pos < len(tokens) and tokens[pos][0] == ";":
            pos += 1
        program.append(Output(value))
    take("}", "'}'")
    if pos != len(tokens):
        raise ValueError("unexpected content after void block")
    return program


def encode(program: list[Output]) -> bytes:
    data = bytearray(MAGIC)
    for instruction in program:
        raw = instruction.value.encode("utf-8")
        if len(raw) > 0xFFFFFFFF:
            raise ValueError("string too large for Gret bytecode")
        data.append(1)
        data.extend(struct.pack("<I", len(raw)))
        data.extend(raw)
    data.append(0)
    return bytes(data)


def decode(data: bytes) -> list[Output]:
    if not data.startswith(MAGIC):
        raise ValueError("invalid Gret bytecode header")
    pos = len(MAGIC)
    result: list[Output] = []
    while True:
        if pos >= len(data):
            raise ValueError("truncated Gret bytecode")
        opcode = data[pos]
        pos += 1
        if opcode == 0:
            if pos != len(data):
                raise ValueError("trailing data after Gret bytecode end")
            return result
        if opcode != 1:
            raise ValueError(f"unknown Gret bytecode opcode: {opcode}")
        if pos + 4 > len(data):
            raise ValueError("truncated string length")
        length = struct.unpack_from("<I", data, pos)[0]
        pos += 4
        if pos + length > len(data):
            raise ValueError("truncated string data")
        try:
            value = data[pos:pos + length].decode("utf-8")
        except UnicodeDecodeError as exc:
            raise ValueError("invalid UTF-8 in bytecode") from exc
        pos += length
        result.append(Output(value))


def main() -> int:
    parser = argparse.ArgumentParser(prog="gret", description="Gret compiler and interpreter")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("run", "compile", "exec"):
        cmd = sub.add_parser(name)
        cmd.add_argument("file")
        if name == "compile":
            cmd.add_argument("-o", "--output")
    args = parser.parse_args()
    path = Path(args.file)
    try:
        if args.command in ("run", "compile") and path.suffix != ".grt":
            raise ValueError("Gret source files must use the .grt extension")
        if args.command == "run":
            for instruction in parse(path.read_text(encoding="utf-8")):
                print(instruction.value)
        elif args.command == "compile":
            output = Path(args.output) if args.output else path.with_suffix(".grbc")
            output.write_bytes(encode(parse(path.read_text(encoding="utf-8"))))
            print(f"Compiled Gret bytecode: {output}")
        else:
            for instruction in decode(path.read_bytes()):
                print(instruction.value)
    except (OSError, ValueError) as exc:
        print(f"Gret error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
