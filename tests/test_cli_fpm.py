"""Verification suite for FunnelScript CLI 'fpm' command integration."""

from __future__ import annotations

import importlib
import os
from pathlib import Path
import shutil
import sys
import pytest

from funnelscript.cli import fpm_command


def _is_fpm_available() -> bool:
    """Mirror fpm_command discovery: a candidate counts only if it can actually run.

    A sibling ``fpm/src`` directory is not enough. It must import, which also
    requires fpm's own dependencies (click, tomli-w) in this environment.
    """
    if shutil.which("fpm") is not None:
        return True
    candidate_dirs = [
        Path(__file__).resolve().parents[2] / "fpm",
        Path.cwd().parent / "fpm",
        Path.cwd() / "fpm",
    ]
    for cand in candidate_dirs:
        venv_bin = cand / ".venv/bin/fpm"
        if venv_bin.is_file() and os.access(venv_bin, os.X_OK):
            return True
    saved_path = list(sys.path)
    saved_modules = {k: v for k, v in sys.modules.items() if k == "fpm" or k.startswith("fpm.")}
    try:
        for cand in candidate_dirs:
            if (cand / "src").is_dir():
                sys.path.insert(0, str(cand / "src"))
        importlib.import_module("fpm.cli")
        return True
    except ImportError:
        return False
    finally:
        sys.path[:] = saved_path
        for k in [k for k in sys.modules if k == "fpm" or k.startswith("fpm.")]:
            del sys.modules[k]
        sys.modules.update(saved_modules)


def test_cli_fpm_command_help(capsys):
    code = fpm_command(["--help"])
    if not _is_fpm_available():
        assert code == 1
        assert "fpm (Funnel Package Manager) executable not found" in capsys.readouterr().out
    else:
        assert code == 0


def test_cli_fpm_command_init_scaffold(tmp_path: Path, capsys):
    target_dir = tmp_path / "test_pkg"
    code = fpm_command(["init", "myorg/custom_strategy", "--dir", str(target_dir)])
    if not _is_fpm_available():
        assert code == 1
        assert "fpm (Funnel Package Manager) executable not found" in capsys.readouterr().out
    else:
        assert code == 0
        assert (target_dir / "fpm.toml").is_file()
        assert (target_dir / "index.fnls").is_file()
        assert (target_dir / "README.md").is_file()
        assert (target_dir / ".gitignore").is_file()

        manifest_content = (target_dir / "fpm.toml").read_text(encoding="utf-8")
        assert 'name = "myorg/custom_strategy"' in manifest_content


def test_cli_fpm_command_verify_on_invalid_pkg(tmp_path: Path):
    # Empty dir without fpm.toml
    bad_dir = tmp_path / "empty_pkg"
    bad_dir.mkdir()
    code = fpm_command(["verify"])
    # Should exit non-zero since no fpm.toml/fpm.lock
    assert code != 0
