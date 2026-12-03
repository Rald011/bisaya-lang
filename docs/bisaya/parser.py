from dataclasses import dataclass, field
from .lexer import tokenize


class ParseError(Exception):
    def __init__(self, msg, line):
        super().__init__(f"Sayop sa linya {line}: {msg}")
        self.line = line


@dataclass
class Literal:
    value: object
    line: int = field(default=0, compare=False)

@dataclass
class Var:
    name: str
    line: int = field(default=0, compare=False)

@dataclass
class Unary:
    op: str
    operand: object
    line: int = field(default=0, compare=False)

@dataclass
class Binary:
    op: str
    left: object
    right: object
    line: int = field(default=0, compare=False)

@dataclass
class Call:
    func: object
    args: list
    line: int = field(default=0, compare=False)

@dataclass
class Let:
    name: str
    value: object
    line: int = field(default=0, compare=False)

@dataclass
class Assign:
    name: str
    value: object
    line: int = field(default=0, compare=False)

@dataclass
class ExprStmt:
    expr: object
    line: int = field(default=0, compare=False)

@dataclass
class If:
    cond: object
    then: list
    otherwise: list
    line: int = field(default=0, compare=False)

@dataclass
class While:
    cond: object
    body: list
    line: int = field(default=0, compare=False)

@dataclass
class For:
    name: str
    start: object
    end: object
    body: list
    line: int = field(default=0, compare=False)

@dataclass
class Func:
    name: str
    params: list
    body: list
    line: int = field(default=0, compare=False)

@dataclass
class Return:
    value: object
    line: int = field(default=0, compare=False)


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
        tok = self.match("HIMO")
        if tok:
            name = self.expect("NAME", "kinahanglan ug ngalan human sa 'himo'").value
            self.expect("=", "kinahanglan ang '='")
            value = self.expression()
            self.end()
            return Let(name, value, tok.line)
        if self.check("KUNG"):
            return self.if_stmt()
        tok = self.match("SAMTANG")
        if tok:
            cond = self.expression()
            return While(cond, self.block(), tok.line)
        tok = self.match("PARA")
        if tok:
            name = self.expect("NAME", "kinahanglan ug ngalan human sa 'para'").value
            self.expect("GIKAN", "kinahanglan ang 'gikan'")
            start = self.expression()
            self.expect("HANGTOD", "kinahanglan ang 'hangtod'")
            end = self.expression()
            return For(name, start, end, self.block(), tok.line)
        tok = self.match("BUHAT")
        if tok:
            name = self.expect("NAME", "kinahanglan ug ngalan sa function").value
            self.expect("(", "kinahanglan ang '('")
            params = []
            if not self.check(")"):
                params.append(self.expect("NAME", "kinahanglan ug parameter").value)
                while self.match(","):
                    params.append(self.expect("NAME", "kinahanglan ug parameter").value)
            self.expect(")", "kinahanglan ang ')'")
            return Func(name, params, self.block(), tok.line)
        tok = self.match("IBALIK")
        if tok:
            value = None if self.check("NEWLINE") else self.expression()
            self.end()
            return Return(value, tok.line)
        if self.check("NAME") and self.t[self.i + 1].type == "=":
            name_tok = self.advance()
            self.advance()
            value = self.expression()
            self.end()
            return Assign(name_tok.value, value, name_tok.line)
        expr = self.expression()
        self.end()
        return ExprStmt(expr, expr.line)

    def if_stmt(self):
        tok = self.advance()
        cond = self.expression()
        then = self.block()
        other = []
        if self.match("KUNG_DILI"):
            other = [self.if_stmt()] if self.check("KUNG") else self.block()
        return If(cond, then, other, tok.line)

    def expression(self):
        return self.logic_or()

    def binary(self, sub, ops):
        left = sub()
        while self.check(*ops):
            tok = self.advance()
            left = Binary(tok.type, left, sub(), tok.line)
        return left

    def logic_or(self):
        return self.binary(self.logic_and, ("O",))

    def logic_and(self):
        return self.binary(self.not_, ("UG",))

    def not_(self):
        tok = self.match("DILI")
        if tok:
            return Unary("dili", self.not_(), tok.line)
        return self.comparison()

    def comparison(self):
        return self.binary(self.term, ("==", "!=", "<", ">", "<=", ">="))

    def term(self):
        return self.binary(self.factor, ("+", "-"))

    def factor(self):
        return self.binary(self.unary, ("*", "/", "%"))

    def unary(self):
        tok = self.match("-")
        if tok:
            return Unary("-", self.unary(), tok.line)
        return self.call()

    def call(self):
        line = self.cur.line
        expr = self.primary()
        while self.match("("):
            args = []
            if not self.check(")"):
                args.append(self.expression())
                while self.match(","):
                    args.append(self.expression())
            self.expect(")", "kinahanglan ang ')'")
            expr = Call(expr, args, line)
        return expr

    def primary(self):
        tok = self.cur
        if tok.type in ("NUMBER", "STRING"):
            self.advance()
            return Literal(tok.value, tok.line)
        if tok.type in ("TINUOD", "BAKAK"):
            self.advance()
            return Literal(tok.type == "TINUOD", tok.line)
        if tok.type == "NAME":
            self.advance()
            return Var(tok.value, tok.line)
        if self.match("("):
            expr = self.expression()
            self.expect(")", "kinahanglan ang ')'")
            return expr
        raise ParseError("wala masabti ang ekspresyon", tok.line)


def parse(source):
    return Parser(tokenize(source)).program()
