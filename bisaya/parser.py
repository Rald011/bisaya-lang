from dataclasses import dataclass
from .lexer import tokenize


class ParseError(Exception):
    def __init__(self, msg, line):
        super().__init__(f"Sayop sa linya {line}: {msg}")
        self.line = line


@dataclass
class Literal:
    value: object

@dataclass
class Var:
    name: str

@dataclass
class Unary:
    op: str
    operand: object

@dataclass
class Binary:
    op: str
    left: object
    right: object

@dataclass
class Call:
    func: object
    args: list

@dataclass
class Let:
    name: str
    value: object

@dataclass
class Assign:
    name: str
    value: object

@dataclass
class ExprStmt:
    expr: object

@dataclass
class If:
    cond: object
    then: list
    otherwise: list

@dataclass
class While:
    cond: object
    body: list

@dataclass
class Func:
    name: str
    params: list
    body: list

@dataclass
class Return:
    value: object


class Parser:
    def __init__(self, tokens):
        self.t = tokens
        self.i = 0

    @property
    def cur(self):
        return self.t[self.i]

    def check(self, *types):
        return self.cur.type in types

    def advance(self):
        tok = self.cur
        self.i += 1
        return tok

    def match(self, *types):
        return self.advance() if self.check(*types) else None

    def expect(self, type_, msg):
        if self.check(type_):
            return self.advance()
        raise ParseError(msg, self.cur.line)

    def end(self):
        self.expect("NEWLINE", "kinahanglan ang katapusan sa linya")

    def program(self):
        stmts = []
        while not self.check("EOF"):
            stmts.append(self.statement())
        return stmts

    def block(self):
        self.expect(":", "kinahanglan ang ':'")
        self.expect("NEWLINE", "kinahanglan ug bag-ong linya human sa ':'")
        self.expect("INDENT", "kinahanglan ug indent")
        body = []
        while not self.check("DEDENT", "EOF"):
            body.append(self.statement())
        self.expect("DEDENT", "sayop nga katapusan sa block")
        return body

    def statement(self):
        if self.match("HIMO"):
            name = self.expect("NAME", "kinahanglan ug ngalan human sa 'himo'").value
            self.expect("=", "kinahanglan ang '='")
            value = self.expression()
            self.end()
            return Let(name, value)
        if self.check("KUNG"):
            return self.if_stmt()
        if self.match("SAMTANG"):
            cond = self.expression()
            return While(cond, self.block())
        if self.match("BUHAT"):
            name = self.expect("NAME", "kinahanglan ug ngalan sa function").value
            self.expect("(", "kinahanglan ang '('")
            params = []
            if not self.check(")"):
                params.append(self.expect("NAME", "kinahanglan ug parameter").value)
                while self.match(","):
                    params.append(self.expect("NAME", "kinahanglan ug parameter").value)
            self.expect(")", "kinahanglan ang ')'")
            return Func(name, params, self.block())
        if self.match("IBALIK"):
            value = None if self.check("NEWLINE") else self.expression()
            self.end()
            return Return(value)
        if self.check("NAME") and self.t[self.i + 1].type == "=":
            name = self.advance().value
            self.advance()
            value = self.expression()
            self.end()
            return Assign(name, value)
        expr = self.expression()
        self.end()
        return ExprStmt(expr)

    def if_stmt(self):
        self.advance()
        cond = self.expression()
        then = self.block()
        other = []
        if self.match("KUNG_DILI"):
            other = [self.if_stmt()] if self.check("KUNG") else self.block()
        return If(cond, then, other)

    def expression(self):
        return self.logic_or()

    def binary(self, sub, ops):
        left = sub()
        while self.check(*ops):
            op = self.advance().type
            left = Binary(op, left, sub())
        return left

    def logic_or(self):
        return self.binary(self.logic_and, ("O",))

    def logic_and(self):
        return self.binary(self.not_, ("UG",))

    def not_(self):
        if self.match("DILI"):
            return Unary("dili", self.not_())
        return self.comparison()

    def comparison(self):
        return self.binary(self.term, ("==", "!=", "<", ">", "<=", ">="))

    def term(self):
        return self.binary(self.factor, ("+", "-"))

    def factor(self):
        return self.binary(self.unary, ("*", "/", "%"))

    def unary(self):
        if self.match("-"):
            return Unary("-", self.unary())
        return self.call()

    def call(self):
        expr = self.primary()
        while self.match("("):
            args = []
            if not self.check(")"):
                args.append(self.expression())
                while self.match(","):
                    args.append(self.expression())
            self.expect(")", "kinahanglan ang ')'")
            expr = Call(expr, args)
        return expr

    def primary(self):
        tok = self.cur
        if tok.type in ("NUMBER", "STRING"):
            self.advance()
            return Literal(tok.value)
        if tok.type in ("TINUOD", "BAKAK"):
            self.advance()
            return Literal(tok.type == "TINUOD")
        if tok.type == "NAME":
            self.advance()
            return Var(tok.value)
        if self.match("("):
            expr = self.expression()
            self.expect(")", "kinahanglan ang ')'")
            return expr
        raise ParseError("wala masabti ang ekspresyon", tok.line)


def parse(source):
    return Parser(tokenize(source)).program()
