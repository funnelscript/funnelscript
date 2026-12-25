"""failure-lessons/ must stay a registered, contiguous index.

H: AGENTS.md requires every failure lesson to be recorded in
failure-lessons/lessons-index.md, but nothing enforced it, so FL-029..FL-032
were added by four merged PRs without index rows.
Invariants: every FL id used in a lesson file has an index row; index ids run
FL-001..FL-N without gaps; every index row links to a file that exists.
"""

from __future__ import annotations

import re
from pathlib import Path

LESSONS = Path(__file__).resolve().parents[1] / "failure-lessons"
INDEX = LESSONS / "lessons-index.md"
ID = re.compile(r"FL-(\d{3})")
ROW = re.compile(r"\| \*\*FL-\d{3}\*\* \| \[[^\]]+\]\(([^)]+)\)")


def _index_text() -> str:
    return INDEX.read_text(encoding="utf-8")


def test_every_lesson_id_is_registered_in_the_index() -> None:
    registered = set(ID.findall(_index_text()))
    used: dict[str, set[str]] = {}
    for path in sorted(LESSONS.glob("*.md")):
        if path.name == INDEX.name:
            continue
        for lesson_id in ID.findall(path.read_text(encoding="utf-8")):
            used.setdefault(lesson_id, set()).add(path.name)
    missing = {key: sorted(value) for key, value in used.items() if key not in registered}
    assert not missing, f"failure lessons missing from lessons-index.md: {missing}"


def test_index_ids_are_contiguous_from_one() -> None:
    ids = sorted({int(lesson_id) for lesson_id in ID.findall(_index_text())})
    assert ids, "no lesson ids found in lessons-index.md"
    assert ids == list(range(1, ids[-1] + 1)), f"gaps in the lesson index: {ids}"


def test_every_index_row_links_to_an_existing_file() -> None:
    rows = ROW.findall(_index_text())
    assert len(rows) >= 28, f"index parsing found only {len(rows)} rows"
    missing = [target for target in rows if not (LESSONS / target.split("#")[0]).is_file()]
    assert not missing, f"index rows point at missing files: {missing}"
