from pathlib import Path
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="FF_")
    data_dir: Path = Path("../data")
    sync_interval_hours: int = Field(6, ge=1, le=168)
    request_timeout: float = Field(30, ge=1, le=120)
    request_delay: float = Field(1, ge=0.25, le=60)
    max_download_bytes: int = Field(20_000_000, ge=1000, le=100_000_000)
    auto_sync: bool = True
    admin_token: str = ""
    static_dir: Path = Path("../frontend/dist")


settings = Settings()
