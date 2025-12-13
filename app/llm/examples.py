EXAMPLES = [
    {
        "user": "Сколько всего видео есть в системе?",
        "json": {
            "target": "videos",
            "metric": "count",
            "field": "id",
            "filters": [],
            "join_videos": False,
        },
    },
    {
        "user": "Сколько видео набрало больше 100 000 просмотров за всё время?",
        "json": {
            "target": "videos",
            "metric": "count",
            "field": "id",
            "filters": [{"field": "views_count", "op": "gt", "value": 100000, "value_to": None}],
            "join_videos": False,
        },
    },
    {
        "user": "На сколько просмотров в сумме выросли все видео 28 ноября 2025?",
        "json": {
            "target": "snapshots",
            "metric": "sum",
            "field": "delta_views_count",
            "filters": [
                {
                    "field": "created_at",
                    "op": "between",
                    "value": "2025-11-28",
                    "value_to": "2025-11-28",
                }
            ],
            "join_videos": False,
        },
    },
    {
        "user": "Сколько разных видео получали новые просмотры 27 ноября 2025?",
        "json": {
            "target": "snapshots",
            "metric": "count_distinct",
            "field": "video_id",
            "filters": [
                {
                    "field": "created_at",
                    "op": "between",
                    "value": "2025-11-27",
                    "value_to": "2025-11-27",
                },
                {"field": "delta_views_count", "op": "gt", "value": 0, "value_to": None},
            ],
            "join_videos": False,
        },
    },
    {
        "user": "Сколько видео у креатора с id aca1061a9d324ecf8c3fa2bb32d7be63 получили больше 100000 просмотров 5 ноября 2025?",
        "json": {
            "target": "videos",
            "metric": "count",
            "field": "id",
            "filters": [
                {
                    "field": "creator_id",
                    "op": "eq",
                    "value": "aca1061a9d324ecf8c3fa2bb32d7be63",
                    "value_to": None,
                },
                {
                    "field": "video_created_at",
                    "op": "between",
                    "value": "2025-11-05",
                    "value_to": "2025-11-05",
                },
                {"field": "views_count", "op": "gt", "value": 100000, "value_to": None},
            ],
            "join_videos": False,
        },
    },
    {
        "user": "На сколько просмотров суммарно выросли все видео креатора с id cd87be38b50b4fdd8342bb3c383f3c7d в промежутке с 10:00 до 15:00 28 ноября 2025 года? Нужно сложить изменения просмотров между замерами, попадающими в этот интервал",
        "json": {
            "target": "snapshots",
            "metric": "sum",
            "field": "delta_views_count",
            "filters": [
                {
                    "field": "videos.creator_id",
                    "op": "eq",
                    "value": "cd87be38b50b4fdd8342bb3c383f3c7d",
                    "value_to": None,
                },
                {
                    "field": "created_at",
                    "op": "between",
                    "value": "2025-11-28 10:00",
                    "value_to": "2025-11-28 15:00",
                },
            ],
            "join_videos": True,
        },
    },
]
