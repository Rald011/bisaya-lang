import io
import subprocess
import sys
from contextlib import redirect_stdout
from pathlib import Path

import pytest
from bisaya.pytrans import translate, TranslateError
from bisaya.interpreter import Interpreter

ROOT = Path(__file__).resolve().parents[1]


PYTHON_SOURCE = '''
def greet(name):
    return "Maayong buntag, " + name

def countdown(n):
    while n > 0:
        print(n)
        n = n - 1

message = greet("Juan")
print(message)
countdown(3)
'''


def run_bisaya(source):
    out = []
    Interpreter(out=out.append).run(source)
    return out


def test_translate_function_and_loop_matches_python():
    expected = io.StringIO()
    with redirect_stdout(expected):
        exec(compile(PYTHON_SOURCE, "<test>", "exec"), {})

    translated = translate(PYTHON_SOURCE)
    assert run_bisaya(translated) == expected.getvalue().splitlines()


def test_keyword_and_builtin_mapping():
    source = (
        "def f(a):\n"
        "    if not a:\n"
        "        return 0\n"
        "    elif a == 1:\n"
        "        return len(\"abc\")\n"
        "    else:\n"
        "        return int(\"2\")\n"
        "x = f(False)\n"
        "x = x + 1\n"
        "print(str(x), True and False, 1 or 2)\n"
    )
    assert translate(source) == (
        "buhat f(a):\n"
        "    kung (dili a):\n"
        "        ibalik 0\n"
        "    kung dili kung a == 1:\n"
        "        ibalik haba(\"abc\")\n"
        "    kung dili:\n"
        "        ibalik numero(\"2\")\n"
        "himo x = f(bakak)\n"
        "x = x + 1\n"
        "isulat(teksto(x), tinuod ug bakak, 1 o 2)\n"
    )


def test_unsupported_for_reports_line():
    with pytest.raises(TranslateError) as e:
        translate("x = 1\nfor i in range(3):\n    print(i)\n")
    assert str(e.value) == "Sayop sa linya 2: Wala pa suportado: for"


def test_unsupported_list_reports_line():
    with pytest.raises(TranslateError) as e:
        translate("x = 1\ny = [1, 2]\n")
    assert str(e.value) == "Sayop sa linya 2: Wala pa suportado: list"


def test_reserved_variable_name():
    with pytest.raises(TranslateError) as e:
        translate("ug = 1\n")
    assert "linya 1" in str(e.value)
    assert "'ug'" in str(e.value)


def test_cli_from_python(tmp_path):
    path = tmp_path / "program.py"
    path.write_text('print(len("abc"))\n')
    result = subprocess.run(
        [sys.executable, "-m", "bisaya", "from-python", str(path)],
        cwd=ROOT, capture_output=True, text=True, check=True,
    )
    assert result.stdout == 'isulat(haba("abc"))\n'
