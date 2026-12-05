"""fpm_command must prefer the `fnpm` executable and fall back to legacy `fpm`.

H: the package manager distribution is `fnpm`; `fpm` on a machine may be the
unrelated Fortran Package Manager, so `fnpm` must always win when present.
Invariant: if which("fnpm") resolves, it is the executable that is run, whatever
which("fpm") returns.
"""

from __future__ import annotations

import subprocess

import pytest

from funnelscript import cli


class _Done:
    returncode = 0


def _patch(monkeypatch: pytest.MonkeyPatch, available: dict[str, str]) -> list[list[str]]:
    calls: list[list[str]] = []
    monkeypatch.setattr(cli.shutil, "which", lambda name: available.get(name))

    def fake_run(cmd, check=False):  # noqa: ANN001
        calls.append(list(cmd))
        return _Done()

    monkeypatch.setattr(subprocess, "run", fake_run)
    return calls


def test_prefers_fnpm_over_fpm(monkeypatch: pytest.MonkeyPatch) -> None:
    calls = _patch(monkeypatch, {"fnpm": "/bin/fnpm", "fpm": "/bin/fpm"})
    assert cli.fpm_command(["--help"]) == 0
    assert calls == [["/bin/fnpm", "--help"]]


def test_falls_back_to_legacy_fpm(monkeypatch: pytest.MonkeyPatch) -> None:
    calls = _patch(monkeypatch, {"fpm": "/bin/fpm"})
    assert cli.fpm_command(["verify"]) == 0
    assert calls == [["/bin/fpm", "verify"]]


def test_uses_fnpm_alone(monkeypatch: pytest.MonkeyPatch) -> None:
    calls = _patch(monkeypatch, {"fnpm": "/bin/fnpm"})
    assert cli.fpm_command(["graph"]) == 0
    assert calls == [["/bin/fnpm", "graph"]]
