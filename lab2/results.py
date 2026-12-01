"""Журнал results.xlsx: только дописывание в конец."""

import os
import zipfile
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.utils.exceptions import InvalidFileException

from .errors import ResultsError, ResultsLocked

HEADER = ("Группа", "Фамилия", "Имя", "Номер билета", "Дата и время", "Повтор (да/нет)")
WIDTHS = (12, 20, 20, 15, 20, 16)


class ResultsJournal:
    def __init__(self, path):
        self.path = Path(path)

    def first_ticket(self, student):
        """Номер билета из самой первой записи студента или None."""
        if not self.path.exists():
            return None
        key = _key(student.group, student.last_name, student.first_name)
        rows = self._load().worksheets[0].iter_rows(
            min_row=2, min_col=1, max_col=4, values_only=True
        )
        for *person, number in rows:
            if _key(*person) == key and number is not None:
                return int(number)
        return None

    def append(self, student, ticket, when, repeat):
        """Дописать строку в конец и сразу сохранить файл."""
        book = self._load() if self.path.exists() else _new_book()
        sheet = book.worksheets[0]
        row = sheet.max_row + 1
        values = (student.group, student.last_name, student.first_name,
                  ticket, when, "да" if repeat else "нет")
        for column, value in enumerate(values, start=1):
            cell = sheet.cell(row=row, column=column, value=value)
            if isinstance(value, str):
                cell.data_type = "s"  # «=…» остаётся текстом, а не формулой
        sheet.cell(row=row, column=5).number_format = "dd.mm.yyyy hh:mm:ss"
        temp = self.path.with_name(self.path.name + ".tmp")
        try:
            book.save(temp)
            os.replace(temp, self.path)
        except PermissionError as error:
            raise ResultsLocked(f"Файл {self.path.name} недоступен для записи.") from error
        except OSError as error:
            raise ResultsError(f"Файл {self.path.name} не сохранён: {error}") from error
        finally:
            temp.unlink(missing_ok=True)

    def _load(self):
        try:
            return load_workbook(self.path)
        except PermissionError as error:
            raise ResultsLocked(f"Файл {self.path.name} недоступен.") from error
        except (zipfile.BadZipFile, InvalidFileException, KeyError, OSError) as error:
            raise ResultsError(f"Файл {self.path.name} повреждён.") from error


def _new_book():
    book = Workbook()
    sheet = book.active
    sheet.title = "Results"
    sheet.append(HEADER)
    for letter, width in zip("ABCDEF", WIDTHS):
        sheet.column_dimensions[letter].width = width
    return book


def _key(*parts):
    return tuple(str(part or "").strip().casefold() for part in parts)
