"""Разбор tickets.docx."""

import logging
import re
import zipfile
from dataclasses import dataclass
from pathlib import Path

from docx import Document
from docx.opc.exceptions import OpcError

from .errors import SourceError

QUESTIONS_PER_TICKET = 3
TICKET_WORD = re.compile(r"^Билет\b", re.IGNORECASE)
TICKET_HEADER = re.compile(r"^Билет\s*№?\s*(\d+)\s*[.:]?$", re.IGNORECASE)
QUESTION = re.compile(r"^\d+[.)]\s*(\S.*)$")

log = logging.getLogger(__name__)


@dataclass(frozen=True)
class Ticket:
    number: int
    questions: tuple


def load_tickets(path):
    """Вернуть словарь {номер: билет}; некорректные билеты пропускаются."""
    path = Path(path)
    if not path.exists():
        raise SourceError(f"Не найден файл {path.name}.")
    try:
        document = Document(str(path))
    except PermissionError as error:
        raise SourceError(f"Файл {path.name} недоступен для чтения.") from error
    except (OpcError, zipfile.BadZipFile, KeyError, ValueError, OSError) as error:
        raise SourceError(f"Файл {path.name} не является документом Word.") from error
    return parse_tickets(_lines(document))


def parse_tickets(lines):
    """Собрать билеты из последовательности строк документа."""
    tickets = {}
    number, questions = None, []

    def finish():
        if number is None:
            return
        if len(questions) < QUESTIONS_PER_TICKET:
            log.warning("Билет %d пропущен: вопросов %d из %d",
                        number, len(questions), QUESTIONS_PER_TICKET)
        elif number in tickets:
            log.warning("Билет %d пропущен: такой номер уже есть", number)
        else:
            if len(questions) > QUESTIONS_PER_TICKET:
                log.warning("Билет %d: лишние вопросы отброшены", number)
            tickets[number] = Ticket(number, tuple(questions[:QUESTIONS_PER_TICKET]))

    for line in lines:
        header = TICKET_HEADER.match(line)
        if header:
            finish()
            number, questions = int(header.group(1)), []
            continue
        question = QUESTION.match(line)
        if question:
            if number is not None:
                questions.append(question.group(1))
            continue
        if TICKET_WORD.match(line):
            # Вопросы под таким заголовком нельзя отнести к предыдущему билету.
            finish()
            number, questions = None, []
            log.warning("Заголовок не распознан, билет пропущен: %r", line)
    finish()
    return tickets


def _lines(document):
    """Строки документа; автоматическая нумерация Word превращается в «1. »."""
    for paragraph in document.paragraphs:
        numbered = paragraph._p.pPr is not None and paragraph._p.pPr.numPr is not None
        for part in paragraph.text.splitlines():
            part = part.strip()
            if not part:
                continue
            if numbered and not QUESTION.match(part) and not TICKET_WORD.match(part):
                part = f"1. {part}"
            yield part
