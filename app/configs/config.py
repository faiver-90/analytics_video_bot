from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    telegram_bot_token: str = Field(alias="TELEGRAM_BOT_TOKEN")
    database_url: str = Field(
        alias="DATABASE_URL",
        description="SQLAlchemy async URL, например: postgresql+asyncpg://user:pass@host:5432/dbname",
    )
    cerebras_api_key: str = Field(alias="CEREBRAS_API_KEY")
    cerebras_base_url: str = Field(
        default="https://api.cerebras.net/v1",
        alias="CEREBRAS_BASE_URL",
    )
    cerebras_model: str = Field(
        default="cerebras-GPT-model-13B-v0.2.3",
        alias="CEREBRAS_MODEL",
    )
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )


settings = Settings()
