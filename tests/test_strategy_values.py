"""Strategy `key = value` parsing: signed numbers and clear value errors (issue #38)."""

from __future__ import annotations

from pathlib import Path

import pytest

from funnelscript.parser import Parser, ParserError

VALID_REST = (
    'audience a { size = 100; } '
    'touchpoint t { type = "paid_traffic"; base_cpc = 1; } '
    'touchpoint l { type = "conversion_surface"; conversion_rate = 0.5; } } '
    "flow { trigger T from a via t to l; } simulate { agents = 10; } }"
)


def _write(tmp_path: Path, source: str) -> Path:
    path = tmp_path / "s.fnls"
    path.write_text(source, encoding="utf-8")
    return path


def test_negative_budget_reaches_range_validation_instead_of_a_parse_error(tmp_path: Path) -> None:
    path = _write(tmp_path, "strategy S { entities { budget b { total = -10; } " + VALID_REST)
    with pytest.raises(ParserError) as exc_info:
        Parser.from_file(path)
    assert exc_info.value.code == "FNL-S301"
    assert exc_info.value.message == "'total' must be greater than 0, got -10"


def test_signed_values_are_parsed_in_free_form_blocks(tmp_path: Path) -> None:
    source = "strategy S { environment { shock = -0.25; } entities { budget b { total = 50; } " + VALID_REST
    ast = Parser.from_file(_write(tmp_path, source))
    assert ast.environment["shock"] == -0.25


def test_minus_without_a_number_names_the_key(tmp_path: Path) -> None:
    source = 'strategy S { environment { mood = -"low"; } entities { budget b { total = 50; } ' + VALID_REST
    with pytest.raises(ParserError) as exc_info:
        Parser.from_file(_write(tmp_path, source))
    assert "Expected a number after '-' in the value of 'mood'" in str(exc_info.value)


def test_missing_value_names_the_key_and_the_token(tmp_path: Path) -> None:
    source = "strategy S { entities { budget b { total = ; } " + VALID_REST
    with pytest.raises(ParserError) as exc_info:
        Parser.from_file(_write(tmp_path, source))
    message = str(exc_info.value)
    assert "Expected a value for 'total', found SEMICOLON" in message
    assert "line 1, column 44" in message
