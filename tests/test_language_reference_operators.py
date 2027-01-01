"""The published operator reference and the implemented operators must agree.

The language reference is the only place a reader can learn what an operator takes,
returns and rejects, so an operator that exists in code but not in the reference (or the
reverse) is a documentation defect that ships silently. These tests fail when the two
drift apart, and they hold the checker's arity rules to the table the reference publishes.
"""

from __future__ import annotations

import re
import tempfile
from pathlib import Path

import pytest

from funnelscript.compiler.world_ast import (
    BUILTIN_ARITY,
    BUILTIN_FUNCTIONS,
    SAMPLE_DISTRIBUTIONS,
    WorldTypeError,
)
from funnelscript.parser import Parser, ParserError
from funnelscript.tokens import Lexer

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / "docs" / "LANGUAGE_REFERENCE_WORLD_RULES.md"
README = ROOT / "README.md"
SECTION = "## Operator reference"

ROW = re.compile(r"^\|\s*`([a-z_]+)\(([^`]*)`\s*\|")
DISTRIBUTION_ROW = re.compile(r"^\|\s*`sample ([a-z]+)\(([^`]*)`\s*\|")

# One call per operator that must pass the checker; the arity tests below use these
# argument lists to prove the documented signature is the one the checker enforces.
VALID_CALLS = {
    "abs": "abs(1.0)",
    "adstock": "adstock(1.0, 0.4)",
    "blend": "blend(1.0, 2.0, 0.5)",
    "clamp": "clamp(1.0, 0.0, 2.0)",
    "ewma": "ewma(1.0, 2.0, 0.5)",
    "exp": "exp(1.0)",
    "fuse": "fuse(1.0, 1.0, 2.0, 1.0)",
    "hill": "hill(1.0, 2.0, 0.8)",
    "log": "log(2.0)",
    "logit": "logit(0.5)",
    "max": "max(1.0, 2.0)",
    "min": "min(1.0, 2.0)",
    "sigmoid": "sigmoid(1.0)",
    "sqrt": "sqrt(4.0)",
}


def operator_section() -> list[str]:
    """Return the lines of the operator reference section."""
    lines = REFERENCE.read_text(encoding="utf-8").splitlines()
    try:
        start = lines.index(SECTION)
    except ValueError:
        pytest.fail(f"{REFERENCE.name} has no section titled {SECTION!r}")
    section: list[str] = []
    for line in lines[start + 1:]:
        if line.startswith("## "):
            break
        section.append(line)
    return section


def documented_operators() -> dict[str, str]:
    found: dict[str, str] = {}
    for line in operator_section():
        match = ROW.match(line)
        if match:
            found[match.group(1)] = match.group(2)
    return found


def documented_distributions() -> set[str]:
    return {
        match.group(1)
        for match in (DISTRIBUTION_ROW.match(line) for line in operator_section())
        if match
    }


def world_source(expression: str, state_type: str = "float") -> str:
    return (
        "world W { entity Calc { state value: %s = %s; "
        "rule Compute on event Tick { transition value = %s; } } }"
        % (state_type, "false" if state_type == "bool" else "1.0", expression)
    )


def checked(expression: str, state_type: str = "float"):
    """Type-check a one-entity World whose single transition holds the expression."""
    with tempfile.NamedTemporaryFile("w", suffix=".fnls", delete=False) as handle:
        handle.write(world_source(expression, state_type))
        path = Path(handle.name)
    try:
        return Parser.from_file(path)
    finally:
        path.unlink()


FX_WORLD = """world FX {
  entity CrossBorder {
    state usd_spend: Currency<USD> = 1000;
    state fx_rate: Rate<Currency<EUR> / Currency<USD>> = 0.92;
    state eur_spend: Currency<EUR> = 0;
    event Settle();
    rule OnSettle on event Settle {
      transition eur_spend = fx_convert(usd_spend, fx_rate);
    }
  }
}
"""


def test_reference_section_exists():
    assert operator_section(), "operator reference section is empty"


def test_every_implemented_operator_is_documented():
    undocumented = sorted(set(BUILTIN_FUNCTIONS) - set(documented_operators()))
    assert not undocumented, f"implemented but undocumented: {undocumented}"


def test_every_documented_operator_is_implemented():
    invented = sorted(set(documented_operators()) - set(BUILTIN_FUNCTIONS))
    assert not invented, f"documented but not implemented: {invented}"


def test_every_distribution_is_documented_and_implemented():
    assert set(SAMPLE_DISTRIBUTIONS) == documented_distributions()


@pytest.mark.parametrize("function", sorted(VALID_CALLS))
def test_checker_accepts_the_documented_signature(function):
    checked(VALID_CALLS[function])


def test_fx_convert_accepts_an_amount_and_a_matching_rate():
    """fx_convert is dimensioned, so it is proven against a currency pair, not a float."""
    with tempfile.NamedTemporaryFile("w", suffix=".fnls", delete=False) as handle:
        handle.write(FX_WORLD)
        path = Path(handle.name)
    try:
        assert Parser.from_file(path).name == "FX"
    finally:
        path.unlink()


@pytest.mark.parametrize("function", BUILTIN_FUNCTIONS)
def test_checker_rejects_argument_counts_outside_the_documented_signature(function):
    minimum, maximum = BUILTIN_ARITY[function]
    with pytest.raises(WorldTypeError, match="expects"):
        checked("%s(%s)" % (function, ", ".join(["1.0"] * (maximum + 1))))
    if minimum > 1:
        with pytest.raises(WorldTypeError, match="expects"):
            checked("%s(%s)" % (function, ", ".join(["1.0"] * (minimum - 1))))


def test_unknown_function_is_rejected():
    with pytest.raises(WorldTypeError, match="Unknown built-in function"):
        checked("squareroot(1.0)")


@pytest.mark.parametrize("distribution", SAMPLE_DISTRIBUTIONS)
def test_documented_distributions_parse(distribution):
    if distribution == "bernoulli":
        expression, state_type = "sample bernoulli(0.5)", "bool"
    else:
        expression, state_type = "sample %s(0.0, 1.0)" % distribution, "float"
    tokens = Lexer(world_source(expression, state_type)).tokenize()
    assert Parser(tokens).parse_world().name == "W"


def test_unknown_distribution_is_rejected():
    expression = "sample gamma(1.0, 2.0)"
    with pytest.raises(ParserError, match="Unknown sample distribution"):
        Parser(Lexer(world_source(expression)).tokenize()).parse_world()


def test_readme_points_at_the_operator_reference():
    readme = README.read_text(encoding="utf-8")
    assert "LANGUAGE_REFERENCE_WORLD_RULES.md#operator-reference" in readme
    grammar = readme.split("### EBNF Grammar", 1)[1].split("```ebnf", 1)[1].split("```", 1)[0]
    assert "CallExpression" in grammar, "README EBNF excerpt has no function-call production"
    assert '"normal"' in grammar, "README EBNF excerpt omits sample normal"
