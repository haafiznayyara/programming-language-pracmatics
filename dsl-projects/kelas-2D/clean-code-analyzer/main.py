"""CleanCheck DSL: memvalidasi struktur kode dengan aturan CC01-CC07."""

import re
import sys
from pathlib import Path

from lark import Lark, Transformer
from lark.exceptions import UnexpectedInput

GRAMMAR = Path(__file__).with_name("grammar.lark")
PARSER = Lark(GRAMMAR.read_text(), parser="lalr")

PASCAL_CASE = re.compile(r"[A-Z][A-Za-z0-9]*")
SNAKE_CASE = re.compile(r"[a-z][a-z0-9]*(_[a-z0-9]+)*")
UPPER_SNAKE_CASE = re.compile(r"[A-Z][A-Z0-9]*(_[A-Z0-9]+)*")

GENERIC_NAMES = {"temp", "tmp", "data", "info", "foo", "bar",
                 "obj", "val", "var", "x", "y", "z"}
LOOP_INDEXES = {"i", "j", "k"}
ALLOWED_NUMBERS = {0, 1, -1}
DEFAULT_CONFIG = {"max_params": 3, "max_lines": 20, "max_nesting": 3}


#1. Transformer: parse tree ke struktur data Python 
class ToData(Transformer):
    def IDENT(self, token):
        return str(token)

    def INT(self, token):
        return int(token)

    def SIGNED_NUMBER(self, token):
        return float(token) if any(c in token for c in ".eE") else int(token)

    def config_item(self, items):
        return str(items[0]), items[1]

    def config_block(self, items):
        return {"kind": "config", "values": dict(items)}

    def const_decl(self, items):
        return {"kind": "const", "name": items[0]}

    def class_decl(self, items):
        return {"kind": "class", "name": items[0], "members": items[1:]}

    def module_decl(self, items):
        return {"kind": "module", "name": items[0], "members": items[1:]}

    def param_list(self, items):
        return ("params", items)

    def ident_list(self, items):
        return items

    number_list = ident_list

    def lines_prop(self, items):
        return ("lines", items[0])

    def nesting_prop(self, items):
        return ("nesting", items[0])

    def vars_prop(self, items):
        return ("vars", items[0])

    def literals_prop(self, items):
        return ("literals", items[0])

    def function_decl(self, items):
        function = {"kind": "function", "name": items[0], "params": [],
                    "vars": [], "literals": [], "lines": [], "nesting": []}
        for key, value in items[1:]:
            if key in ("lines", "nesting"):
                function[key].append(value)  # harus tepat satu, dicek nanti
            else:
                function[key].extend(value)
        return function

    def start(self, items):
        return items


#2. Semantic analyzer: aturan CC01-CC07
def check_snake(name, label, errors):
    if not SNAKE_CASE.fullmatch(name):
        errors.append(("CC02", f"{label} '{name}' bukan snake_case"))


def check_meaningful(name, label, errors):
    if name in LOOP_INDEXES:
        return
    if name.lower() in GENERIC_NAMES:
        errors.append(("CC03", f"{label} '{name}' adalah nama generik"))
    elif len(name) < 3:
        errors.append(("CC03", f"{label} '{name}' kurang dari 3 karakter"))


def check_function(function, config, errors):
    name = function["name"]
    check_snake(name, "fungsi", errors)
    check_meaningful(name, "fungsi", errors)

    for label, key in (("parameter", "params"), ("variabel", "vars")):
        for item in function[key]:
            check_snake(item, label, errors)
            check_meaningful(item, label, errors)

    total = len(function["params"])
    if total > config["max_params"]:
        errors.append(("CC04", f"fungsi '{name}' punya {total} parameter "
                               f"(maks {config['max_params']})"))

    for key, code, limit_key in (("lines", "CC05", "max_lines"),
                                 ("nesting", "CC06", "max_nesting")):
        values = function[key]
        if len(values) != 1:
            errors.append(("STRUKTUR", f"fungsi '{name}' harus punya tepat satu '{key}'"))
        elif values[0] > config[limit_key]:
            errors.append((code, f"fungsi '{name}': {key} = {values[0]} "
                                 f"(maks {config[limit_key]})"))

    for number in function["literals"]:
        if number not in ALLOWED_NUMBERS:
            errors.append(("CC07", f"magic number {number} di fungsi '{name}'"))


def check_member(member, config, errors):
    name = member["name"]
    if member["kind"] == "function":
        check_function(member, config, errors)
    elif member["kind"] == "const":
        if not UPPER_SNAKE_CASE.fullmatch(name):
            errors.append(("CC02", f"konstanta '{name}' bukan UPPER_SNAKE_CASE"))
    else:
        if member["kind"] == "class":
            if not PASCAL_CASE.fullmatch(name):
                errors.append(("CC01", f"class '{name}' bukan PascalCase"))
        else:  # module
            check_snake(name, "module", errors)
        for child in member["members"]:
            check_member(child, config, errors)


def analyze(source):
    """Mengembalikan daftar pelanggaran (kosong berarti VALID)."""
    nodes = ToData().transform(PARSER.parse(source))
    config = dict(DEFAULT_CONFIG)
    errors = []
    for node in nodes:
        if node["kind"] == "config":
            config.update(node["values"])
        else:
            check_member(node, config, errors)
    return errors


#3. Laporan output
def main():
    if len(sys.argv) != 2:
        print("Cara pakai: python3 main.py <file.dsl>")
        return 2
    try:
        source = Path(sys.argv[1]).read_text()
        errors = analyze(source)
    except FileNotFoundError:
        print(f"File tidak ditemukan: {sys.argv[1]}")
        return 2
    except UnexpectedInput as error:
        print(f"SYNTAX ERROR di baris {error.line}, kolom {error.column}")
        print(error.get_context(source))
        return 2

    if not errors:
        print("VALID: tidak ada pelanggaran.")
        return 0
    print(f"INVALID: {len(errors)} pelanggaran")
    for code, message in errors:
        print(f"  [{code}] {message}")
    return 1


if __name__ == "__main__":
    sys.exit(main())