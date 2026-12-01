"""Назначение билета студенту."""

import random
from dataclasses import dataclass
from datetime import datetime

from .tickets import Ticket


@dataclass(frozen=True)
class Issue:
    ticket: Ticket
    repeat: bool


class TicketService:
    def __init__(self, tickets, journal, rng=random, clock=datetime.now):
        self.tickets = tickets
        self.journal = journal
        self._rng = rng
        self._clock = clock

    def issue(self, student):
        """Назначить билет и сразу записать его в журнал.

        Если запись не удалась, исключение уходит вызывающему коду и билет
        считается невыданным.
        """
        number = self.journal.first_ticket(student)
        repeat = number is not None
        if not repeat:
            number = self._rng.choice(sorted(self.tickets))
        # Билет могли удалить из tickets.docx после первой выдачи.
        ticket = self.tickets.get(number) or Ticket(number, ())
        self.journal.append(student, number, self._clock(), repeat)
        return Issue(ticket, repeat)
