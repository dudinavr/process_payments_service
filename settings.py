from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Settings(BaseSettings):
    DATABASE_URI: str = Field(
        default="postgresql+asyncpg://postgres:postgres@db:5432/database"
    )
    API_KEY: str
    RABBIT_QUEUE_URL: str
    RABBIT_QUEUE_NAME: str

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
        env_nested_delimiter="__",
        case_sensitive=False,
        env_ignore_empty=True,
    )


settings = Settings()
