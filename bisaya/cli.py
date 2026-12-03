import sys
from .lexer import LexError
from .parser import ParseError
from .interpreter import Interpreter, BisayaError
from .pytrans import translate, TranslateError

ERRORS = (LexError, ParseError, BisayaError)
sys.setrecursionlimit(4000)


def run_file(path):
    try:
        with open(path, encoding="utf-8") as f:
            source = f.read()
    except OSError:
        print(f"Sayop: dili makita ang file '{path}'", file=sys.stderr)
        return 1
    try:
        Interpreter().run(source)
    except ERRORS as e:
        print(e, file=sys.stderr)
        return 1
    return 0


def from_python(path):
    try:
        with open(path, encoding="utf-8") as f:
            source = f.read()
    except OSError:
        print(f"Sayop: dili makita ang file '{path}'", file=sys.stderr)
        return 1
    try:
        print(translate(source), end="")
    except TranslateError as e:
        print(e, file=sys.stderr)
        return 1
    return 0


def repl():
    interp = Interpreter()
    print("Bisaya-lang REPL. Isulat ang 'gawas' aron mogawas.")
    while True:
        try:
            line = input(">>> ")
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if line.strip() == "gawas":
            break
        lines = [line]
        if line.rstrip().endswith(":"):
            while True:
                try:
                    more = input("... ")
                except (EOFError, KeyboardInterrupt):
                    break
                if not more.strip():
                    break
                lines.append(more)
        try:
            interp.run("\n".join(lines))
        except ERRORS as e:
            print(e)
    return 0


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        return repl()
    if argv[0] == "run" and len(argv) == 2:
        return run_file(argv[1])
    if argv[0] == "from-python" and len(argv) == 2:
        return from_python(argv[1])
    print("Gamit: python -m bisaya [run file.bis | from-python file.py]",
          file=sys.stderr)
    return 2
