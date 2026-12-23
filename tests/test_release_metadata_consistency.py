"""Package metadata, README and the preview guide must state one maturity."""

from pathlib import Path
import re
import tomllib

ROOT = Path(__file__).resolve().parents[1]
PYPROJECT = ROOT / "pyproject.toml"
README = ROOT / "README.md"
PREVIEW = ROOT / "docs" / "EXPERIMENTAL_PREVIEW.md"

DEVELOPMENT_STATUS = "Development Status :: "


def _project():
    return tomllib.loads(PYPROJECT.read_text(encoding="utf-8"))["project"]


def test_readme_states_the_development_status_declared_in_pyproject():
    classifiers = [c for c in _project()["classifiers"] if c.startswith(DEVELOPMENT_STATUS)]
    assert len(classifiers) == 1, f"expected exactly one development status, found {classifiers}"
    declared = classifiers[0]
    readme = README.read_text(encoding="utf-8")
    assert declared in readme, (
        "README must state the maturity that pyproject declares; expected the line "
        f"'{declared}' in README.md"
    )


def test_readme_version_badge_matches_the_packaged_version():
    version = _project()["version"]
    readme = README.read_text(encoding="utf-8")
    badge = re.search(r"badge/version-([0-9][^-]*)-", readme)
    assert badge, "README must carry a version badge"
    assert badge.group(1) == version, (
        f"README badge says {badge.group(1)} while pyproject says {version}"
    )


def test_preview_guide_points_at_the_published_release_channel():
    preview = PREVIEW.read_text(encoding="utf-8")
    version = _project()["version"]
    assert "git+https://github.com/funnelscript/funnelscript@v0.2.0a1" not in preview, (
        "docs/EXPERIMENTAL_PREVIEW.md still installs the superseded v0.2.0a1 tag"
    )
    assert "not PyPI" not in preview, (
        "docs/EXPERIMENTAL_PREVIEW.md must not deny the PyPI release channel"
    )
    assert version in preview, f"preview guide must name the current release {version}"
    assert "PyPI" in preview, "preview guide must name PyPI as the install channel"
