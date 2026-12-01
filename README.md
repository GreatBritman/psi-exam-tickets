# Генератор экзаменационных билетов

Лабораторные работы по PSI (семинары), Британ Д., гр. TI-235.

| Папка | Работа | Ветка |
|---|---|---|
| `lab1/` | ЛР1, консольное приложение | `main` |
| `lab2/` | ЛР2, приложение с окнами | `lab2-ui-tickets` |

## Установка

Нужны Windows и Python 3.11+ (ESC перехватывается через `msvcrt`).

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

## ЛР1: консольное приложение

```powershell
.venv\Scripts\python -m lab1
```

Журнал `journal.xlsx` создаётся в текущей папке.
Другой путь: `.venv\Scripts\python -m lab1 --journal C:\путь\journal.xlsx`.

## ЛР2: приложение с окнами

```powershell
.venv\Scripts\python -m lab2
```

По умолчанию файлы `students.xlsx`, `tickets.docx`, `results.xlsx` и `app.log`
лежат в `lab2/data`. Другая папка: `--folder C:\путь`. Демонстрационные входные
файлы пересоздаёт `.venv\Scripts\python -m lab2.make_samples`.

Техническое задание для агента: [lab2/docs/PROMPT_EN.md](lab2/docs/PROMPT_EN.md).
Код написан с помощью Claude Code.

## Тесты

```powershell
.venv\Scripts\python -m pytest
```
