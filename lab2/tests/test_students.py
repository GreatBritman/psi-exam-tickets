import pytest
from openpyxl import Workbook

from lab2.errors import SourceError
from lab2.students import Student, load_students


@pytest.fixture
def students_file(tmp_path):
    book = Workbook()
    book.active.title = "TI-235"
    for row in [("Фамилия", "Имя"), (" Popa ", "Ion"), (None, None), ("Rusu", "Ana"),
                ("Rusu", "Ana"), ("Ceban", None)]:
        book.active.append(row)
    book.create_sheet("TI-236").append(("Фамилия", "Имя"))
    book.create_sheet("TI-237")
    path = tmp_path / "students.xlsx"
    book.save(path)
    return path


def test_groups_are_sheet_names(students_file):
    assert list(load_students(students_file)) == ["TI-235", "TI-236", "TI-237"]


def test_students_of_group(students_file):
    assert load_students(students_file)["TI-235"] == [
        Student("TI-235", "Popa", "Ion"), Student("TI-235", "Rusu", "Ana")]


def test_label():
    assert Student("G", "Popa", "Ion").label == "Popa Ion"


def test_empty_group(students_file):
    groups = load_students(students_file)
    assert groups["TI-236"] == [] and groups["TI-237"] == []


def test_missing_and_broken_file(tmp_path):
    with pytest.raises(SourceError, match="Не найден"):
        load_students(tmp_path / "no.xlsx")
    bad = tmp_path / "bad.xlsx"
    bad.write_text("текст", encoding="utf-8")
    with pytest.raises(SourceError, match="не является"):
        load_students(bad)
