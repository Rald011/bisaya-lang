import ast
import math
import re


class TranslateError(Exception):
    def __init__(self, msg, line):
        super().__init__(f"Sayop sa linya {line}: {msg}")
        self.line = line


RESERVED = {
    "himo", "kung", "samtang", "buhat", "ibalik",
    "tinuod", "bakak", "ug", "o", "dili",
}

BINOPS = {
    ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.Div: "/", ast.Mod: "%",
}

CMPOPS = {
    ast.Eq: "==", ast.NotEq: "!=", ast.Lt: "<",
    ast.Gt: ">", ast.LtE: "<=", ast.GtE: ">=",
}

CMP_NAMES = {
    ast.Is: "is", ast.IsNot: "is not", ast.In: "in", ast.NotIn: "not in",
}

STATEMENT_NAMES = {
    ast.For: "for", ast.AsyncFor: "for",
    ast.ClassDef: "class",
    ast.Import: "import", ast.ImportFrom: "import",
    ast.With: "with", ast.AsyncWith: "with",
    ast.Try: "try", ast.Raise: "raise", ast.Assert: "assert",
    ast.Break: "break", ast.Continue: "continue",
    ast.Pass: "pass", ast.Delete: "del",
    ast.Global: "global", ast.Nonlocal: "nonlocal",
    ast.AugAssign: "augmented assignment",
    ast.AnnAssign: "annotated assignment",
    ast.AsyncFunctionDef: "async function",
}

if hasattr(ast, "Match"):
    STATEMENT_NAMES[ast.Match] = "match"

# Lowest to highest, matching bisaya/parser.py.
P_OR, P_AND, P_NOT, P_CMP, P_ADD, P_MUL, P_UNARY, P_ATOM = range(1, 9)

NUMBER_RE = re.compile(r"\d+(?:\.\d+)?")


class Translator:
    def __init__(self):
        self.scopes = [set()]

    def translate(self, source):
        try:
            tree = ast.parse(source)
        except SyntaxError as e:
            raise TranslateError(f"sayop ang Python: {e.msg}", e.lineno or 1)
        lines = []
        for node in tree.body:
            lines.extend(self.stmt(node, 0))
        return "".join(line + "\n" for line in lines)

    def unsupported(self, thing, node):
        raise TranslateError(
            f"Wala pa suportado: {thing}", getattr(node, "lineno", None) or 1)

    def check_name(self, name, node):
        if name in RESERVED:
            raise TranslateError(
                f"dili puwede ang ngalan nga '{name}' kay reserved nga pulong",
                getattr(node, "lineno", None) or 1)

    # Statements

    def block(self, body, indent):
        lines = []
        for node in body:
            lines.extend(self.stmt(node, indent))
        return lines

    def stmt(self, node, indent):
        pad = " " * indent
        if isinstance(node, ast.Expr):
            return [pad + self.expr(node.value)]
        if isinstance(node, ast.Assign):
            if len(node.targets) != 1:
                self.unsupported("multiple assignment", node)
            target = node.targets[0]
            if not isinstance(target, ast.Name):
                self.unsupported("assignment target", node)
            self.check_name(target.id, target)
            value = self.expr(node.value)
            if target.id in self.scopes[-1]:
                return [f"{pad}{target.id} = {value}"]
            self.scopes[-1].add(target.id)
            return [f"{pad}himo {target.id} = {value}"]
        if isinstance(node, ast.If):
            return self.if_stmt(node, indent, "kung")
        if isinstance(node, ast.While):
            if node.orelse:
                self.unsupported("while else", node)
            return ([f"{pad}samtang {self.cond(node.test)}:"]
                    + self.block(node.body, indent + 4))
        if isinstance(node, ast.FunctionDef):
            return self.function(node, indent)
        if isinstance(node, ast.Return):
            if node.value is None or (
                    isinstance(node.value, ast.Constant) and node.value.value is None):
                return [pad + "ibalik"]
            return [pad + "ibalik " + self.expr(node.value)]
        if isinstance(node, ast.For):
            return self.for_stmt(node, indent)
        name = STATEMENT_NAMES.get(type(node))
        self.unsupported(name or type(node).__name__.lower(), node)

    def if_stmt(self, node, indent, keyword):
        pad = " " * indent
        lines = [f"{pad}{keyword} {self.cond(node.test)}:"]
        lines.extend(self.block(node.body, indent + 4))
        if len(node.orelse) == 1 and isinstance(node.orelse[0], ast.If):
            lines.extend(self.if_stmt(node.orelse[0], indent, "kung dili kung"))
        elif node.orelse:
            lines.append(pad + "kung dili:")
            lines.extend(self.block(node.orelse, indent + 4))
        return lines

    def for_stmt(self, node, indent):
        call = node.iter
        if not isinstance(node.target, ast.Name):
            self.unsupported("for", node)
        if (not isinstance(call, ast.Call) or not isinstance(call.func, ast.Name)
                or call.func.id != "range" or call.keywords
                or any(isinstance(a, ast.Starred) for a in call.args)
                or len(call.args) not in (1, 2)):
            self.unsupported("for", node)
        self.check_name(node.target.id, node.target)
        start = "0" if len(call.args) == 1 else self.expr(call.args[0])
        # 'hangtod' is inclusive, Python's range end is exclusive.
        end = call.args[-1]
        if isinstance(end, ast.Constant) and type(end.value) is int:
            end_text = str(end.value - 1)
        else:
            end_text = f"({self.expr(end)} - 1)"
        self.scopes[-1].add(node.target.id)
        pad = " " * indent
        return ([f"{pad}para {node.target.id} gikan {start} hangtod {end_text}:"]
                + self.block(node.body, indent + 4))

    def function(self, node, indent):
        if node.decorator_list:
            self.unsupported("decorator", node)
        if node.returns is not None:
            self.unsupported("return annotation", node)
        if getattr(node, "type_params", None):
            self.unsupported("type parameter", node)
        args = node.args
        if (args.vararg or args.kwarg or args.kwonlyargs
                or args.defaults or args.kw_defaults):
            self.unsupported("function arguments", node)
        self.check_name(node.name, node)
        params = []
        for arg in args.posonlyargs + args.args:
            self.check_name(arg.arg, arg)
            params.append(arg.arg)
        self.scopes[-1].add(node.name)
        self.scopes.append(set(params))
        body = self.block(node.body, indent + 4)
        self.scopes.pop()
        pad = " " * indent
        return [f"{pad}buhat {node.name}({', '.join(params)}):"] + body

    # Expressions

    def cond(self, node):
        text = self.expr(node)
        # "kung dili" is one token, so a condition starting with "dili" needs parens.
        if text.startswith("dili "):
            return f"({text})"
        return text

    def expr(self, node, min_prec=0):
        text, prec = self.render(node)
        return f"({text})" if prec < min_prec else text

    def render(self, node):
        if isinstance(node, ast.Constant):
            return self.constant(node)
        if isinstance(node, ast.Name):
            self.check_name(node.id, node)
            return node.id, P_ATOM
        if isinstance(node, ast.BinOp):
            op = BINOPS.get(type(node.op))
            if op is None:
                self.unsupported(self.op_name(node.op), node)
            prec = P_ADD if op in "+-" else P_MUL
            left = self.expr(node.left, prec)
            right = self.expr(node.right, prec + 1)
            return f"{left} {op} {right}", prec
        if isinstance(node, ast.BoolOp):
            if isinstance(node.op, ast.And):
                op, prec = "ug", P_AND
            elif isinstance(node.op, ast.Or):
                op, prec = "o", P_OR
            else:
                self.unsupported(self.op_name(node.op), node)
            parts = [self.expr(v, prec) for v in node.values]
            return f" {op} ".join(parts), prec
        if isinstance(node, ast.UnaryOp):
            if isinstance(node.op, ast.Not):
                return f"dili {self.expr(node.operand, P_NOT)}", P_NOT
            if isinstance(node.op, ast.USub):
                return f"-{self.expr(node.operand, P_UNARY)}", P_UNARY
            self.unsupported("unary " + self.op_name(node.op), node)
        if isinstance(node, ast.Compare):
            if len(node.ops) != 1:
                self.unsupported("chained comparison", node)
            op = CMPOPS.get(type(node.ops[0]))
            if op is None:
                self.unsupported(CMP_NAMES.get(type(node.ops[0]),
                                                self.op_name(node.ops[0])), node)
            left = self.expr(node.left, P_CMP)
            right = self.expr(node.comparators[0], P_CMP + 1)
            return f"{left} {op} {right}", P_CMP
        if isinstance(node, ast.Call):
            return self.call(node)
        if isinstance(node, ast.IfExp):
            self.unsupported("ternary expression", node)
        if isinstance(node, ast.JoinedStr):
            self.unsupported("f-string", node)
        if isinstance(node, ast.FormattedValue):
            self.unsupported("f-string", node)
        if isinstance(node, ast.Lambda):
            self.unsupported("lambda", node)
        if isinstance(node, ast.NamedExpr):
            self.unsupported("walrus operator", node)
        if isinstance(node, ast.List):
            self.unsupported("list", node)
        if isinstance(node, ast.Tuple):
            self.unsupported("tuple", node)
        if isinstance(node, ast.Set):
            self.unsupported("set", node)
        if isinstance(node, ast.Dict):
            self.unsupported("dict", node)
        if isinstance(node, ast.Subscript):
            self.unsupported("subscript", node)
        if isinstance(node, ast.Attribute):
            self.unsupported("attribute", node)
        if isinstance(node, ast.ListComp):
            self.unsupported("list comprehension", node)
        if isinstance(node, ast.SetComp):
            self.unsupported("set comprehension", node)
        if isinstance(node, ast.DictComp):
            self.unsupported("dict comprehension", node)
        if isinstance(node, ast.GeneratorExp):
            self.unsupported("generator expression", node)
        if isinstance(node, ast.Await):
            self.unsupported("await", node)
        if isinstance(node, (ast.Yield, ast.YieldFrom)):
            self.unsupported("yield", node)
        if isinstance(node, ast.Starred):
            self.unsupported("starred expression", node)
        self.unsupported(type(node).__name__.lower(), node)

    def constant(self, node):
        value = node.value
        if isinstance(value, bool):
            return ("tinuod" if value else "bakak"), P_ATOM
        if isinstance(value, int):
            return str(value), P_ATOM
        if isinstance(value, float):
            if math.isinf(value) or math.isnan(value):
                self.unsupported("number literal", node)
            text = repr(value)
            if not NUMBER_RE.fullmatch(text):
                text = format(value, "f")
            return text, P_ATOM
        if isinstance(value, str):
            if '"' in value or "\n" in value or "\r" in value:
                self.unsupported("string literal", node)
            return f'"{value}"', P_ATOM
        if value is None:
            self.unsupported("None", node)
        self.unsupported("literal", node)

    def call(self, node):
        if not isinstance(node.func, ast.Name):
            self.unsupported("call", node)
        if any(isinstance(a, ast.Starred) for a in node.args):
            self.unsupported("starred argument", node)
        if node.keywords:
            self.unsupported("keyword argument", node)
        name = node.func.id
        self.check_name(name, node.func)
        if name == "print":
            args = [self.expr(a) for a in node.args]
            return f"isulat({', '.join(args)})", P_ATOM
        if name in ("len", "int", "float", "str"):
            if len(node.args) != 1:
                self.unsupported(f"{name}() arguments", node)
            mapped = {"len": "haba", "int": "numero",
                      "float": "numero", "str": "teksto"}[name]
            return f"{mapped}({self.expr(node.args[0])})", P_ATOM
        args = [self.expr(a) for a in node.args]
        return f"{name}({', '.join(args)})", P_ATOM

    def op_name(self, op):
        return {
            ast.FloorDiv: "//", ast.Pow: "**", ast.MatMult: "@",
            ast.BitAnd: "&", ast.BitOr: "|", ast.BitXor: "^",
            ast.LShift: "<<", ast.RShift: ">>",
            ast.UAdd: "+", ast.Invert: "~",
        }.get(type(op), type(op).__name__)


def translate(source):
    return Translator().translate(source)
