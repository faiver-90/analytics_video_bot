import json
from typing import Any

from pydantic import ValidationError

from app.configs.config import settings
from app.llm.examples import EXAMPLES
from app.llm.init_llm import _client
from app.llm.system_prompt import SYSTEM_PROMPT
from app.schemas import QuerySpec


def _build_messages(user_text: str) -> list[dict[str, Any]]:
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for ex in EXAMPLES:
        messages.append({"role": "user", "content": ex["user"]})
        messages.append(
            {"role": "assistant", "content": json.dumps(ex["json"], ensure_ascii=False)}
        )
    messages.append({"role": "user", "content": user_text})
    return messages


def interpret_query(user_text: str) -> QuerySpec:
    messages = _build_messages(user_text)

    completion = _client.chat.completions.create(
        model=settings.cerebras_model,
        messages=messages,
        response_format={"type": "json_object"},
        temperature=0.0,
    )

    content = completion.choices[0].message.content

    try:
        data = json.loads(content)
        spec = QuerySpec.model_validate(data)
        return spec
    except (json.JSONDecodeError, ValidationError):
        return QuerySpec(target="videos", metric="count", field="id", filters=[])
