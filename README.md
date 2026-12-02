# Gret

Gret is an independent programming language project. Source files use the `.grt` extension.

## First confirmed program

```gret
void {
    gret.use("hii")
}
```

Output:

```text
hii
```

This repository starts with the Python interpreter and C++17 native compiler backend. Only syntax explicitly decided by the language designer is implemented: `void { ... }` and `gret.use("...")`.

## Requirements

- Python 3.8+
- C++17 compiler (`clang++` or `g++`) for native compilation

## Run

```sh
python3 gret.py run examples/hello.grt
```

## Compile

```sh
python3 gret.py compile examples/hello.grt --cxx clang++ -o hello
./hello
```

## Tests

```sh
python3 -m unittest discover -s tests -v
```

See `docs/` for the toolchain overview. Gret commands and syntax are defined by the language designer; do not add new commands without approval.
