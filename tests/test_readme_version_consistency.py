"""README must not drift from the released package metadata.

H: user-facing install and version statements in README.md derive from
pyproject.toml, not from a past preview tag.
Invariants: the version badge equals project.version; the install snippets do not
pin an older tag than project.version; no hard-coded test-count badge or claim.
"""

from __future__ import annotations

import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
README = (ROOT / "README.md").read_text(encoding="utf-8")
VERSION = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]


def test_version_badge_matches_pyproject() -> None:
    match = re.search(r"badge/version-([^-]+)-", README)
    assert match, "README has no version badge"
    assert match.group(1).replace("--", "-") == VERSION


def test_install_snippets_do_not_pin_older_tag() -> None:
    pinned = set(re.findall(r"funnelscript@(v[0-9][^\"'\s]*)", README))
    assert pinned <= {f"v{VERSION}"}, f"README pins stale tags: {sorted(pinned)}"


def test_no_hardcoded_test_counts() -> None:
    assert not re.search(r"badge/tests-\d+", README)
    assert not re.search(r"#\s*\d+\s+passed", README)
    assert not re.search(r"all\s+\d+\s+tests", README)
