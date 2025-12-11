from cerebras.cloud.sdk import Cerebras

from app.configs.config import settings

_client = Cerebras(api_key=settings.cerebras_api_key)
