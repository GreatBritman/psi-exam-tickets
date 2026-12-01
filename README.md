# Генератор экзаменационных билетов

Лабораторные работы по PSI (семинары), Британ Д., гр. TI-235.

| Папка | Работа | Ветка |
|---|---|---|
| `lab1/` | ЛР1, консольное приложение | `main` |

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

## Тесты

```powershell
.venv\Scripts\python -m pytest
```
