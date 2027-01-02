"""Name resolution for strategy files.

The parser records every entity it declares and every name a flow step refers
to, each with its source token. `check_strategy_names` resolves them before the
IR reaches pydantic, so an undefined or misused name is reported at the exact
reference with a stable code instead of as a schema failure with no location
(#39). The pydantic validators in `models.py` stay as a guard for JSON IR input.
"""

from __future__ import annotations

import difflib
from dataclasses import dataclass, field

from funnelscript.tokens import Token

UNDEFINED_NAME = "FNL-S302"
DUPLICATE_NAME = "FNL-S303"

_ARTICLE = {"audience": "an audience", "touchpoint": "a touchpoint"}


class StrategyNameError(Exception):
    """An entity name that is declared twice or referenced without a matching declaration."""

    def __init__(self, code: str, message: str, token: Token) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.token = token


@dataclass
class StrategyNames:
    """Declarations and references collected while parsing one strategy."""

    declared: dict[str, tuple[str, Token]] = field(default_factory=dict)
    references: list[tuple[str, str, Token]] = field(default_factory=list)

    def declare(self, kind: str, token: Token) -> None:
        name = str(token.value)
        if name in self.declared:
            previous_kind, previous = self.declared[name]
            raise StrategyNameError(
                DUPLICATE_NAME,
                f"'{name}' is already declared as {_ARTICLE[previous_kind]} on line {previous.line}",
                token,
            )
        self.declared[name] = (kind, token)

    def refer(self, kind: str, role: str, token: Token) -> None:
        """Record that `token` must name an entity of `kind`; `role` says where it is used."""
        self.references.append((kind, role, token))


def check_strategy_names(names: StrategyNames) -> None:
    """Raise on the first reference that does not resolve to an entity of the expected kind."""
    for kind, role, token in names.references:
        name = str(token.value)
        declared = names.declared.get(name)
        if declared is None:
            raise StrategyNameError(
                UNDEFINED_NAME, f"undefined {kind} '{name}' used as {role}{_suggestion(names, kind, name)}", token
            )
        if declared[0] != kind:
            raise StrategyNameError(
                UNDEFINED_NAME,
                f"'{name}' is {_ARTICLE[declared[0]]}, but {role} must be {_ARTICLE[kind]}",
                token,
            )


def _suggestion(names: StrategyNames, kind: str, name: str) -> str:
    candidates = [n for n, (k, _) in names.declared.items() if k == kind]
    close = difflib.get_close_matches(name, candidates, n=1, cutoff=0.6)
    if close:
        return f"; did you mean '{close[0]}'?"
    if candidates:
        return f"; declared {kind}s: {', '.join(sorted(candidates))}"
    return f"; this strategy declares no {kind}s"
