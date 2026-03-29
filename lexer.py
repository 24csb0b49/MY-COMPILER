import re

# -------------------------------
# TOKEN CLASS
# -------------------------------
class Token:
    def __init__(self, type_, value, line, col):
        self.type = type_
        self.value = value
        self.line = line
        self.col = col

    def __repr__(self):
        return f"Token({self.type}, '{self.value}', line={self.line}, col={self.col})"


# -------------------------------
# KEYWORDS
# -------------------------------
KEYWORDS = {"int", "if", "while", "return"}


# -------------------------------
# TOKEN SPECS
# -------------------------------
TOKEN_SPECS = [
    ('SKIP', r'[ \t]+'),
    ('NEWLINE', r'\n'),
    ('NUMBER', r'\d+'),
    ('ID', r'[a-zA-Z_][a-zA-Z0-9_]*'),
    ('ASSIGN', r'='),
    ('SEMICOLON', r';'),
    ('LPAREN', r'\('),
    ('RPAREN', r'\)'),
    ('LBRACE', r'\{'),
    ('RBRACE', r'\}'),
    ('MISMATCH', r'.'),
]

# 🔥 PRECOMPILE (PERFORMANCE FIX)
TOKEN_REGEX = [(typ, re.compile(pattern)) for typ, pattern in TOKEN_SPECS]


# -------------------------------
# SAFE MISSPELL CHECK
# -------------------------------
def is_misspelled_keyword(word):
    # 🔥 IMPORTANT: ignore short variables like x, y
    if len(word) <= 3:
        return None

    for kw in KEYWORDS:
        if abs(len(word) - len(kw)) <= 1:
            diff = sum(1 for a, b in zip(word, kw) if a != b)
            if diff == 1:
                return kw
    return None


# -------------------------------
# LEXER
# -------------------------------
class Lexer:
    def __init__(self, text):
        self.text = text
        self.pos = 0
        self.line = 1
        self.col = 1

    def generate_tokens(self):
        while self.pos < len(self.text):

            for token_type, regex in TOKEN_REGEX:
                match = regex.match(self.text, self.pos)

                if match:
                    value = match.group()

                    # NEWLINE
                    if token_type == 'NEWLINE':
                        self.line += 1
                        self.col = 1
                        self.pos = match.end()
                        break

                    # SKIP SPACES
                    if token_type == 'SKIP':
                        self.pos = match.end()
                        self.col += len(value)
                        break

                    # INVALID TOKEN
                    if token_type == 'MISMATCH':
                        raise Exception(
                            f"LEX001: Invalid token '{value}' at line {self.line}, col {self.col}"
                        )

                    # KEYWORD HANDLING
                    if token_type == "ID":

                        # exact keyword
                        if value in KEYWORDS:
                            token_type = value.upper()

                        # safe misspelled detection
                        else:
                            suggestion = is_misspelled_keyword(value)

                            if suggestion:
                                raise Exception(
                                    f"LEX002: Possible misspelled keyword '{value}' "
                                    f"(did you mean '{suggestion}'?) "
                                    f"at line {self.line}, col {self.col}"
                                )

                    # CREATE TOKEN
                    token = Token(token_type, value, self.line, self.col)

                    self.pos = match.end()
                    self.col += len(value)

                    yield token
                    break

        yield Token("EOF", "", self.line, self.col)


# -------------------------------
# PUBLIC FUNCTION
# -------------------------------
def tokenize(code):
    return list(Lexer(code).generate_tokens())


# -------------------------------
# TEST
# -------------------------------
if __name__ == "__main__":
    code = """
    int x = 5;
    intt y = 10;
    """

    try:
        tokens = tokenize(code)
        for t in tokens:
            print(t)
    except Exception as e:
        print(e)