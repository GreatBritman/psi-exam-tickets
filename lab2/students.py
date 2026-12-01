"""Чтение students.xlsx: лист = группа, строка = студент."""

import zipfile
from dataclasses import dataclass
from pathlib import Path

from openpyxl import load_workbook
from openpyxl.utils.exceptions import InvalidFileException

from .errors import SourceError


@dataclass(frozen=True)
class Student:
    group: str
    last_name: str
    first_name: str

    @property
    def label(self):
        return f"{self.last_name} {self.first_name}"


def load_students(path):
    """Вернуть словарь {группа: [студенты]} в порядке листов книги."""
    path = Path(path)
    if not path.exists():
        raise SourceError(f"Не найден файл {path.name}.")
    try:
        book = load_workbook(path, data_only=True)
    except PermissionError as error:
        raise SourceError(f"Файл {path.name} недоступен для чтения.") from error
    except (zipfile.BadZipFile, InvalidFileException, KeyError, OSError) as error:
        raise SourceError(f"Файл {path.name} не является книгой Excel.") from error
    return {
        sheet.title.strip(): _read_group(sheet, sheet.title.strip())
        for sheet in book.worksheets
    }


def _read_group(sheet, group):
    students = {}
    for last_name, first_name in sheet.iter_rows(
        min_row=2, min_col=1, max_col=2, values_only=True
    ):
        last_name, first_name = _text(last_name), _text(first_name)
        if last_name and first_name:
            students[Student(group, last_name, first_name)] = None
    return list(students)


def _text(value):
    return "" if value is None else str(value).strip()
