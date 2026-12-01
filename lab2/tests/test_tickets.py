import logging

import pytest
from docx import Document

from lab2.errors import SourceError
from lab2.tickets import load_tickets, parse_tickets


def make(path, *paragraphs):
    document = Document()
    for text in paragraphs:
        document.add_paragraph(text)
    document.save(str(path))
    return path


GOOD = ["Билет 1", "1. Первый", "2. Второй", "3. Третий"]


def test_parse_from_word(tmp_path):
    path = make(tmp_path / "t.docx", *GOOD, "Билет 2", "1. A", "2. B", "3. C")
    tickets = load_tickets(path)
    assert sorted(tickets) == [1, 2]
    assert tickets[1].questions == ("Первый", "Второй", "Третий")


def test_soft_line_breaks(tmp_path):
    path = make(tmp_path / "t.docx", "\n".join(GOOD))
    assert load_tickets(path)[1].questions[2] == "Третий"


def test_word_automatic_numbering(tmp_path):
    document = Document()
    document.add_paragraph("Билет 4")
    for text in "ABC":
        paragraph = document.add_paragraph(text)
        paragraph._p.get_or_add_pPr().get_or_add_numPr().get_or_add_numId().val = 1
    document.save(str(tmp_path / "t.docx"))
    assert load_tickets(tmp_path / "t.docx")[4].questions == ("A", "B", "C")


def test_ticket_with_two_questions_skipped_and_logged(caplog):
    with caplog.at_level(logging.WARNING):
        tickets = parse_tickets(
            ["Билет 1", "1. A", "2. B", "Билет 2", "1. A", "2. B", "3. C"])
    assert list(tickets) == [2]
    assert "Билет 1 пропущен" in caplog.text


def test_unrecognised_header_does_not_leak_questions(caplog):
    with caplog.at_level(logging.WARNING):
        tickets = parse_tickets([*GOOD, "Билет второй", "1. X", "2. Y", "3. Z"])
    assert list(tickets) == [1]
    assert tickets[1].questions == ("Первый", "Второй", "Третий")
    assert "не распознан" in caplog.text


def test_duplicate_number_keeps_first():
    tickets = parse_tickets([*GOOD, "Билет 1", "1. X", "2. Y", "3. Z"])
    assert tickets[1].questions[0] == "Первый"


def test_extra_questions_dropped():
    assert len(parse_tickets([*GOOD, "4. Лишний"])[1].questions) == 3


def test_missing_and_broken_file(tmp_path):
    with pytest.raises(SourceError, match="Не найден"):
        load_tickets(tmp_path / "no.docx")
    bad = tmp_path / "bad.docx"
    bad.write_text("текст", encoding="utf-8")
    with pytest.raises(SourceError, match="не является"):
        load_tickets(bad)
