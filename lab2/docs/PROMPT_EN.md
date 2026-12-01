# Prompt for Copilot Chat

> The prompt below is the technical specification for the coding agent.
> The code in this repository was generated with Claude Code from the same
> requirements, not with Copilot Chat.

You are a senior Python developer. Build a Windows desktop application
"Exam ticket generator" with **Python 3.11+, customtkinter, openpyxl and
python-docx**. Keep parsing, business logic and UI in separate modules, so that
everything except the UI can be unit-tested without a window.

## Inputs

- `students.xlsx`: one sheet per group, sheet name = group name. Row 1 is the
  header. From row 2: column A = last name, column B = first name. Skip blank rows.
- `tickets.docx`: a paragraph `Билет N` starts a ticket; the following paragraphs
  `1. text`, `2. text`, `3. text` are its questions. Lines may be separated by soft
  line breaks, and numbers may come from Word automatic numbering.

## UI

1. Two dropdowns: group, then student (`Last First`). The second is filled only
   after a group is chosen.
2. Button "Сгенерировать билет" is disabled until both are chosen.
3. A click opens a modal window: "Ваш билет № N" and three questions.
4. ESC closes only the result window. Both selections are reset for the next student.

## Ticket assignment

- Key = group + last name + first name. If the key is already in `results.xlsx`,
  reuse the ticket number of its FIRST record and append a row with Повтор = `да`.
- Otherwise choose randomly among the valid tickets and append with Повтор = `нет`.

## Output `results.xlsx`

Columns: Группа, Фамилия, Имя, Номер билета, Дата и время, Повтор (да/нет).
Create with a header if missing. Append only; never change existing rows. Save
immediately after each generation, atomically (temporary file + `os.replace`).

## Robustness

- Missing or unreadable input file: clear message, no crash, allow reload.
- Empty group: empty second list, disabled button, no exception.
- `results.xlsx` locked by Excel: message with Retry / Cancel. A cancelled record
  must not be shown to the student as an issued ticket.
- Malformed ticket (fewer than 3 questions, unrecognised header, duplicate number):
  skip it, write to the log, continue with the others.

## Tests (pytest)

Parsing a ticket from Word; students by group; idempotency (same student, same
ticket); append-only journal; locked file; malformed tickets; empty group.
