from datetime import datetime, timedelta

from app.schemas import Metric, Op, QuerySpec, Target
from app.utils import _prepare_filter_values


def build_sql(spec: QuerySpec) -> tuple[str, dict]:
    # выбор таблицы
    if spec.target == Target.videos:
        table = "videos"
    elif spec.target == Target.snapshots:
        table = "video_snapshots"
    else:
        raise ValueError(f"Unknown target: {spec.target}")

    # SELECT-часть
    if spec.metric == Metric.count:
        select_expr = "COUNT(*)"
    elif spec.metric == Metric.sum:
        select_expr = f"COALESCE(SUM({spec.field}), 0)"
        # важно: для sum всегда есть значение, даже если строк нет
    elif spec.metric == Metric.count_distinct:
        select_expr = f"COUNT(DISTINCT {spec.field})"
    else:
        raise ValueError(f"Unknown metric: {spec.metric}")

    where_clauses: list[str] = []
    params: dict[str, object] = {}

    for idx, flt in enumerate(spec.filters):
        p1 = f"p{idx}_1"
        p2 = f"p{idx}_2"

        v1, v2 = _prepare_filter_values(flt)

        if flt.op == Op.eq:
            where_clauses.append(f"{flt.field} = :{p1}")
            params[p1] = v1

        elif flt.op == Op.gt:
            where_clauses.append(f"{flt.field} > :{p1}")
            params[p1] = v1

        elif flt.op == Op.gte:
            where_clauses.append(f"{flt.field} >= :{p1}")
            params[p1] = v1

        elif flt.op == Op.lt:
            where_clauses.append(f"{flt.field} < :{p1}")
            params[p1] = v1

        elif flt.op == Op.lte:
            where_clauses.append(f"{flt.field} <= :{p1}")
            params[p1] = v1

        elif flt.op == Op.between:
            if v2 is None:
                raise ValueError("between requires value_to")

            # если это диапазон по дате — делаем [start, end) по дням
            if flt.field in ("created_at", "video_created_at"):
                start = v1
                end = v2
                if not isinstance(start, datetime) or not isinstance(end, datetime):
                    raise ValueError("Date fields must be datetime for between")

                end_exclusive = end + timedelta(days=1)
                where_clauses.append(f"{flt.field} >= :{p1} AND {flt.field} < :{p2}")
                params[p1] = start
                params[p2] = end_exclusive
            else:
                # обычный between для чисел
                where_clauses.append(f"{flt.field} >= :{p1} AND {flt.field} <= :{p2}")
                params[p1] = v1
                params[p2] = v2

        else:
            raise ValueError(f"Unsupported op: {flt.op}")

    where_sql = ""
    if where_clauses:
        where_sql = " WHERE " + " AND ".join(where_clauses)

    sql = f"SELECT {select_expr} FROM {table}{where_sql};"
    return sql, params
