from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from src.lexer import tokenize
from src.parser import Parser
from src.semantics import analyze
import src.ml.error_classifier as ml

import subprocess
import tempfile
import re
import os

app = FastAPI(title="🚀 ML Compiler API v2.0")

# -------------------------------
# CORS
# -------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# -------------------------------
# GLOBAL ML MODEL (IMPORTANT FIX)
# -------------------------------
clf = ml.ErrorClassifier()

# -------------------------------
# REQUEST MODEL
# -------------------------------
class CodeRequest(BaseModel):
    code: str


# -------------------------------
# ROOT
# -------------------------------
@app.get("/")
def root():
    return {"message": "🚀 ML Compiler API v2.0", "status": "running"}


# -------------------------------
# HEALTH
# -------------------------------
@app.get("/health")
def health():
    return {"status": "ok"}


# -------------------------------
# 🔥 SAFE GCC FUNCTION (FIXED)
# -------------------------------
def run_gcc(code):
    try:
        with tempfile.NamedTemporaryFile(suffix=".c", delete=False, mode="w") as f:
            f.write(code)
            file_path = f.name

        result = subprocess.run(
            ["gcc", "-fsyntax-only", file_path],
            capture_output=True,
            text=True,
            timeout=3  # 🔥 IMPORTANT FIX
        )

        errors = []

        for line in result.stderr.split("\n"):
            match = re.search(r":(\d+):\d+:\s*(error|warning):\s*(.+)", line)
            if match:
                errors.append({
                    "phase": "gcc",
                    "code": "GCC001",
                    "label": "GCC Error",
                    "sev": match.group(2),
                    "line": int(match.group(1)),
                    "msg": match.group(3),
                    "fix": "Fix based on GCC message",
                    "snip": "",
                    "conf": 1.0
                })

        os.remove(file_path)
        return errors

    except subprocess.TimeoutExpired:
        return [{
            "phase": "gcc",
            "code": "GCC_TIMEOUT",
            "label": "GCC Timeout",
            "sev": "error",
            "line": 0,
            "msg": "GCC took too long (timeout)",
            "fix": "Simplify code",
            "snip": "",
            "conf": 1.0
        }]

    except Exception as e:
        return [{
            "phase": "gcc",
            "code": "GCC_FAIL",
            "label": "GCC Failure",
            "sev": "error",
            "line": 0,
            "msg": str(e),
            "fix": "Check GCC setup",
            "snip": "",
            "conf": 1.0
        }]


# -------------------------------
# ANALYZE PIPELINE
# -------------------------------
@app.post("/analyze")
def analyze_code(req: CodeRequest):
    code = req.code

    # =========================
    # 1. LEXER
    # =========================
    try:
        tokens = tokenize(code)
    except Exception as e:
        return {
            "status": "success",
            "errors": [{
                "phase": "lex",
                "code": "LEX001",
                "label": "Lexical Error",
                "sev": "error",
                "line": 0,
                "msg": str(e),
                "fix": "Check invalid tokens",
                "snip": code[:80],
                "conf": 0.95
            }],
            "error_count": 1,
            "ml_prediction": "LEX"
        }

    # =========================
    # 2. PARSER
    # =========================
    parser = Parser(tokens)
    ast, syntax_errors = parser.parse()

    # =========================
    # 3. SEMANTIC
    # =========================
    semantic_errors = analyze(ast)

    # =========================
    # 4. ML (FAST NOW)
    # =========================
    ml_result = clf.classify(code)

    # =========================
    # 5. GCC (SAFE NOW)
    # =========================
    gcc_errors = run_gcc(code)

    # =========================
    # 6. MERGE ERRORS
    # =========================
    all_errors = []

    # Syntax
    for e in syntax_errors:
        all_errors.append({
            "phase": "syntax",
            "code": e["code"],
            "label": "Syntax Error",
            "sev": "error",
            "line": e["line"],
            "msg": e["msg"],
            "conf": 0.9
        })

    # Semantic
    for e in semantic_errors:
        all_errors.append({
            "phase": "semantic",
            "code": e["code"],
            "label": "Semantic Error",
            "sev": "error",
            "line": e["line"],
            "msg": e["msg"],
            "conf": 0.95
        })

    # GCC
    all_errors.extend(gcc_errors)

    return {
        "status": "success",
        "errors": all_errors,
        "error_count": len(all_errors),
        "ml_prediction": ml_result
    }