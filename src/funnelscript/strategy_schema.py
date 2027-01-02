"""Field schemas for strategy entity and simulate blocks.

Every key a strategy block accepts is declared here, with its grammar name, the
legacy aliases still accepted, the IR field it lowers to and its value kind.
Unknown keys are rejected so that a typo can never fall back to a default (#48).
"""

from __future__ import annotations

import difflib
from dataclasses import dataclass
from typing import Any

from funnelscript.tokens import Token, TokenType

_DAYS_PER_UNIT = {"h": 1 / 24, "hours": 1 / 24, "d": 1, "days": 1, "w": 7, "weeks": 7, "m": 30, "months": 30}


class StrategyFieldError(Exception):
    """A strategy block entry that cannot be lowered; carries the offending token."""

    def __init__(self, message: str, token: Token) -> None:
        super().__init__(message)
        self.message = message
        self.token = token


class StrategyRangeError(StrategyFieldError):
    """A well-typed value outside the range its field allows."""

    code = "FNL-S301"


@dataclass(frozen=True)
class FieldSpec:
    target: str
    kind: str  # "number" | "integer" | "string" | "days" | "duration_text"
    aliases: tuple[str, ...] = ()
    required: bool = False
    choices: tuple[str, ...] = ()
    low: float | None = None
    high: float | None = None
    low_open: bool = False  # True when `low` itself is rejected (strictly greater than)


_UNIT: dict[str, Any] = {"low": 0, "high": 1}  # a share or score between 0 and 1

BUDGET_FIELDS = {
    "total": FieldSpec("total_budget", "number", ("total_budget",), required=True, low=0, low_open=True),
    "max_cpc": FieldSpec("max_cpc_limit", "number", ("max_cpc_limit",), low=0),
    "initial_cash": FieldSpec("initial_cash", "number", low=0),
    "settlement_delay": FieldSpec("settlement_delay_days", "days", low=0),
}
AUDIENCE_FIELDS = {
    "type": FieldSpec("type", "string", choices=("cold", "warm", "retargeting")),
    "size": FieldSpec("estimated_size", "integer", required=True, low=1),
    "brand_affinity": FieldSpec("brand_affinity", "number", ("affinity",), **_UNIT),
    "price_sensitivity": FieldSpec("price_sensitivity", "number", **_UNIT),
    "fomo_index": FieldSpec("fomo_index", "number", ("fomo",), **_UNIT),
    "buying_intent": FieldSpec("buying_intent_score", "number", ("buying_intent_score",), **_UNIT),
}
TOUCHPOINT_FIELDS = {
    "type": FieldSpec(
        "type", "string", required=True,
        choices=("paid_traffic", "conversion_surface", "retargeting_channel"),
    ),
    "platform": FieldSpec("platform", "string"),
    "medium": FieldSpec("medium", "string"),
    "base_cpc": FieldSpec("base_cpc", "number", low=0),
    "creative_score": FieldSpec("ad_creative_score", "number", ("ad_creative_score",), **_UNIT),
    "base_conversion_rate": FieldSpec("base_conversion_rate", "number", ("conversion_rate",), **_UNIT),
    "base_open_rate": FieldSpec("base_open_rate", "number", ("open_rate",), **_UNIT),
    "settlement_delay": FieldSpec("settlement_delay_days", "days", low=0),
}
SIMULATE_FIELDS = {
    "agents": FieldSpec("virtual_agents_count", "integer", ("virtual_agents_count",), low=1),
    "duration": FieldSpec("timeframe_days", "days", ("timeframe_days",), low=0, low_open=True),
    "sigma": FieldSpec("randomness_factor_sigma", "number", ("randomness_factor_sigma",), low=0),
    "trials": FieldSpec("trials", "integer", low=1),
    "tick_size": FieldSpec("tick_size", "duration_text"),
}
UNSUPPORTED_SIMULATE_KEYS = frozenset({"engine", "outputs"})


def _canonical_names(fields: dict[str, FieldSpec]) -> dict[str, str]:
    names = {name: name for name in fields}
    for name, spec in fields.items():
        for alias in spec.aliases:
            names[alias] = name
    return names


def _unknown_key_message(block: str, key: str, fields: dict[str, FieldSpec]) -> str:
    message = f"Unknown key '{key}' in {block} block"
    close = difflib.get_close_matches(key, list(_canonical_names(fields)), n=1, cutoff=0.6)
    if close:
        return f"{message}; did you mean '{close[0]}'?"
    return f"{message}; expected one of: {', '.join(sorted(fields))}"


def _to_days(value: Any, token: Token, key: str, whole: bool) -> float | int:
    if token.type == TokenType.DURATION:
        text = str(value)
        digits = text.rstrip("abcdefghijklmnopqrstuvwxyz")
        days = float(digits) * _DAYS_PER_UNIT[text[len(digits):]]
    elif token.type == TokenType.NUMBER:
        days = float(value)
    else:
        raise StrategyFieldError(f"'{key}' expects a duration such as 3d or 2w", token)
    if whole:
        if days != int(days):
            raise StrategyFieldError(f"'{key}' must be a whole number of days", token)
        return int(days)
    return days


def _coerce(spec: FieldSpec, key: str, value: Any, token: Token) -> Any:
    if spec.kind == "number":
        if token.type not in (TokenType.NUMBER, TokenType.PERCENTAGE) or isinstance(value, bool):
            raise StrategyFieldError(f"'{key}' expects a number", token)
        return float(value)
    if spec.kind == "integer":
        if token.type != TokenType.NUMBER or float(value) != int(value):
            raise StrategyFieldError(f"'{key}' expects a whole number", token)
        return int(value)
    if spec.kind == "days":
        return _to_days(value, token, key, whole=spec.target.endswith("_days"))
    if spec.kind == "duration_text":
        if token.type != TokenType.DURATION:
            raise StrategyFieldError(f"'{key}' expects a duration such as 1h", token)
        return str(value)
    if token.type not in (TokenType.STRING, TokenType.IDENTIFIER):
        raise StrategyFieldError(f"'{key}' expects a text value", token)
    if spec.choices and str(value) not in spec.choices:
        raise StrategyFieldError(f"'{key}' must be one of: {', '.join(spec.choices)}", token)
    return str(value)


def _number_text(value: float) -> str:
    return str(int(value)) if float(value) == int(value) else str(value)


def _check_range(spec: FieldSpec, key: str, value: Any, token: Token) -> None:
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        return
    too_low = spec.low is not None and (value <= spec.low if spec.low_open else value < spec.low)
    too_high = spec.high is not None and value > spec.high
    if not (too_low or too_high):
        return
    if spec.low is not None and spec.high is not None:
        expected = f"between {_number_text(spec.low)} and {_number_text(spec.high)}"
    elif spec.low_open:
        expected = f"greater than {_number_text(spec.low)}"
    else:
        expected = f"at least {_number_text(spec.low)}"
    raise StrategyRangeError(f"'{key}' must be {expected}, got {_number_text(value)}", token)


def read_block(
    block: str,
    fields: dict[str, FieldSpec],
    entries: list[tuple[Token, Any, Token]],
    owner: Token,
) -> dict[str, Any]:
    """Lower `(key token, value, value token)` entries to IR fields, rejecting anything unknown."""
    names = _canonical_names(fields)
    seen: dict[str, str] = {}
    result: dict[str, Any] = {}
    for key_token, value, value_token in entries:
        key = str(key_token.value)
        if block == "simulate" and key in UNSUPPORTED_SIMULATE_KEYS:
            raise StrategyFieldError(f"'{key}' is not supported in strategy files yet", key_token)
        if key not in names:
            raise StrategyFieldError(_unknown_key_message(block, key, fields), key_token)
        canonical = names[key]
        if canonical in seen:
            raise StrategyFieldError(
                f"'{key}' sets the same field as '{seen[canonical]}' in this {block} block", key_token
            )
        seen[canonical] = key
        spec = fields[canonical]
        result[spec.target] = _coerce(spec, key, value, value_token)
        _check_range(spec, key, result[spec.target], value_token)
    for name, spec in fields.items():
        if spec.required and name not in seen:
            raise StrategyFieldError(f"{block} '{owner.value}' is missing required key '{name}'", owner)
    return result
