"""Окно генератора билетов."""

import argparse
import logging
from pathlib import Path
from tkinter import messagebox

import customtkinter as ctk

from .errors import ResultsError, ResultsLocked, SourceError
from .results import ResultsJournal
from .service import TicketService
from .students import load_students
from .tickets import load_tickets

GROUP_HINT = "Выберите группу"
STUDENT_HINT = "Выберите студента"
NO_STUDENTS = "В группе нет студентов"
ACTIVE_COLOR = ("#2f6fb2", "#1f6aa5")
DISABLED_COLOR = ("gray75", "gray30")

log = logging.getLogger(__name__)


class ResultWindow(ctk.CTkToplevel):
    """Модальное окно с билетом; закрывается по ESC."""

    def __init__(self, master, student, issue, on_close):
        super().__init__(master)
        self._on_close = on_close
        self.title("Экзаменационный билет")
        self.geometry("620x400")
        self.minsize(480, 320)
        self.transient(master)

        ctk.CTkLabel(self, text=f"Ваш билет № {issue.ticket.number}",
                     font=ctk.CTkFont(size=26, weight="bold")).pack(pady=(24, 4))
        note = f"{student.label}, группа {student.group}"
        if issue.repeat:
            note += " · повторная выдача"
        ctk.CTkLabel(self, text=note, text_color="gray").pack(pady=(0, 12))

        lines = [f"{i}. {q}" for i, q in enumerate(issue.ticket.questions, start=1)]
        text = "\n\n".join(lines) or "Этого билета больше нет в tickets.docx."
        box = ctk.CTkTextbox(self, wrap="word", font=ctk.CTkFont(size=15))
        box.insert("1.0", text)
        box.configure(state="disabled")
        box.pack(fill="both", expand=True, padx=24)
        ctk.CTkButton(self, text="Следующий студент (ESC)",
                      command=self.close).pack(pady=16)

        self.bind("<Escape>", lambda _event: self.close())
        self.protocol("WM_DELETE_WINDOW", self.close)
        self.after(100, self._take_focus)

    def close(self):
        self.destroy()
        self._on_close()

    def _take_focus(self):
        self.lift()
        self.grab_set()
        self.focus_force()


class App(ctk.CTk):
    def __init__(self, folder):
        super().__init__()
        self.folder = Path(folder)
        self.groups = {}
        self.service = None
        self.student = None
        self._by_label = {}

        self.title("Генератор экзаменационных билетов")
        self.geometry("480x400")
        self.resizable(False, False)

        ctk.CTkLabel(self, text="Генератор билетов",
                     font=ctk.CTkFont(size=22, weight="bold")).pack(pady=(22, 12))
        self.group_menu = self._menu("Группа", self._on_group)
        self.student_menu = self._menu("Студент", self._on_student)
        self.button = ctk.CTkButton(self, text="Сгенерировать билет", width=360, height=40,
                                    command=self.generate)
        self.button.pack(pady=(22, 6))
        self.status = ctk.CTkLabel(self, text="", wraplength=420, justify="left")
        self.status.pack(pady=(4, 2))
        ctk.CTkButton(self, text="Перечитать файлы", width=160, fg_color="transparent",
                      border_width=1, text_color=("gray10", "gray90"),
                      command=self.reload).pack(side="bottom", pady=12)
        self.reload()

    def _menu(self, caption, command):
        frame = ctk.CTkFrame(self, fg_color="transparent")
        frame.pack(pady=5)
        ctk.CTkLabel(frame, text=caption, width=70, anchor="w").pack(side="left")
        menu = ctk.CTkOptionMenu(frame, width=290, values=[], command=command,
                                 dynamic_resizing=False)
        menu.pack(side="left")
        return menu

    # --- данные -----------------------------------------------------------

    def reload(self):
        """Прочитать исходные файлы; ошибки показать, не падая."""
        problems = []
        try:
            self.groups = load_students(self.folder / "students.xlsx")
        except SourceError as error:
            self.groups = {}
            problems.append(str(error))
        try:
            tickets = load_tickets(self.folder / "tickets.docx")
            if not tickets:
                problems.append("В tickets.docx нет ни одного корректного билета.")
        except SourceError as error:
            tickets = {}
            problems.append(str(error))
        self.service = TicketService(tickets, ResultsJournal(self.folder / "results.xlsx"))
        if problems:
            for problem in problems:
                log.error(problem)
            self._say("\n".join(problems) + "\nДобавьте файл и нажмите «Перечитать файлы».",
                      error=True)
        else:
            self._say(f"Групп: {len(self.groups)}, билетов: {len(tickets)}")
        self._reset()

    def _reset(self):
        names = list(self.groups)
        self.group_menu.configure(values=names, state="normal" if names else "disabled")
        self.group_menu.set(GROUP_HINT)
        self._fill_students([], STUDENT_HINT)

    def _fill_students(self, students, hint):
        self.student = None
        self._by_label = {s.label: s for s in students}
        self.student_menu.configure(values=list(self._by_label),
                                    state="normal" if students else "disabled")
        self.student_menu.set(hint)
        self._refresh_button()

    def _refresh_button(self):
        ready = self.student is not None and bool(self.service.tickets)
        self.button.configure(state="normal" if ready else "disabled",
                              fg_color=ACTIVE_COLOR if ready else DISABLED_COLOR)

    def _say(self, text, error=False):
        color = ("#b42318", "#ff8a80") if error else ("gray30", "gray70")
        self.status.configure(text=text, text_color=color)

    # --- события ----------------------------------------------------------

    def _on_group(self, name):
        students = self.groups.get(name, [])
        self._fill_students(students, STUDENT_HINT if students else NO_STUDENTS)

    def _on_student(self, label):
        self.student = self._by_label.get(label)
        self._refresh_button()

    def generate(self):
        student = self.student
        if student is None:
            return
        issue = self._issue_with_retry(student)
        if issue is None:
            self._say("Билет не выдан: запись в журнал отменена.", error=True)
            return
        mark = " (повтор)" if issue.repeat else ""
        self._say(f"{student.label}: билет № {issue.ticket.number}{mark}")
        ResultWindow(self, student, issue, on_close=self._reset)

    def _issue_with_retry(self, student):
        while True:
            try:
                return self.service.issue(student)
            except ResultsError as error:
                log.error("%s", error)
                hint = ("Закройте файл в Excel и нажмите «Повторить»."
                        if isinstance(error, ResultsLocked)
                        else "Устраните причину и нажмите «Повторить».")
                if not messagebox.askretrycancel("Журнал недоступен", f"{error}\n{hint}",
                                                 parent=self):
                    return None


def main(argv=None):
    parser = argparse.ArgumentParser(description="Генератор билетов с окнами")
    parser.add_argument("--folder", default=str(Path(__file__).parent / "data"),
                        help="папка с students.xlsx, tickets.docx и results.xlsx")
    args = parser.parse_args(argv)
    folder = Path(args.folder)
    folder.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        handlers=[logging.FileHandler(folder / "app.log", encoding="utf-8"),
                  logging.StreamHandler()],
    )
    App(folder).mainloop()
    return 0
