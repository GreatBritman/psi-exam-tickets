class SourceError(Exception):
    """Входной файл не прочитан; текст можно показать пользователю."""


class ResultsError(Exception):
    """Журнал результатов недоступен; текст можно показать пользователю."""


class ResultsLocked(ResultsError):
    """Журнал занят другой программой, обычно Excel."""
