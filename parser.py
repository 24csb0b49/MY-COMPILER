class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0
        self.errors = []

    def current(self):
        return self.tokens[self.pos]

    def advance(self):
        if self.pos < len(self.tokens) - 1:
            self.pos += 1

    def match(self, token_type):
        if self.current().type == token_type:
            self.advance()
            return True
        return False

    def expect(self, token_type):
        if not self.match(token_type):
            self.error(f"Expected '{token_type}'")

    # 🔥 CLEAN ERROR (1 per line)
    def error(self, message):
        tok = self.current()

        if any(e["line"] == tok.line for e in self.errors):
            return

        self.errors.append({
            "phase": "syntax",
            "code": "SYN001",
            "line": tok.line,
            "msg": f"{message} near '{tok.value}'"
        })

        # recovery
        while self.current().type not in ["SEMICOLON", "EOF"]:
            self.advance()

        if self.current().type == "SEMICOLON":
            self.advance()

    def parse(self):
        ast = []

        while self.current().type != "EOF":
            stmt = self.statement()
            if stmt:
                ast.append(stmt)

        self.errors.sort(key=lambda x: x["line"])
        return ast, self.errors

    def statement(self):
        tok = self.current()

        if tok.type == "INT":
            return self.declaration()

        elif tok.type == "ID":
            return self.assignment()

        else:
            self.error("Invalid statement")
            return {
                "type": "invalid",
                "var": "_error",
                "value": None,
                "valid": False,
                "line": tok.line
            }

    def declaration(self):
        start_line = self.current().line  # 🔥 track line

        self.expect("INT")

        if self.current().type != "ID":
            self.error("Expected identifier")
            var = "_error"
        else:
            var = self.current().value
            self.advance()

        value = None
        if self.match("ASSIGN"):
            value = self.expression()

        self.expect("SEMICOLON")

        return {
            "type": "declaration",
            "var": var,
            "value": value,
            "valid": var != "_error",
            "line": start_line  # 🔥 important
        }

    def assignment(self):
        start_line = self.current().line  # 🔥 track line

        var = self.current().value
        self.advance()

        self.expect("ASSIGN")

        value = self.expression()

        self.expect("SEMICOLON")

        return {
            "type": "assignment",
            "var": var,
            "value": value,
            "valid": True,
            "line": start_line  # 🔥 important
        }

    def expression(self):
        tok = self.current()

        if tok.type in ["NUMBER", "ID"]:
            self.advance()
            return tok.value

        else:
            self.error("Invalid expression")
            return None