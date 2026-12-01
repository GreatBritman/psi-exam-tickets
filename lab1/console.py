"""Посимвольный ввод строки с перехватом ESC (Windows)."""

import msvcrt
import sys

ESC = "\x1b"
ENTER = "\r"
BACKSPACE = "\x08"
CTRL_C = "\x03"


class ExitRequested(Exception):
    """Пользователь нажал ESC."""


def read_line(prompt, getch=msvcrt.getwch, kbhit=msvcrt.kbhit, write=None):
    """Прочитать строку. ESC в любой момент вызывает ExitRequested."""
    write = write or _write
    write(prompt)
    buffer = []
    while True:
        char = getch()
        if char == ESC:
            write("\n")
            raise ExitRequested
        if char == CTRL_C:
            raise KeyboardInterrupt
        if char in (ENTER, "\n"):
            write("\n")
            return "".join(buffer)
        if char == BACKSPACE:
            if buffer:
                buffer.pop()
                write("\b \b")
            continue
        # Стрелки и F-клавиши приходят парой кодов; «à» имеет тот же код \xe0,
        # но без второго символа в очереди.
        if char == "\x00" or (char == "\xe0" and kbhit()):
            getch()
            continue
        if char.isprintable():
            buffer.append(char)
            write(char)


def read_nonempty(prompt, write=None, **kwargs):
    """Повторять запрос, пока не введена непустая строка."""
    write = write or _write
    while True:
        value = read_line(prompt, write=write, **kwargs).strip()
        if value:
            return value
        write("Поле не может быть пустым.\n")


def _write(text):
    sys.stdout.write(text)
    sys.stdout.flush()
