"""Создать демонстрационные students.xlsx и tickets.docx в lab2/data.

Фамилии вымышленные. Билет 21 и «Билет двадцать два» намеренно испорчены,
чтобы показать пропуск некорректных билетов.
"""

from pathlib import Path

from docx import Document
from openpyxl import Workbook

GROUPS = {
    "TI-235": ["Popa Ion", "Rusu Ana", "Ceban Vlad", "Munteanu Eva", "Lungu Dan"],
    "TI-236": ["Moraru Olga", "Sirbu Nina", "Cojocaru Andrei", "Popa Ion"],
    "TI-237": ["Balan Maria", "Grosu Pavel", "Turcan Irina"],
    "TI-238": [],
}

QUESTIONS = [
    "Понятие информационной системы", "Классификация информационных систем",
    "Жизненный цикл информационной системы", "Каскадная модель жизненного цикла",
    "Спиральная модель жизненного цикла", "Гибкие методологии разработки",
    "Функциональные требования", "Нефункциональные требования",
    "Структура технического задания", "Анализ предметной области",
    "Методология IDEF0", "Контекстная диаграмма", "Декомпозиция функциональных блоков",
    "Методология IDEF3", "Диаграммы потоков данных", "Методология IDEF1X",
    "Сущности и атрибуты", "Виды связей между сущностями", "Нормализация данных",
    "Логическая и физическая модели данных", "Диаграмма вариантов использования",
    "Диаграмма классов", "Диаграмма последовательности", "Диаграмма состояний",
    "Архитектура клиент-сервер", "Трёхуровневая архитектура", "Паттерны проектирования",
    "Принципы SOLID", "Виды тестирования", "Unit-тестирование",
    "Структура декомпозиции работ", "Метод PERT", "Диаграмма Ганта",
    "Управление рисками проекта", "Оценка трудоёмкости", "Управление версиями",
    "Непрерывная интеграция", "Обеспечение информационной безопасности",
    "Сопровождение программного обеспечения", "Приёмка и ввод в эксплуатацию",
]


def main():
    folder = Path(__file__).parent / "data"
    folder.mkdir(exist_ok=True)

    book = Workbook()
    book.remove(book.active)
    for group, people in GROUPS.items():
        sheet = book.create_sheet(group)
        sheet.append(("Фамилия", "Имя"))
        for person in people:
            sheet.append(person.split())
    book.save(folder / "students.xlsx")

    document = Document()
    count = len(QUESTIONS)
    for number in range(1, 21):
        document.add_paragraph(f"Билет {number}")
        for place, shift in enumerate((0, 13, 26), start=1):
            question = QUESTIONS[(number - 1 + shift) % count]
            document.add_paragraph(f"{place}. {question}")
    for line in ("Билет 21", "1. Только один вопрос", "2. И ещё один",
                 "Билет двадцать два", "1. Первый", "2. Второй", "3. Третий"):
        document.add_paragraph(line)
    document.save(str(folder / "tickets.docx"))


if __name__ == "__main__":
    main()
