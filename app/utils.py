from datetime import datetime

from app.schemas import Filter

_DATE_FORMATS = [
    "%Y-%m-%d",   # 2025-11-27
    "%d.%m.%Y",   # 27.11.2025
    "%d.%m.%y",   # 27.11.25
    "%d/%m/%Y",   # 27/11/2025
    "%d/%m/%y",   # 27/11/25
]
ID_FIELDS = {"id", "creator_id", "video_id"}
DATETIME_FIELDS = {"created_at", "video_created_at"}

def _parse_date(value: str | datetime | int) -> datetime:
    """Пытаемся распарсить строку в datetime по нескольким форматам."""
    if isinstance(value, datetime):
        return value
    if isinstance(value, str):
        v = value.strip()
        for fmt in _DATE_FORMATS:
            try:
                return datetime.strptime(v, fmt)
            except ValueError:
                continue
    raise ValueError(f"Unrecognized date format: {value!r}")


def _prepare_filter_values(flt: Filter) -> tuple[int | datetime | str, int | datetime | str | None]:
    """
    Приводим value / value_to к нужным типам.
    Для полей created_at / video_created_at строки → datetime.
    Для остальных полей возвращаем как есть.
    """
    v1 = flt.value
    v2 = flt.value_to

    # даты → datetime
    if flt.field in DATETIME_FIELDS:
        if v1 is not None:
            v1 = _parse_date(v1)
        if v2 is not None:
            v2 = _parse_date(v2)

    # id-поля в БД строковые (UUID) → приводим к str
    if flt.field in ID_FIELDS:
        if v1 is not None:
            v1 = str(v1)
        if v2 is not None:
            v2 = str(v2)

    return v1, v2