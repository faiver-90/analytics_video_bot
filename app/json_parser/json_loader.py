import argparse
import asyncio
import json
from datetime import datetime
from typing import Any

from sqlalchemy import text

from app.db import get_session


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Загрузка JSON с видео и снапшотами в БД"
    )
    parser.add_argument(
        "--json-path",
        required=True,
        help="Путь к JSON-файлу",
    )
    return parser.parse_args()


def _parse_dt(value: str | None) -> datetime | None:
    """Парсим ISO-дату с таймзоной/без. Для формата 2025-11-26T11:00:09.053200+00:00
    стандартный datetime.fromisoformat подходит.
    """
    if value is None:
        return None
    return datetime.fromisoformat(value)


def _extract_videos_root(data: Any) -> list[dict[str, Any]]:
    """Поддерживаем оба варианта:
    1) {"videos": [ ... ]}
    2) [ ... ] (сразу массив видео)
    """
    if isinstance(data, dict) and "videos" in data:
        videos = data["videos"]
    else:
        videos = data

    if not isinstance(videos, list):
        raise ValueError("Ожидается массив videos либо в корне, либо в ключе 'videos'")

    return videos


async def load_data(json_path: str) -> None:
    # 1. Читаем JSON
    with open(json_path, encoding="utf-8") as f:
        raw = json.load(f)

    videos = _extract_videos_root(raw)

    # 2. Готовим SQL-шаблоны
    video_sql = text(
        """
        INSERT INTO videos (
            id,
            creator_id,
            video_created_at,
            views_count,
            likes_count,
            comments_count,
            reports_count,
            created_at,
            updated_at
        )
        VALUES (
            :id,
            :creator_id,
            :video_created_at,
            :views_count,
            :likes_count,
            :comments_count,
            :reports_count,
            :created_at,
            :updated_at
        )
        ON CONFLICT (id) DO NOTHING
        """
    )

    snapshot_sql = text(
        """
        INSERT INTO video_snapshots (
            id,
            video_id,
            views_count,
            likes_count,
            comments_count,
            reports_count,
            delta_views_count,
            delta_likes_count,
            delta_comments_count,
            delta_reports_count,
            created_at,
            updated_at
        )
        VALUES (
            :id,
            :video_id,
            :views_count,
            :likes_count,
            :comments_count,
            :reports_count,
            :delta_views_count,
            :delta_likes_count,
            :delta_comments_count,
            :delta_reports_count,
            :created_at,
            :updated_at
        )
        ON CONFLICT (id) DO NOTHING
        """
    )

    # 3. Пишем в БД
    async with get_session() as session:
        for video in videos:
            # защита от кривых данных
            if not isinstance(video, dict):
                continue

            video_id = video["id"]  # здесь может быть UUID-строка — ок

            snapshots = (
                video.get("snapshots")
                or video.get("video_snapshots")
                or []
            )

            video_params: dict[str, Any] = {
                "id": video_id,
                "creator_id": video.get("creator_id"),
                "video_created_at": _parse_dt(video.get("video_created_at")),
                "views_count": video.get("views_count", 0),
                "likes_count": video.get("likes_count", 0),
                "comments_count": video.get("comments_count", 0),
                "reports_count": video.get("reports_count", 0),
                "created_at": _parse_dt(video.get("created_at")) or datetime.utcnow(),
                "updated_at": _parse_dt(video.get("updated_at")) or datetime.utcnow(),
            }

            await session.execute(video_sql, video_params)

            # снапшоты
            for snap in snapshots:
                if not isinstance(snap, dict):
                    continue

                snapshot_id = snap["id"]
                # если в снапшоте нет video_id, подставляем id видео
                snapshot_video_id = snap.get("video_id", video_id)

                snap_params: dict[str, Any] = {
                    "id": snapshot_id,
                    "video_id": snapshot_video_id,
                    "views_count": snap.get("views_count", 0),
                    "likes_count": snap.get("likes_count", 0),
                    "comments_count": snap.get("comments_count", 0),
                    "reports_count": snap.get("reports_count", 0),
                    "delta_views_count": snap.get("delta_views_count", 0),
                    "delta_likes_count": snap.get("delta_likes_count", 0),
                    "delta_comments_count": snap.get("delta_comments_count", 0),
                    "delta_reports_count": snap.get("delta_reports_count", 0),
                    "created_at": _parse_dt(snap.get("created_at")),
                    "updated_at": _parse_dt(snap.get("updated_at")) or datetime.utcnow(),
                }

                await session.execute(snapshot_sql, snap_params)

        await session.commit()


def main() -> None:
    args = parse_args()
    asyncio.run(load_data(args.json_path))


if __name__ == "__main__":
    main()
