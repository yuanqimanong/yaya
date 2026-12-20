"""Read Python bytes once for AST, token and source-position checks."""
from __future__ import annotations

import ast
import codecs
from dataclasses import dataclass
import io
import re
import tokenize


class UnsupportedSource(Exception):
    """The source cannot be checked conservatively with this interpreter."""


@dataclass(frozen=True)
class PythonSource:
    encoding: str
    bom: bytes
    text: str
    tree: ast.Module
    tokens: list[tokenize.TokenInfo]


def parse_source(data: bytes, filename: str) -> PythonSource:
    if re.search(rb"\r(?!\n)", data):
        raise UnsupportedSource("Lone-CR newlines cannot be checked.")
    try:
        encoding, _ = tokenize.detect_encoding(io.BytesIO(data).readline)
        encoding = codecs.lookup(encoding).name
        text = data.decode(encoding)
        # Validate with the same interpreter that supplies tokenize.
        tree = ast.parse(data, filename=filename)
        tokens = list(tokenize.tokenize(io.BytesIO(data).readline))
    except (SyntaxError, UnicodeError, LookupError, ValueError, tokenize.TokenError) as exc:
        raise UnsupportedSource(
            f"Source is not valid Python for this interpreter ({type(exc).__name__})."
        ) from exc

    bom = codecs.BOM_UTF8 if data.startswith(codecs.BOM_UTF8) else b""
    return PythonSource(encoding, bom, text, tree, tokens)
