import pytest
from bisaya.interpreter import Interpreter, BisayaError


def run(src):
    out = []
    Interpreter(out=out.append).run(src)
    return out


def test_print():
    assert run('isulat("hi")') == ["hi"]


def test_arithmetic():
    assert run("isulat(1 + 2 * 3)") == ["7"]


def test_division():
    assert run("isulat(10 / 2)") == ["5"]
    assert run("isulat(7 / 2)") == ["3.5"]


def test_strings():
    assert run('isulat("a" + "b")') == ["ab"]
    assert run('isulat("n=" + 5)') == ["n=5"]


def test_booleans():
    assert run("isulat(tinuod)") == ["tinuod"]
    assert run("isulat(1 < 2)") == ["tinuod"]


def test_logical_operators():
    assert run("isulat(tinuod ug bakak)") == ["bakak"]
    assert run("isulat(tinuod o bakak)") == ["tinuod"]
    assert run("isulat(dili bakak)") == ["tinuod"]
    assert run("isulat(dili 1 > 2)") == ["tinuod"]


def test_logical_short_circuit():
    assert run("isulat(bakak ug haba(1))") == ["bakak"]
    assert run("isulat(tinuod o haba(1))") == ["tinuod"]


def test_logical_condition():
    src = ("himo x = 3\nkung x > 1 ug x < 5:\n    isulat(\"sulod\")\n"
           "kung dili:\n    isulat(\"gawas\")")
    assert run(src) == ["sulod"]


def test_variables():
    assert run("himo x = 2\nx = x + 1\nisulat(x)") == ["3"]


def test_while():
    src = "himo i = 0\nsamtang i < 3:\n    isulat(i)\n    i = i + 1"
    assert run(src) == ["0", "1", "2"]


def test_for_counts_inclusive():
    src = "para i gikan 1 hangtod 3:\n    isulat(i)"
    assert run(src) == ["1", "2", "3"]


def test_for_empty_range():
    src = "para i gikan 3 hangtod 1:\n    isulat(i)"
    assert run(src) == []


def test_for_inside_function():
    src = ("buhat ihap():\n    para i gikan 1 hangtod 2:\n        isulat(i)\n"
           "ihap()")
    assert run(src) == ["1", "2"]


def test_for_bounds_must_be_numbers():
    with pytest.raises(BisayaError) as e:
        run('para i gikan "a" hangtod 3:\n    isulat(i)')
    assert str(e.value) == "Sayop sa linya 1: numero ra ang puwede sa 'para'"


def test_if_else():
    src = 'kung 1 > 2:\n    isulat("a")\nkung dili:\n    isulat("b")'
    assert run(src) == ["b"]


def test_else_if_chain():
    src = ("himo x = 2\nkung x == 1:\n    isulat(1)\n"
           "kung dili kung x == 2:\n    isulat(2)\nkung dili:\n    isulat(3)")
    assert run(src) == ["2"]


def test_function():
    assert run("buhat add(a, b):\n    ibalik a + b\nisulat(add(2, 3))") == ["5"]


def test_recursion():
    src = ("buhat fact(n):\n    kung n <= 1:\n        ibalik 1\n"
           "    ibalik n * fact(n - 1)\nisulat(fact(5))")
    assert run(src) == ["120"]


def test_assign_outer_variable():
    assert run("himo x = 1\nbuhat f():\n    x = 2\nf()\nisulat(x)") == ["2"]


def test_undefined_variable():
    with pytest.raises(BisayaError):
        run("isulat(wala_ni)")


def test_divide_by_zero():
    with pytest.raises(BisayaError):
        run("isulat(1 / 0)")


def test_wrong_arg_count():
    with pytest.raises(BisayaError):
        run("buhat f(a):\n    ibalik a\nf(1, 2)")


def test_call_non_function():
    with pytest.raises(BisayaError):
        run("himo x = 1\nx()")


def test_error_reports_source_line():
    with pytest.raises(BisayaError) as e:
        run("himo x = 1\nisulat(x + wala_ni)")
    assert str(e.value) == "Sayop sa linya 2: wala nahibaw-i ang 'wala_ni'"


def test_error_line_inside_block():
    with pytest.raises(BisayaError) as e:
        run('himo x = 1\nkung tinuod:\n    isulat(x / 0)')
    assert str(e.value) == "Sayop sa linya 3: dili puwede ang pagbahin sa zero"


def test_error_line_inside_function():
    with pytest.raises(BisayaError) as e:
        run("buhat f():\n    ibalik 1 / 0\nf()")
    assert str(e.value) == "Sayop sa linya 2: dili puwede ang pagbahin sa zero"
