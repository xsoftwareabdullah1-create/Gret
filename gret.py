#!/usr/bin/env python3
"""Gret language toolchain: interpreter and C++17 compiler."""
import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

class GretError(Exception):
    pass

TOKEN_RE = re.compile(r'(?P<WS>\\s+)|(?P<COMMENT>\\#.*)|(?P<IDENT>[A-Za-z_][A-Za-z0-9_.]*)|(?P<STRING>"(?:\\\\.|[^"\\\\])*"|\'(?:\\\\.|[^\'\\\\])*\')|(?P<SYMBOL>[{}();])')

def lex(source):
    tokens, pos = [], 0
    while pos < len(source):
        m = TOKEN_RE.match(source, pos)
        if not m:
            raise GretError(f"Unexpected character at line {source.count(chr(10), 0, pos)+1}: {source[pos]!r}")
        kind, value = m.lastgroup, m.group()
        if kind not in ("WS", "COMMENT"):
            tokens.append((kind, value, source.count("\\n", 0, pos) + 1))
        pos = m.end()
    tokens.append(("EOF", "", source.count("\\n") + 1))
    return tokens

class Parser:
    def __init__(self, tokens):
        self.tokens, self.index = tokens, 0
    def peek(self):
        return self.tokens[self.index]
    def take(self, expected=None):
        tok = self.peek()
        if expected is not None and tok[1] != expected:
            raise GretError(f"Line {tok[2]}: expected {expected!r}, got {tok[1]!r}")
        self.index += 1
        return tok
    def parse(self):
        self.take("void")
        self.take("{")
        statements = []
        while self.peek()[1] != "}":
            if self.peek()[0] == "EOF":
                raise GretError(f"Line {self.peek()[2]}: missing closing '}}'")
            statements.append(self.statement())
        self.take("}")
        if self.peek()[0] != "EOF":
            tok = self.peek()
            raise GretError(f"Line {tok[2]}: unexpected content after void block")
        return statements
    def statement(self):
        name = self.take()
        if name[1] != "gret.use":
            raise GretError(f"Line {name[2]}: unknown command {name[1]!r}; only gret.use is currently defined")
        self.take("(")
        value_token = self.take()
        if value_token[0] != "STRING":
            raise GretError(f"Line {value_token[2]}: gret.use currently expects a quoted string")
        self.take(")")
        if self.peek()[1] == ";":
            self.take(";")
        value = bytes(value_token[1][1:-1], "utf-8").decode("unicode_escape")
        return ("use", value, name[2])

def parse_file(path):
    try:
        source = Path(path).read_text(encoding="utf-8")
    except OSError as exc:
        raise GretError(str(exc))
    return Parser(lex(source)).parse()

def run_interpreter(ast):
    for kind, value, _line in ast:
        if kind == "use":
            print(value)

def cpp_string(value):
    return '"' + value.replace('\\\\', '\\\\\\\\').replace('"', '\\\\"').replace("\\n", "\\\\n").replace("\\r", "\\\\r").replace("\\t", "\\\\t") + '"'

def compile_cpp(ast, output, cxx):
    lines = ["#include <iostream>", "#include <string>", "", "int main() {"]
    for kind, value, _line in ast:
        if kind == "use":
            lines.append(f"    std::cout << {cpp_string(value)} << std::endl;")
    lines.extend(["    return 0;", "}"])
    cpp_path = Path(output).with_suffix(".cpp")
    cpp_path.write_text("\\n".join(lines) + "\\n", encoding="utf-8")
    compiler = shutil.which(cxx)
    if not compiler:
        raise GretError(f"C++ compiler {cxx!r} not found. Install g++/clang++.")
    exe_path = Path(output)
    if sys.platform == "win32" and exe_path.suffix.lower() != ".exe":
        exe_path = exe_path.with_suffix(".exe")
    result = subprocess.run([compiler, "-std=c++17", "-O2", str(cpp_path), "-o", str(exe_path)])
    if result.returncode:
        raise GretError("C++ compilation failed.")
    print(f"Compiled: {exe_path}")
    print(f"C++ source: {cpp_path}")

def main():
    parser = argparse.ArgumentParser(prog="gret", description="Gret interpreter and C++17 compiler")
    sub = parser.add_subparsers(dest="mode", required=True)
    run = sub.add_parser("run")
    run.add_argument("file")
    compile_cmd = sub.add_parser("compile")
    compile_cmd.add_argument("file")
    compile_cmd.add_argument("-o", "--output", default="a.out")
    compile_cmd.add_argument("--cxx", default="g++")
    args = parser.parse_args()
    if not args.file.endswith(".grt"):
        parser.error("Gret source files must use the .grt extension")
    try:
        ast = parse_file(args.file)
        run_interpreter(ast) if args.mode == "run" else compile_cpp(ast, args.output, args.cxx)
    except GretError as exc:
        print(f"Gret error: {exc}", file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
