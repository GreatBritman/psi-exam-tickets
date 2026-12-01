"""Журнал выданных билетов в файле Excel."""

import os
import zipfile
from datetime import datetime
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.utils.exceptions import InvalidFileException

HEADER = ("Last name", "First name", "Номер билета", "Дата и время")


class JournalError(Exception):
    """Запись в журнал не удалась; текст можно показать пользователю."""


class JournalLocked(JournalError):
    """Файл занят другой программой, обычно Excel."""


class JournalCorrupted(JournalError):
    """Файл существует, но это не книга Excel."""


class Journal:
    def __init__(self, path):
        self.path = Path(path)

    def append(self, last_name, first_name, ticket, when=None):
        """Дописать строку и сразу сохранить файл."""
        when = when or datetime.now()
        try:
            book = self._open()
            # Имена вида «=1+1» Excel принял бы за формулу, поэтому тип задан явно.
            sheet = book.worksheets[0]
            row = sheet.max_row + 1
            for column, value in enumerate((last_name, first_name, ticket, when), start=1):
                cell = sheet.cell(row=row, column=column, value=value)
                if isinstance(value, str):
                    cell.data_type = "s"
            sheet.cell(row=row, column=4).number_format = "dd.mm.yyyy hh:mm:ss"
            self._save(book)
        except PermissionError as error:
            raise JournalLocked(f"Файл {self.path.name} недоступен для записи.") from error

    def _open(self):
        if self.path.exists():
            try:
                return load_workbook(self.path)
            except (zipfile.BadZipFile, InvalidFileException, KeyError) as error:
                raise JournalCorrupted(
                    f"Файл {self.path.name} повреждён или не является книгой Excel. "
                    "Переименуйте или удалите его."
                ) from error
        book = Workbook()
        sheet = book.active
        sheet.title = "Journal"
        sheet.append(HEADER)
        for letter, width in zip("ABCD", (20, 20, 15, 20)):
            sheet.column_dimensions[letter].width = width
        return book

    def _save(self, book):
        """Сохранить через временный файл.

        Если процесс прервётся во время записи, прежний журнал останется целым:
        os.replace подменяет файл одной операцией.
        """
        temp = self.path.with_name(self.path.name + ".tmp")
        try:
            book.save(temp)
            os.replace(temp, self.path)
        finally:
            temp.unlink(missing_ok=True)
