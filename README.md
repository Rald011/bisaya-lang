[![tests](https://github.com/Rald011/bisaya-lang/actions/workflows/tests.yml/badge.svg)](https://github.com/Rald011/bisaya-lang/actions/workflows/tests.yml)

# bisaya-lang

A small programming language with Bisaya (Cebuano) keywords, written in Python.
It has a lexer, recursive-descent parser and tree-walking interpreter, with
error messages in Bisaya.

## Quickstart

Tested in CI with Python 3.11.

Here is the whole of `examples/hello.bis`:

    isulat("Maayong buntag, kalibutan!")

Run it:

    python -m bisaya run examples/hello.bis

Expected output:

    Maayong buntag, kalibutan!

`python -m bisaya` starts the REPL (type `gawas` to quit), and
`python -m pytest` runs the test suite.

## Example

    himo ngalan = "Juan"
    isulat("Maayong buntag, " + ngalan)

    buhat kuhaon(a, b):
        ibalik a + b

    kung kuhaon(2, 3) == 5:
        isulat("tinuod")
    kung dili:
        isulat("bakak")

## Language reference

### Keywords

| Bisaya | Meaning |
|---|---|
| `himo` | declare a variable |
| `kung` / `kung dili` | if / else |
| `kung dili kung` | else if |
| `samtang` | while loop |
| `para` / `gikan` / `hangtod` | for loop; `para i gikan 1 hangtod 5:` counts 1 through 5 |
| `buhat` | define a function |
| `ibalik` | return a value (bare `ibalik` returns `wala`) |
| `tinuod` / `bakak` | true / false |
| `ug` / `o` / `dili` | and / or / not |

`himo` declares and assigns in one step. A plain `=` updates a variable that
already exists. Blocks are indented with spaces, strings use double quotes, and
`#` starts a comment.

### Operators

| Operator | Use |
|---|---|
| `+` `-` `*` `/` `%` | arithmetic; `+` also joins when either side is text |
| `==` `!=` `<` `>` `<=` `>=` | comparison |
| `ug`, `o`, `dili` | logical and, or, not; `ug` and `o` short-circuit |
| unary `-` | negate a number |
| `=` | assign to an existing variable |

From lowest to highest, precedence is `o`, `ug`, `dili`, comparisons, `+` `-`,
`*` `/` `%`, unary `-`, then calls. Parentheses override it. Numbers are
integers or decimals; division returns a whole number when the result is exact
(`10 / 2` is `5`, `7 / 2` is `3.5`).

### Built-ins

| Name | Does |
|---|---|
| `isulat(...)` | print its arguments, separated by spaces |
| `haba(teksto)` | length of a string |
| `numero(value)` | convert to a number |
| `teksto(value)` | convert to text |

`isulat` shows `tinuod`, `bakak`, and `wala` for true, false, and no value.

### Examples

Declare and update a variable:

    himo ngalan = "Juan"
    himo edad = 20
    edad = edad + 1
    isulat(ngalan + " " + edad)   # Juan 21

Branch with `kung`, `kung dili`, and `kung dili kung`:

    himo grado = 85

    kung grado >= 90:
        isulat("maayo kaayo")
    kung dili kung grado >= 80:
        isulat("maayo")
    kung dili:
        isulat("kinahanglan og praktis")

Loop with `samtang`:

    himo i = 0
    samtang i < 3:
        isulat(i)
        i = i + 1

Loop a fixed range with `para ... gikan ... hangtod ...` (both bounds included):

    para i gikan 1 hangtod 5:
        isulat(i)

Output:

    1
    2
    3
    4
    5

Define a function and return from it with `buhat` / `ibalik`:

    buhat kuhaon(a, b):
        ibalik a + b

    isulat(kuhaon(2, 3))

## Python to Bisaya

`python -m bisaya from-python file.py` reads a Python file and prints the
Bisaya equivalent to stdout. It only translates; it does not run the result.

Given this Python `countdown.py`:

    n = 3
    while n > 0:
        print(n)
        n = n - 1

The output is:

    himo n = 3
    samtang n > 0:
        isulat(n)
        n = n - 1

The first assignment to a name becomes `himo`; later assignments update it
with `=`.

| Python | Bisaya |
|---|---|
| `print(...)` | `isulat(...)` |
| `len(...)` | `haba(...)` |
| `int(...)`, `float(...)` | `numero(...)` |
| `str(...)` | `teksto(...)` |
| `True` / `False` | `tinuod` / `bakak` |
| `and` / `or` / `not` | `ug` / `o` / `dili` |
| `if` / `elif` / `else` | `kung` / `kung dili kung` / `kung dili` |
| `while` | `samtang` |
| `for i in range(...)` | `para i gikan ... hangtod ...` (one arg starts at `0`; `hangtod` is inclusive, so `stop` becomes `stop - 1`) |
| `def` | `buhat` |
| `return` | `ibalik` |

Not supported yet: `for` loops over non-`range` iterables (such as a list)
and `range(...)` with a step, plus lists, classes, and imports. The translator
stops at the first one with an error naming the line and the construct:

    Sayop sa linya N: Wala pa suportado: for

`N` is the line in the Python file. The message names the construct: `for` for
an unsupported `for` loop, and `list`, `class`, or `import` for the others.

## How it works

`bisaya/lexer.py` reads the source line by line and produces tokens for numbers,
double-quoted strings, names, keywords, and operators. Leading spaces become
`INDENT` and `DEDENT` tokens, blank lines and `#` comments are skipped, tabs are
rejected, and `kung dili` is recognized as a single token.

`bisaya/parser.py` is a recursive-descent parser. It walks the tokens, checks
the required `:`, newline, and indent around blocks, and builds an AST of
dataclasses such as `Literal`, `Binary`, `Let`, `If`, `While`, `Func`, and
`Return`. Every node records its source line.

`bisaya/interpreter.py` walks the AST with a chain of `Environment` scopes.
Functions capture their defining environment, `ibalik` unwinds a call with a
`ReturnSignal` exception, and the four built-ins are installed in the global
environment at startup.

Lexer, parser, and runtime errors all use the same format:
`Sayop sa linya N: <message>`, for example
`Sayop sa linya 2: wala nahibaw-i ang 'wala_ni'`. Runtime errors take their line
from the AST node that failed, so errors inside blocks and functions still point
at the right source line. A missing file prints
`Sayop: dili makita ang file '<path>'` without a line number.

## Project layout

- `bisaya/lexer.py` turns source into tokens (with indentation handling)
- `bisaya/parser.py` builds the syntax tree
- `bisaya/interpreter.py` runs it
- `bisaya/cli.py` is the file runner and REPL
- `bisaya/pytrans.py` translates Python to Bisaya
- `tests/` has the pytest suite (60 tests)

## Roadmap

- lists
- more built-ins

## Try it online

Live playground: https://rald011.github.io/bisaya-lang/

## License

Copyright 2026 Rald011.

Apache License 2.0. See [LICENSE](LICENSE).
