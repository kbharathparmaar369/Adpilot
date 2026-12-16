from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# adpilot/ (the project root) is three levels above this file's folder
ROOT_DIR = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    """Application settings, loaded from environment variables or the .env file."""

    app_name: str = "AdPilot"
    environment: str = "development"
    database_url: str
    cors_origins: str = "http://localhost:5173"
    secret_key: str
    access_token_expire_minutes: int = 60 * 24  # tokens last 24 hours

    model_config = SettingsConfigDict(env_file=ROOT_DIR / ".env", extra="ignore")

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",")]


settings = Settings()