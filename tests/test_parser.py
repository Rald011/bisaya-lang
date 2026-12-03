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


def test_nodes_store_source_lines():
    src = (
        "himo x = 1\n"          # 1
        "x = 2\n"               # 2
        "isulat(x)\n"           # 3
        "kung x > 0:\n"         # 4
        "    samtang x < 3:\n"  # 5
        "        x = x + 1\n"   # 6
        "buhat f():\n"          # 7
        "    ibalik -x\n"       # 8
        "f()"                   # 9
    )
    stmts = parse(src)
    assert stmts[0].line == 1 and stmts[0].value.line == 1
    assert stmts[1].line == 2 and stmts[1].value.line == 2
    assert stmts[2].line == 3 and stmts[2].expr.func.line == 3
    assert stmts[3].line == 4 and stmts[3].cond.line == 4
    assert stmts[3].then[0].line == 5 and stmts[3].then[0].cond.line == 5
    assert stmts[3].then[0].body[0].line == 6
    assert stmts[4].line == 7
    assert stmts[4].body[0].line == 8 and stmts[4].body[0].value.line == 8
    assert stmts[5].line == 9
