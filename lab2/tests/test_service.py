from datetime import datetime, timedelta
from random import Random

import pytest
from openpyxl import load_workbook

from lab2 import results
from lab2.errors import ResultsError, ResultsLocked
from lab2.results import HEADER, ResultsJournal
from lab2.service import TicketService
from lab2.students import Student
from lab2.tickets import Ticket

POPA = Student("TI-235", "Popa", "Ion")
NAMESAKE = Student("TI-236", "Popa", "Ion")
TICKETS = {n: Ticket(n, ("a", "b", "c")) for n in (1, 2, 4, 7)}


@pytest.fixture
def journal(tmp_path):
    return ResultsJournal(tmp_path / "results.xlsx")


@pytest.fixture
def service(journal):
    moments = (datetime(2026, 12, 1, 10) + timedelta(minutes=i) for i in range(1000))
    return TicketService(TICKETS, journal, Random(1), lambda: next(moments))


def rows(journal):
    sheet = load_workbook(journal.path).worksheets[0]
    return [tuple(r) for r in sheet.iter_rows(values_only=True)]


def test_first_issue_writes_header_and_row(service, journal):
    issue = service.issue(POPA)
    assert not issue.repeat
    assert rows(journal) == [HEADER, ("TI-235", "Popa", "Ion", issue.ticket.number,
                                      datetime(2026, 12, 1, 10), "нет")]


def test_same_student_gets_same_ticket_and_new_row(service, journal):
    first = service.issue(POPA)
    service.issue(Student("TI-235", "Rusu", "Ana"))
    before = rows(journal)
    for _ in range(5):
        again = service.issue(POPA)
        assert again.repeat and again.ticket == first.ticket
    after = rows(journal)
    assert after[:len(before)] == before
    assert [r[5] for r in after[len(before):]] == ["да"] * 5


def test_survives_restart(service, journal):
    number = service.issue(POPA).ticket.number
    for seed in range(20):
        fresh = TicketService(TICKETS, ResultsJournal(journal.path), Random(seed))
        assert fresh.issue(POPA).ticket.number == number


def test_first_record_wins(journal, service):
    when = datetime(2026, 12, 1)
    journal.append(POPA, 2, when, False)
    journal.append(POPA, 7, when, True)
    assert service.issue(POPA).ticket.number == 2


def test_history_is_chronological(service, journal):
    for student in (POPA, NAMESAKE, POPA):
        service.issue(student)
    moments = [r[4] for r in rows(journal)[1:]]
    assert moments == sorted(moments) and len(moments) == 3


def test_same_name_in_other_group_is_another_student(service):
    service.issue(POPA)
    assert not service.issue(NAMESAKE).repeat


def test_only_existing_tickets_are_drawn(tmp_path):
    service = TicketService(TICKETS, ResultsJournal(tmp_path / "r.xlsx"))
    drawn = {service.issue(Student("G", str(i), "x")).ticket.number for i in range(60)}
    assert drawn <= set(TICKETS)


def test_ticket_removed_from_file_keeps_number(journal):
    journal.append(POPA, 99, datetime(2026, 12, 1), False)
    issue = TicketService(TICKETS, journal).issue(POPA)
    assert issue.ticket == Ticket(99, ()) and issue.repeat


def test_locked_results(service, journal, monkeypatch):
    service.issue(POPA)
    content = journal.path.read_bytes()

    def denied(*_):
        raise PermissionError(13, "занято")

    monkeypatch.setattr(results.os, "replace", denied)
    with pytest.raises(ResultsLocked):
        service.issue(NAMESAKE)
    assert journal.path.read_bytes() == content
    monkeypatch.undo()
    assert not service.issue(NAMESAKE).repeat


def test_broken_results_not_overwritten(service, journal):
    journal.path.write_text("x", encoding="utf-8")
    with pytest.raises(ResultsError):
        service.issue(POPA)
    assert journal.path.read_text(encoding="utf-8") == "x"
