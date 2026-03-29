class SemanticError(Exception):
    def __init__(self, code, message, line):
        self.code = code
        self.message = message
        self.line = line


class SymbolTable:
    def __init__(self):
        self.symbols = {}

    def declare(self, name, typ, line):
        if name in self.symbols:
            raise SemanticError("SEM003", f"Duplicate variable '{name}'", line)
        self.symbols[name] = typ

    def lookup(self, name, line):
        if name not in self.symbols:
            raise SemanticError("SEM001", f"Undeclared variable '{name}'", line)
        return self.symbols[name]


def analyze(ast):
    table = SymbolTable()
    errors = []

    for node in ast:
        try:
            if not node.get("valid", True):
                continue

            line = node.get("line", 1)  # 🔥 FIX

            if node["type"] == "declaration":
                table.declare(node["var"], "int", line)

                if node["value"] and not str(node["value"]).isdigit():
                    raise SemanticError(
                        "SEM002",
                        f"Type mismatch for '{node['var']}'",
                        line
                    )

            elif node["type"] == "assignment":
                table.lookup(node["var"], line)

                if node["value"] and not str(node["value"]).isdigit():
                    raise SemanticError(
                        "SEM002",
                        f"Type mismatch for '{node['var']}'",
                        line
                    )

        except SemanticError as e:
            errors.append({
                "phase": "semantic",
                "code": e.code,
                "line": e.line,
                "msg": e.message
            })

    return errors