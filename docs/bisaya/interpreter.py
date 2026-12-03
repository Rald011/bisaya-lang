import operator
from .parser import (parse, Literal, Var, Unary, Binary, Call, Let, Assign,
                     ExprStmt, If, While, For, Func, Return)


class BisayaError(Exception):
    def __init__(self, msg, line=None):
        self.msg = msg
        self.line = line
        super().__init__(msg)

    def __str__(self):
        if self.line is None:
            return f"Sayop: {self.msg}"
        return f"Sayop sa linya {self.line}: {self.msg}"


class ReturnSignal(Exception):
    def __init__(self, value, line=None):
        self.value = value
        self.line = line


class Environment:
    def __init__(self, parent=None):
        self.vars = {}
        self.parent = parent

    def define(self, name, value):
        self.vars[name] = value

    def get(self, name):
        env = self
        while env:
            if name in env.vars:
                return env.vars[name]
            env = env.parent
        raise BisayaError(f"wala nahibaw-i ang '{name}'")

    def assign(self, name, value):
        env = self
        while env:
            if name in env.vars:
                env.vars[name] = value
                return
            env = env.parent
        raise BisayaError(f"wala pa nahimo ang '{name}' (gamita ang 'himo')")


class Function:
    def __init__(self, name, params, body, closure):
        self.name = name
        self.params = params
        self.body = body
        self.closure = closure


def display(v):
    if v is True:
        return "tinuod"
    if v is False:
        return "bakak"
    if v is None:
        return "wala"
    return str(v)


def is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


CMP = {"<": operator.lt, ">": operator.gt, "<=": operator.le, ">=": operator.ge}
ARITH = {"+": operator.add, "-": operator.sub, "*": operator.mul}


class Interpreter:
    def __init__(self, out=print):
        self.out = out
        self.globals = Environment()
        self.install_builtins()

    def install_builtins(self):
        def isulat(*args):
            self.out(" ".join(display(a) for a in args))

        def haba(x):
            if not isinstance(x, str):
                raise BisayaError("ang 'haba' para sa teksto ra")
            return len(x)

        def numero(x):
            try:
                n = float(x)
            except (ValueError, TypeError):
                raise BisayaError(f"dili mahimong numero ang {display(x)!r}")
            return int(n) if n.is_integer() else n

        g = self.globals
        g.define("isulat", isulat)
        g.define("haba", haba)
        g.define("numero", numero)
        g.define("teksto", display)

    def run(self, source):
        try:
            self.exec_block(parse(source), self.globals)
        except ReturnSignal as r:
            raise BisayaError("ang 'ibalik' sulod ra sa function", r.line)
        except RecursionError:
            raise BisayaError("sobra ka lawom ang recursion")

    def exec_block(self, stmts, env):
        for s in stmts:
            self.exec(s, env)

    def exec(self, node, env):
        try:
            self.exec_node(node, env)
        except BisayaError as e:
            if e.line is None:
                e.line = node.line
            raise

    def exec_node(self, node, env):
        if isinstance(node, Let):
            env.define(node.name, self.eval(node.value, env))
        elif isinstance(node, Assign):
            env.assign(node.name, self.eval(node.value, env))
        elif isinstance(node, ExprStmt):
            self.eval(node.expr, env)
        elif isinstance(node, If):
            if self.eval(node.cond, env):
                self.exec_block(node.then, env)
            else:
                self.exec_block(node.otherwise, env)
        elif isinstance(node, While):
            while self.eval(node.cond, env):
                self.exec_block(node.body, env)
        elif isinstance(node, For):
            start = self.eval(node.start, env)
            end = self.eval(node.end, env)
            if not (is_num(start) and is_num(end)):
                raise BisayaError("numero ra ang puwede sa 'para'")
            i = start
            while i <= end:
                env.define(node.name, i)
                self.exec_block(node.body, env)
                i += 1
        elif isinstance(node, Func):
            env.define(node.name, Function(node.name, node.params, node.body, env))
        elif isinstance(node, Return):
            value = None if node.value is None else self.eval(node.value, env)
            raise ReturnSignal(value, node.line)
        else:
            raise BisayaError("wala masabti nga statement")

    def eval(self, node, env):
        try:
            return self.eval_node(node, env)
        except BisayaError as e:
            if e.line is None:
                e.line = node.line
            raise

    def eval_node(self, node, env):
        if isinstance(node, Literal):
            return node.value
        if isinstance(node, Var):
            return env.get(node.name)
        if isinstance(node, Unary):
            v = self.eval(node.operand, env)
            if node.op == "dili":
                return not v
            if not is_num(v):
                raise BisayaError("numero ra ang puwede nga negatibo")
            return -v
        if isinstance(node, Binary):
            return self.binary(node, env)
        if isinstance(node, Call):
            return self.call(node, env)
        raise BisayaError("wala masabti nga ekspresyon")

    def binary(self, node, env):
        a = self.eval(node.left, env)
        if node.op == "UG":
            return self.eval(node.right, env) if a else a
        if node.op == "O":
            return a if a else self.eval(node.right, env)
        b = self.eval(node.right, env)
        op = node.op
        if op == "==":
            return a == b
        if op == "!=":
            return a != b
        if op == "+" and (isinstance(a, str) or isinstance(b, str)):
            return display(a) + display(b)
        if op in CMP:
            if (is_num(a) and is_num(b)) or (isinstance(a, str) and isinstance(b, str)):
                return CMP[op](a, b)
            raise BisayaError(f"dili ma-ikumpara gamit ang '{op}'")
        if not (is_num(a) and is_num(b)):
            raise BisayaError(f"numero ra ang puwede sa '{op}'")
        if op in ARITH:
            return ARITH[op](a, b)
        if b == 0:
            raise BisayaError("dili puwede ang pagbahin sa zero")
        if op == "%":
            return a % b
        result = a / b
        if isinstance(a, int) and isinstance(b, int) and result.is_integer():
            return int(result)
        return result

    def call(self, node, env):
        fn = self.eval(node.func, env)
        args = [self.eval(a, env) for a in node.args]
        if isinstance(fn, Function):
            if len(args) != len(fn.params):
                raise BisayaError(
                    f"ang '{fn.name}' nangayo og {len(fn.params)} ka argumento, "
                    f"{len(args)} ang gihatag")
            local = Environment(fn.closure)
            for p, v in zip(fn.params, args):
                local.define(p, v)
            try:
                self.exec_block(fn.body, local)
            except ReturnSignal as r:
                return r.value
            return None
        if callable(fn):
            try:
                return fn(*args)
            except TypeError:
                raise BisayaError("sayop nga gidaghanon sa argumento")
        raise BisayaError("dili function ang gitawag")
