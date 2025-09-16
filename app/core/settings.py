from pydantic import ConfigDict
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    model_config = ConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    DATABASE_URL: str
    PROJECT_NAME: str = "Chess AI Backend"
    SECRET_KEY: str | None = None
    PORT: int = 8000


settings = Settings()
