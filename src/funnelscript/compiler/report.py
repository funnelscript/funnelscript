"""Structured diagnostics and their text and JSON renderings (issue #37).

Every compiler failure is converted to a `Diagnostic` with a code, a message, an
optional hint and, when known, an exact source range. The text renderer follows the
rustc/clang layout and never wraps, so paths stay whole in narrow or headless
terminals; the JSON renderer is a stable contract for editors and CI.
"""

from __future__ import annotations

import json
import linecache
from collections.abc import Iterable
from dataclasses import asdict, dataclass
from pathlib import Path

from pydantic import ValidationError

from funnelscript.compiler.diagnostics import (
    DimensionalTypeError,
    TraitConformanceError,
    _field_path,
)
from funnelscript.compiler.world_ast import WorldTypeError
from funnelscript.tokens import LexerError, SourceSpan

JSON_SCHEMA_VERSION = 1
MAX_EXCERPT = 120


@dataclass(frozen=True)
class Diagnostic:
    file: str
    code: str
    message: str
    severity: str = "error"
    line: int | None = None
    column: int | None = None
    end_line: int | None = None
    end_column: int | None = None
    hint: str | None = None


def from_span(file: str, code: str, message: str, span: SourceSpan | None, hint: str | None) -> Diagnostic:
    if span is None:
        return Diagnostic(file, code, message, hint=hint)
    return Diagnostic(
        span.file if span.file != "<memory>" else file, code, message,
        line=span.start_line, column=span.start_col,
        end_line=span.end_line, end_column=span.end_col, hint=hint,
    )


def _from_parser_error(error: Exception, file: str) -> list[Diagnostic]:
    nested = getattr(error, "errors", None)
    if nested:
        return [item for child in nested for item in _from_parser_error(child, file)]
    token = getattr(error, "token", None)
    message = getattr(error, "message", str(error))
    span = token.span if token is not None else None
    code = getattr(error, "code", "FNL-E102")
    hint = getattr(error, "hint", "Check the expected syntax at this location.")
    return [from_span(file, code, message, span, hint)]


def _schema_message(item: dict) -> str:
    """Drop pydantic's 'Value error, ' and the legacy 'CompileError: ' prefixes from a validator message."""
    message = str(item["msg"])
    for prefix in ("Value error, ", "CompileError: "):
        message = message.removeprefix(prefix)
    return message


def _from_validation(error: ValidationError, file: str) -> list[Diagnostic]:
    items = error.errors(include_input=False, include_url=False, include_context=False)
    return [
        Diagnostic(file, "FNL-T202", f"{_field_path(item['loc'])}: {_schema_message(item)}",
                   hint="Correct the field value; schema checks carry no source position.")
        for item in items[:32]
    ]


def diagnostics_from_exception(error: Exception, file: str | Path) -> list[Diagnostic]:
    """Convert any compiler failure into one or more diagnostics."""
    path = str(file)
    if isinstance(error, (WorldTypeError, TraitConformanceError, DimensionalTypeError)):
        message = getattr(error, "message", None) or error.args[0]
        return [from_span(path, error.code, str(message), error.span, error.remediation)]
    if isinstance(error, LexerError):
        file_name = error.file if error.file != "<memory>" else path
        return [Diagnostic(file_name, "FNL-E101", error.message, line=error.line, column=error.column,
                           end_line=error.line, end_column=error.column + 1,
                           hint="Correct the invalid source character or literal.")]
    if isinstance(error, json.JSONDecodeError):
        return [Diagnostic(path, "FNL-E103", error.msg, line=error.lineno, column=error.colno,
                           hint="Correct the JSON syntax at the marked character.")]
    if isinstance(error, ValidationError):
        return _from_validation(error, path)
    if type(error).__name__ in ("ParserError", "ParserErrors"):
        return _from_parser_error(error, path)
    return [Diagnostic(path, "FNL-E100", str(error))]


def _excerpt(diagnostic: Diagnostic) -> list[str]:
    if diagnostic.line is None or diagnostic.column is None:
        return []
    source = linecache.getline(diagnostic.file, diagnostic.line).rstrip("\r\n")
    if not source:
        return []
    same_line = diagnostic.end_line in (None, diagnostic.line) and diagnostic.end_column
    width = max(1, diagnostic.end_column - diagnostic.column) if same_line else 1
    start = max(0, diagnostic.column - 1 - MAX_EXCERPT // 2)
    shown = source[start:start + MAX_EXCERPT]
    prefix = "..." if start else ""
    gutter = " " * len(str(diagnostic.line))
    caret = " " * (len(prefix) + diagnostic.column - 1 - start) + "^" * min(width, MAX_EXCERPT)
    return [f"{gutter} |", f"{diagnostic.line} | {prefix}{shown}", f"{gutter} | {caret}"]


def render_text(diagnostic: Diagnostic) -> str:
    """Render one diagnostic as `severity[code]: message`, location, excerpt and hint."""
    location = diagnostic.file
    if diagnostic.line is not None:
        location += f":{diagnostic.line}:{diagnostic.column}"
    lines = [f"{diagnostic.severity}[{diagnostic.code}]: {diagnostic.message}", f"  --> {location}"]
    lines.extend(_excerpt(diagnostic))
    if diagnostic.hint:
        lines.append(f"  = hint: {diagnostic.hint}")
    return "\n".join(lines)


def render_json(diagnostics: Iterable[Diagnostic], files_checked: int) -> str:
    """Render diagnostics as one JSON document with a versioned schema."""
    items = [asdict(item) for item in diagnostics]
    return json.dumps(
        {"version": JSON_SCHEMA_VERSION, "files_checked": files_checked,
         "error_count": sum(item["severity"] == "error" for item in items), "diagnostics": items},
        ensure_ascii=False, indent=2,
    )
