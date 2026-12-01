"""Основной цикл консольного генератора билетов."""

import argparse
import random
import sys

from . import console
from .console import ExitRequested
from .journal import Journal, JournalError, JournalLocked

FIRST_TICKET = 1
LAST_TICKET = 20


def generate_ticket(rng=random):
    return rng.randint(FIRST_TICKET, LAST_TICKET)


def save_with_retry(journal, record, read_line, output):
    """Сохранить запись; при ошибке дать пользователю её исправить.

    Номер билета при повторе не меняется. ESC отменяет сохранение.
    """
    while True:
        try:
            journal.append(*record)
            return
        except (JournalError, OSError) as error:
            output(f"Запись не сохранена: {error}")
            if isinstance(error, JournalLocked):
                output(f"Закройте файл {journal.path.name} в Excel и нажмите Enter для повтора.")
            else:
                output("Устраните причину и нажмите Enter для повтора.")
            try:
                read_line("")
            except ExitRequested:
                output("Выход без сохранения последней записи.")
                raise


def run(journal, read_nonempty=console.read_nonempty, read_line=console.read_line,
        output=print, ticket_source=generate_ticket):
    output("Для выхода нажмите ESC.")
    try:
        while True:
            last_name = read_nonempty("Last name: ")
            first_name = read_nonempty("First name: ")
            ticket = ticket_source()
            output(f"Билет № {ticket}")
            save_with_retry(journal, (last_name, first_name, ticket), read_line, output)
    except ExitRequested:
        output("Работа завершена.")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Генератор экзаменационных билетов")
    parser.add_argument("--journal", default="journal.xlsx", help="путь к файлу журнала")
    args = parser.parse_args(argv)
    if not sys.stdin.isatty():
        print("Запустите приложение в окне консоли: ввод читается с клавиатуры.")
        return 1
    try:
        run(Journal(args.journal))
    except KeyboardInterrupt:
        print("\nРабота прервана.")
    return 0
