from __future__ import annotations

from datetime import datetime

from app.schemas import Filter

# Поддерживаем даты и datetime (с временем)
_DATE_FORMATS = [
    "%Y-%m-%d",  # 2025-11-27
    "%Y-%m-%d %H:%M",  # 2025-11-27 10:00
    "%Y-%m-%d %H:%M:%S",  # 2025-11-27 10:00:00
    "%d.%m.%Y",  # 27.11.2025
    "%d.%m.%Y %H:%M",  # 27.11.2025 10:00
    "%d.%m.%Y %H:%M:%S",  # 27.11.2025 10:00:00
    "%d.%m.%y",  # 27.11.25
    "%d/%m/%Y",  # 27/11/2025
    "%d/%m/%Y %H:%M",  # 27/11/2025 10:00
    "%d/%m/%Y %H:%M:%S",  # 27/11/2025 10:00:00
    "%d/%m/%y",  # 27/11/25
]

# id-поля в БД строковые (UUID)
ID_FIELDS = {
    "id",
    "creator_id",
    "video_id",
    "videos.creator_id",
    "videos.id",
    "video_snapshots.id",
    "video_snapshots.video_id",
}

# datetime-поля
DATETIME_FIELDS = {
    "created_at",
    "video_created_at",
    "videos.created_at",
    "videos.updated_at",
    "videos.video_created_at",
    "video_snapshots.created_at",
    "video_snapshots.updated_at",
}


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
    raise ValueError(f"Unrecognized date/datetime format: {value!r}")


def _prepare_filter_values(
    flt: Filter,
) -> tuple[int | datetime | str, int | datetime | str | None]:
    """
    Приводим value / value_to к нужным типам:
    - для DATETIME_FIELDS: строки -> datetime
    - для ID_FIELDS: приводим к str
    """
    v1 = flt.value
    v2 = flt.value_to

    # datetime
    if flt.field in DATETIME_FIELDS:
        if v1 is not None:
            v1 = _parse_date(v1)
        if v2 is not None:
            v2 = _parse_date(v2)

    # ids -> str
    if flt.field in ID_FIELDS:
        if v1 is not None:
            v1 = str(v1)
        if v2 is not None:
            v2 = str(v2)

    return v1, v2
