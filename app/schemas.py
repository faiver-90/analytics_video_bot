from enum import Enum

from pydantic import BaseModel, Field


class Target(str, Enum):
    videos = "videos"
    snapshots = "snapshots"


class Metric(str, Enum):
    count = "count"
    sum = "sum"
    count_distinct = "count_distinct"


class Op(str, Enum):
    eq = "eq"
    gt = "gt"
    gte = "gte"
    lt = "lt"
    lte = "lte"
    between = "between"


class Filter(BaseModel):
    """
    field может быть:
      - "creator_id"
      - "created_at"
      - "videos.creator_id"
      - "video_snapshots.created_at"
    """

    field: str
    op: Op
    value: int | str
    value_to: int | str | None = None


class QuerySpec(BaseModel):
    """
    join_videos:
      - False: обычный запрос к одной таблице
      - True: разрешаем JOIN video_snapshots -> videos (когда target=snapshots),
              чтобы фильтровать по videos.creator_id и т.п.
    """

    target: Target
    metric: Metric
    field: str
    filters: list[Filter] = Field(default_factory=list)

    join_videos: bool = False
