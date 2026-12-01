from pathlib import Path

from openpyxl import load_workbook

from lab1.app import generate_ticket, run
from lab1.console import ExitRequested
from lab1.journal import Journal, JournalLocked


def scripted(*values):
    items = iter(values)

    def read(_prompt, **_):
        value = next(items, ExitRequested)
        if value is ExitRequested:
            raise ExitRequested
        return value

    return read


def test_ticket_range():
    values = {generate_ticket() for _ in range(5000)}
    assert values == set(range(1, 21))


def test_three_students_then_esc(tmp_path):
    path = tmp_path / "journal.xlsx"
    out = []
    run(Journal(path), read_nonempty=scripted("A", "a", "B", "b", "C", "c"),
        output=out.append, ticket_source=lambda: 7)
    sheet = load_workbook(path).worksheets[0]
    assert sheet.max_row == 4
    assert out[0] == "Для выхода нажмите ESC."
    assert out.count("Билет № 7") == 3


def test_esc_on_first_name_writes_nothing(tmp_path):
    path = tmp_path / "journal.xlsx"
    run(Journal(path), read_nonempty=scripted("A"), output=lambda _: None)
    assert not path.exists()


class FlakyJournal:
    path = Path("journal.xlsx")

    def __init__(self, failures):
        self.failures = failures
        self.saved = []

    def append(self, *record):
        if self.failures:
            self.failures -= 1
            raise JournalLocked("файл занят")
        self.saved.append(record)


def test_locked_file_retry_keeps_ticket():
    journal, out = FlakyJournal(2), []
    tickets = iter([5, 9])
    run(journal, read_nonempty=scripted("A", "a"), read_line=scripted("", ""),
        output=out.append, ticket_source=lambda: next(tickets))
    assert journal.saved == [("A", "a", 5)]
    assert any("Закройте файл" in line for line in out)


def test_esc_during_retry_is_reported():
    journal, out = FlakyJournal(99), []
    run(journal, read_nonempty=scripted("A", "a"), read_line=scripted(), output=out.append)
    assert journal.saved == []
    assert "Выход без сохранения последней записи." in out
