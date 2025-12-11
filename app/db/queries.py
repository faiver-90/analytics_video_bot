from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from .build_sql import QuerySpec, build_sql


async def execute_query(spec: QuerySpec, session: AsyncSession) -> int:
    sql, params = build_sql(spec)
    stmt = text(sql)
    result = await session.execute(stmt, params)
    value = result.scalar()
    if value is None:
        return 0
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0
