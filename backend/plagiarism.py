"""Token-normalized n-gram Jaccard similarity detector for code plagiarism checks."""

import io
import keyword
import re
import tokenize
from typing import Any, Dict, List, Set

_JS_KEYWORDS = frozenset({
    "const", "let", "var", "function", "return", "if", "else", "for", "while",
    "do", "break", "continue", "switch", "case", "default", "true", "false",
    "null", "undefined", "new", "of", "in", "console", "log", "readInput",
    "Number", "BigInt", "Array", "Math", "String",
})
_JS_TOKEN_RE = re.compile(r"//[^\n]*|/\*[\s\S]*?\*/|[A-Za-z_$][\w$]*|\d+|===|!==|<=|>=|&&|\|\||[^\s]")


def _normalize_tokens(code: str, language: str) -> List[str]:
    if language == "python":
        tokens: List[str] = []
        try:
            for tok in tokenize.generate_tokens(io.StringIO(code).readline):
                if tok.type in (
                    tokenize.NL, tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT,
                    tokenize.COMMENT, tokenize.ENDMARKER, tokenize.ENCODING,
                ):
                    continue
                if tok.type == tokenize.NAME:
                    tokens.append(tok.string if keyword.iskeyword(tok.string) else "ID")
                elif tok.type == tokenize.NUMBER:
                    tokens.append("NUM")
                elif tok.type == tokenize.STRING:
                    tokens.append("STR")
                else:
                    tokens.append(tok.string)
            return tokens
        except tokenize.TokenError:
            pass

    # JavaScript (and fallback for malformed Python): strip comments and normalize identifiers.
    out: List[str] = []
    for m in _JS_TOKEN_RE.finditer(code):
        t = m.group(0)
        if t.startswith("//") or t.startswith("/*"):
            continue
        if t[0].isdigit():
            out.append("NUM")
        elif t[0].isalpha() or t[0] in ("_", "$"):
            out.append(t if t in _JS_KEYWORDS else "ID")
        else:
            out.append(t)
    return out


def _shingles(tokens: List[str], k: int = 4) -> Set[tuple]:
    if len(tokens) < k:
        return {tuple(tokens)} if tokens else set()
    return {tuple(tokens[i : i + k]) for i in range(len(tokens) - k + 1)}


def code_similarity(code_a: str, code_b: str, language: str = "python") -> float:
    """Return normalized structural similarity in [0.0, 1.0] resilient to variable renaming."""
    sa = _shingles(_normalize_tokens(code_a, language))
    sb = _shingles(_normalize_tokens(code_b, language))
    if not sa or not sb:
        return 0.0
    return round(len(sa & sb) / len(sa | sb), 3)


def detect_plagiarism_pairs(
    submissions: List[Dict[str, Any]],
    threshold: float = 0.80,
) -> List[Dict[str, Any]]:
    """Find pairs of distinct users with code similarity >= threshold."""
    pairs: List[Dict[str, Any]] = []
    for i in range(len(submissions)):
        for j in range(i + 1, len(submissions)):
            a, b = submissions[i], submissions[j]
            if int(a["user_id"]) == int(b["user_id"]):
                continue
            if a.get("language") != b.get("language"):
                continue
            sim = code_similarity(str(a.get("code") or ""), str(b.get("code") or ""), str(a.get("language") or "python"))
            if sim >= threshold:
                pairs.append({
                    "language": a.get("language") or "python",
                    "similarity_pct": round(sim * 100.0, 1),
                    "user_a": {"user_id": int(a["user_id"]), "nickname": a["nickname"], "submission_id": a["submission_id"]},
                    "user_b": {"user_id": int(b["user_id"]), "nickname": b["nickname"], "submission_id": b["submission_id"]},
                })
    pairs.sort(key=lambda p: -p["similarity_pct"])
    return pairs
