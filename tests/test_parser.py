import pytest
from bisaya.parser import *


def test_let():
    assert parse("himo x = 5") == [Let("x", Literal(5))]


def test_assign():
    assert parse("x = 1") == [Assign("x", Literal(1))]


def test_precedence():
    assert parse("1 + 2 * 3") == [ExprStmt(
        Binary("+", Literal(1), Binary("*", Literal(2), Literal(3))))]


def test_parens():
    assert parse("(1 + 2) * 3") == [ExprStmt(
        Binary("*", Binary("+", Literal(1), Literal(2)), Literal(3)))]


def test_logical_precedence():
    assert parse("tinuod o bakak ug dili tinuod") == [ExprStmt(
        Binary("O", Literal(True),
               Binary("UG", Literal(False), Unary("dili", Literal(True)))))]


def test_not_binds_tighter_than_comparison():
    assert parse("dili 1 == 2") == [ExprStmt(
        Unary("dili", Binary("==", Literal(1), Literal(2))))]


def test_call():
    assert parse('isulat("hi")') == [ExprStmt(Call(Var("isulat"), [Literal("hi")]))]


def test_if_else():
    node = parse("kung x > 1:\n    isulat(1)\nkung dili:\n    isulat(2)")[0]
    assert isinstance(node, If)
    assert len(node.then) == 1 and len(node.otherwise) == 1


def test_while():
    node = parse("samtang tinuod:\n    isulat(1)")[0]
    assert node == While(Literal(True), [ExprStmt(Call(Var("isulat"), [Literal(1)]))])


def test_func():
    assert parse("buhat add(a, b):\n    ibalik a + b") == [
        Func("add", ["a", "b"], [Return(Binary("+", Var("a"), Var("b")))])]


def test_missing_colon():
    with pytest.raises(ParseError):
        parse("samtang tinuod\n    isulat(1)")


def test_missing_paren():
    with pytest.raises(ParseError):
        parse("isulat(1")
