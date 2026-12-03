[![tests](https://github.com/Rald011/bisaya-lang/actions/workflows/tests.yml/badge.svg)](https://github.com/Rald011/bisaya-lang/actions/workflows/tests.yml)

# bisaya-lang

A small programming language with Bisaya (Cebuano) keywords, written in Python.
It has a lexer, recursive-descent parser and tree-walking interpreter, with
error messages in Bisaya.

## Quick start

    python -m bisaya run examples/hello.bis
    python -m bisaya
    python -m pytest

The second command starts the REPL (type `gawas` to quit).

## Example

    himo ngalan = "Juan"
    isulat("Maayong buntag, " + ngalan)

    buhat kuhaon(a, b):
        ibalik a + b

    kung kuhaon(2, 3) == 5:
        isulat("tinuod")
    kung dili:
        isulat("bakak")

## Keywords

| Bisaya | Meaning |
|---|---|
| `himo` | declare a variable |
| `isulat(...)` | print |
| `kung` / `kung dili` | if / else (chain with `kung dili kung`) |
| `samtang` | while loop |
| `buhat` | define a function |
| `ibalik` | return |
| `tinuod` / `bakak` | true / false |

Built-ins: `isulat`, `haba` (length), `numero` (to number), `teksto` (to text).

## Project layout

- `bisaya/lexer.py` turns source into tokens (with indentation handling)
- `bisaya/parser.py` builds the syntax tree
- `bisaya/interpreter.py` runs it
- `bisaya/cli.py` is the file runner and REPL
- `tests/` has the pytest suite (36 tests)

## Roadmap

- `para` loops and lists
- more built-ins
- web playground

## Try it online

Live playground: https://rald011.github.io/bisaya-lang/
