"""Packaging metadata must not resolve the `fpm` extra to a foreign PyPI project.

H: no optional-dependency requirement may name the bare PyPI project `fpm`,
because that name is owned by the Fortran Package Manager (fortran-lang), not
by the FunnelScript package manager (github.com/funnelscript/fpm).
Invariant: for every extra E, no requirement r in E has canonical name "fpm".
"""

from __future__ import annotations

import re
import tomllib
from pathlib import Path

PYPROJECT = Path(__file__).resolve().parents[1] / "pyproject.toml"


def _canonical_name(requirement: str) -> str:
    name = re.split(r"[\s<>=!~;\[@(]", requirement.strip(), maxsplit=1)[0]
    return re.sub(r"[-_.]+", "-", name).lower()


def test_no_extra_depends_on_foreign_pypi_fpm() -> None:
    data = tomllib.loads(PYPROJECT.read_text(encoding="utf-8"))
    extras = data["project"].get("optional-dependencies", {})
    offenders = {
        extra: [r for r in reqs if _canonical_name(r) == "fpm"]
        for extra, reqs in extras.items()
    }
    offenders = {k: v for k, v in offenders.items() if v}
    assert not offenders, f"extras resolve to the unrelated PyPI project 'fpm': {offenders}"
