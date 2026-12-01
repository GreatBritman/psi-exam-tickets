from datetime import datetime

import pytest
from openpyxl import load_workbook

from lab1 import journal as journal_module
from lab1.journal import HEADER, Journal, JournalCorrupted, JournalLocked

WHEN = datetime(2026, 12, 1, 10, 30, 15)


def rows(path):
    return [tuple(r) for r in load_workbook(path).worksheets[0].iter_rows(values_only=True)]


def test_creates_file_with_header(tmp_path):
    path = tmp_path / "journal.xlsx"
    Journal(path).append("Popa", "Ion", 7, WHEN)
    assert rows(path) == [HEADER, ("Popa", "Ion", 7, WHEN)]


def test_second_run_appends_and_keeps_old_rows(tmp_path):
    path = tmp_path / "journal.xlsx"
    for name in "ABC":
        Journal(path).append(name, "x", 1, WHEN)
    before = rows(path)
    for name in "DE":
        Journal(path).append(name, "y", 2, WHEN)
    after = rows(path)
    assert len(after) == 6
    assert after[:4] == before


def test_saved_after_each_record(tmp_path):
    path = tmp_path / "journal.xlsx"
    journal = Journal(path)
    journal.append("A", "a", 1, WHEN)
    assert len(rows(path)) == 2
    journal.append("B", "b", 2, WHEN)
    assert len(rows(path)) == 3


def test_locked_file_reported_and_untouched(tmp_path, monkeypatch):
    path = tmp_path / "journal.xlsx"
    Journal(path).append("A", "a", 1, WHEN)
    content = path.read_bytes()

    def denied(*_):
        raise PermissionError(13, "занято")

    monkeypatch.setattr(journal_module.os, "replace", denied)
    with pytest.raises(JournalLocked):
        Journal(path).append("B", "b", 2, WHEN)
    assert path.read_bytes() == content
    assert list(tmp_path.iterdir()) == [path]


def test_corrupted_file_is_not_overwritten(tmp_path):
    path = tmp_path / "journal.xlsx"
    path.write_text("это не Excel", encoding="utf-8")
    with pytest.raises(JournalCorrupted):
        Journal(path).append("A", "a", 1, WHEN)
    assert path.read_text(encoding="utf-8") == "это не Excel"


def test_formula_like_name_stays_text(tmp_path):
    path = tmp_path / "journal.xlsx"
    Journal(path).append("=1+1", "Ion", 1, WHEN)
    cell = load_workbook(path).worksheets[0]["A2"]
    assert cell.value == "=1+1" and cell.data_type == "s"
