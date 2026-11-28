from pathlib import Path

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import make_url

BASE_DIR = Path(__file__).resolve().parents[4]


class Settings(BaseSettings):
    DATABASE_URL: str
    DB_HOST: str | None = None

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @model_validator(mode="after")
    def apply_db_host_override(self) -> "Settings":
        if self.DB_HOST:
            url = make_url(self.DATABASE_URL).set(host=self.DB_HOST)
            self.DATABASE_URL = url.render_as_string(hide_password=False)
        return self


settings = Settings()
