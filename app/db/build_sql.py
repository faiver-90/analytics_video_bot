from __future__ import annotations

from datetime import datetime, timedelta

from app.schemas import Metric, Op, QuerySpec, Target
from app.utils import _prepare_filter_values


def _resolve_column(expr: str, base_alias: str) -> str:
    """
    Разрешаем поле с префиксом таблицы или без:
      - "creator_id" -> "<base_alias>.creator_id"
      - "videos.creator_id" -> "v.creator_id"
      - "video_snapshots.created_at" -> "s.created_at"

    В build_sql мы используем алиасы:
      v = videos
      s = video_snapshots
    """
    expr = expr.strip()
    if "." not in expr:
        return f"{base_alias}.{expr}"

    table, col = expr.split(".", 1)
    table = table.strip()
    col = col.strip()

    if table == "videos":
        return f"v.{col}"
    if table in ("video_snapshots", "snapshots"):
        return f"s.{col}"

    # неизвестный префикс — оставляем как есть (лучше бросить ошибку)
    raise ValueError(f"Unknown table prefix in field: {expr!r}")


def build_sql(spec: QuerySpec) -> tuple[str, dict]:
    params: dict[str, object] = {}
    where_clauses: list[str] = []

    # FROM + aliases
    if spec.target == Target.videos:
        from_sql = "videos v"
        base_alias = "v"

    elif spec.target == Target.snapshots:
        if spec.join_videos:
            from_sql = "video_snapshots s JOIN videos v ON v.id = s.video_id"
            base_alias = "s"
        else:
            from_sql = "video_snapshots s"
            base_alias = "s"
    else:
        raise ValueError(f"Unknown target: {spec.target}")

    # SELECT
    field_sql = _resolve_column(spec.field, base_alias)

    if spec.metric == Metric.count:
        select_expr = "COUNT(*)"
    elif spec.metric == Metric.sum:
        select_expr = f"COALESCE(SUM({field_sql}), 0)"
    elif spec.metric == Metric.count_distinct:
        select_expr = f"COUNT(DISTINCT {field_sql})"
    else:
        raise ValueError(f"Unknown metric: {spec.metric}")

    for idx, flt in enumerate(spec.filters):
        p1 = f"p{idx}_1"
        p2 = f"p{idx}_2"

        v1, v2 = _prepare_filter_values(flt)
        col_sql = _resolve_column(flt.field, base_alias)
        # Сравниваем created_at как timestamp без TZ (как в psql TIMESTAMP '...')
        if flt.field in ("created_at", "video_snapshots.created_at"):
            col_sql = f"({col_sql})::timestamp"
        if flt.op == Op.eq:
            where_clauses.append(f"{col_sql} = :{p1}")
            params[p1] = v1

        elif flt.op == Op.gt:
            where_clauses.append(f"{col_sql} > :{p1}")
            params[p1] = v1

        elif flt.op == Op.gte:
            where_clauses.append(f"{col_sql} >= :{p1}")
            params[p1] = v1

        elif flt.op == Op.lt:
            where_clauses.append(f"{col_sql} < :{p1}")
            params[p1] = v1

        elif flt.op == Op.lte:
            where_clauses.append(f"{col_sql} <= :{p1}")
            params[p1] = v1

        elif flt.op == Op.between:
            if v2 is None:
                raise ValueError("between requires value_to")

            # BETWEEN для datetime-полей:
            # - если оба времени 00:00:00 -> считаем как диапазон по дням включительно: [start, end+1day)
            # - иначе -> точное окно: [start, end)
            if isinstance(v1, datetime) and isinstance(v2, datetime):
                start = v1
                end = v2

                if start.time() == datetime.min.time() and end.time() == datetime.min.time():
                    end_exclusive = end + timedelta(days=1)
                else:
                    end_exclusive = end

                is_delta_sum_window = (
                    spec.target == Target.snapshots
                    and spec.metric == Metric.sum
                    and isinstance(spec.field, str)
                    and spec.field.startswith("delta_")
                    and flt.field in ("created_at", "video_snapshots.created_at")
                )

                if is_delta_sum_window:
                    # (start, end] — исключаем снапшот на границе start
                    where_clauses.append(f"{col_sql} > :{p1} AND {col_sql} <= :{p2}")
                    params[p1] = start
                    params[p2] = end_exclusive
                else:
                    # обычное окно: [start, end)
                    where_clauses.append(f"{col_sql} >= :{p1} AND {col_sql} < :{p2}")
                    params[p1] = start
                    params[p2] = end_exclusive
            else:
                # BETWEEN для чисел: [v1, v2] включительно
                where_clauses.append(f"{col_sql} >= :{p1} AND {col_sql} <= :{p2}")
                params[p1] = v1
                params[p2] = v2

        else:
            raise ValueError(f"Unsupported op: {flt.op}")

    where_sql = ""
    if where_clauses:
        where_sql = " WHERE " + " AND ".join(where_clauses)

    sql = f"SELECT {select_expr} FROM {from_sql}{where_sql};"
    return sql, params
