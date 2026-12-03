import pytest
from bisaya.lexer import tokenize, LexError


def types(src):
    return [t.type for t in tokenize(src)]


def test_variable():
    assert types("himo x = 5") == ["HIMO", "NAME", "=", "NUMBER", "NEWLINE", "EOF"]


def test_string():
    toks = tokenize('isulat("Maayong buntag")')
    assert [t.type for t in toks] == ["NAME", "(", "STRING", ")", "NEWLINE", "EOF"]
    assert toks[2].value == "Maayong buntag"


def test_kung_dili():
    assert types("kung dili:") == ["KUNG_DILI", ":", "NEWLINE", "EOF"]


def test_logical_keywords():
    assert types("a ug b o dili c") == [
        "NAME", "UG", "NAME", "O", "DILI", "NAME", "NEWLINE", "EOF"]


def test_booleans():
    assert types("tinuod bakak")[:2] == ["TINUOD", "BAKAK"]


def test_float():
    assert tokenize("2.5")[0].value == 2.5


def test_operators():
    assert types("a <= 3") == ["NAME", "<=", "NUMBER", "NEWLINE", "EOF"]


def test_comments_and_blank_lines():
    src = "# comment\n\nhimo a = 1  # ok"
    assert types(src) == ["HIMO", "NAME", "=", "NUMBER", "NEWLINE", "EOF"]


def test_indent_dedent():
    t = types("samtang tinuod:\n    isulat(1)\nisulat(2)")
    assert t.index("INDENT") < t.index("DEDENT")


def test_bad_character():
    with pytest.raises(LexError):
        tokenize("himo x = @")


def test_bad_indent():
    with pytest.raises(LexError):
        tokenize("samtang tinuod:\n        a\n    b")
