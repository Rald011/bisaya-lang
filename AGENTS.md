# Project guidance

## Project

- Bisaya Lang is a small programming language with Bisaya (Cebuano) keywords, written in Python.
- It has a lexer, a recursive-descent parser, and a tree-walking interpreter.

## Pipeline

- Lexer: `bisaya/lexer.py` turns source into tokens and handles indentation.
- Parser: `bisaya/parser.py` builds the syntax tree.
- Interpreter: `bisaya/interpreter.py` executes the syntax tree.
- Translator: `bisaya/pytrans.py` converts Python source into Bisaya.
- CLI: `bisaya/cli.py` provides the file runner and REPL through `bisaya/__main__.py`.

## Commands

- Run a file: `python -m bisaya run examples/hello.bis`
- Start the REPL: `python -m bisaya`
- Translate Python: `python -m bisaya from-python file.py`
- Run the tests in `tests/`: `python -m pytest`

## Playground

- A web playground using Pyodide is built and served from `docs/` on GitHub Pages at rald011.github.io/bisaya-lang.
- After changing `bisaya/__init__.py`, `bisaya/lexer.py`, `bisaya/parser.py`, or `bisaya/interpreter.py`, run `sh sync-docs.sh` and commit `docs/bisaya` with the change. README-only edits do not need this.

## Agent rules

- This is a Python repository. Never load web UI skills.
