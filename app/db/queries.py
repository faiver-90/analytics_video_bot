import logging

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.build_sql import build_sql
from app.schemas import QuerySpec

logger = logging.getLogger(__name__)


async def execute_query(spec: QuerySpec, session: AsyncSession) -> int:
    sql, params = build_sql(spec)

    logger.info("SQL: %s", sql)
    logger.info("PARAMS: %r", params)
    logger.info("PARAM_TYPES: %r", {k: type(v).__name__ for k, v in params.items()})

    result = await session.execute(text(sql), params)
    value = result.scalar()
    return int(value or 0)
