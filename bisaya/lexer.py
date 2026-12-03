import re
from dataclasses import dataclass


class LexError(Exception):
    def __init__(self, msg, line):
        super().__init__(f"Sayop sa linya {line}: {msg}")
        self.line = line


@dataclass
class Token:
    type: str
    value: object
    line: int


KEYWORDS = {
    "himo": "HIMO", "kung": "KUNG", "samtang": "SAMTANG",
    "para": "PARA", "gikan": "GIKAN", "hangtod": "HANGTOD",
    "buhat": "BUHAT", "ibalik": "IBALIK",
    "tinuod": "TINUOD", "bakak": "BAKAK",
    "ug": "UG", "o": "O", "dili": "DILI",
}

TOKEN_RE = re.compile(r'''
    (?P<WS>[ \t]+)
  | (?P<COMMENT>\#[^\n]*)
  | (?P<NUMBER>\d+(?:\.\d+)?)
  | (?P<STRING>"[^"\n]*")
  | (?P<NAME>[A-Za-z_][A-Za-z0-9_]*)
  | (?P<OP>==|!=|<=|>=|[+\-*/%<>=(),:])
''', re.VERBOSE)

DILI_RE = re.compile(r"\s+dili\b")


def tokenize(source):
    lines = source.splitlines()
    tokens = []
    indents = [0]
    for lineno, raw in enumerate(lines, 1):
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        lead = raw[: len(raw) - len(raw.lstrip())]
        if "\t" in lead:
            raise LexError("gamita ang spaces, dili tab", lineno)
        indent = len(lead)
        if indent > indents[-1]:
            indents.append(indent)
            tokens.append(Token("INDENT", None, lineno))
        while indent < indents[-1]:
            indents.pop()
            tokens.append(Token("DEDENT", None, lineno))
        if indent != indents[-1]:
            raise LexError("sayop nga indent", lineno)
        pos = indent
        while pos < len(raw):
            m = TOKEN_RE.match(raw, pos)
            if not m:
                raise LexError(f"wala masabti ang {raw[pos]!r}", lineno)
            pos = m.end()
            kind, text = m.lastgroup, m.group()
            if kind in ("WS", "COMMENT"):
                continue
            if kind == "NUMBER":
                value = float(text) if "." in text else int(text)
                tokens.append(Token("NUMBER", value, lineno))
            elif kind == "STRING":
                tokens.append(Token("STRING", text[1:-1], lineno))
            elif kind == "NAME":
                d = DILI_RE.match(raw, pos) if text == "kung" else None
                if d:
                    pos = d.end()
                    tokens.append(Token("KUNG_DILI", "kung dili", lineno))
                else:
                    tokens.append(Token(KEYWORDS.get(text, "NAME"), text, lineno))
            else:
                tokens.append(Token(text, text, lineno))
        tokens.append(Token("NEWLINE", None, lineno))
    last = len(lines)
    while len(indents) > 1:
        indents.pop()
        tokens.append(Token("DEDENT", None, last))
    tokens.append(Token("EOF", None, last))
    return tokens
