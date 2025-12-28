from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Pydantic Settingsの設定 .envファイルの環境変数を読み込む
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Giphy API設定
    GIPHY_API_KEY: str = Field(...)
    giphy_cache_ttl: int = Field(default=60 * 5)
    giphy_api_concurrency_limit: int = Field(default=3)

    # aiohttp 設定
    aiohttp_request_timeout: float = Field(default=10.0)

    # Redis設定
    REDIS_URL: str = Field(default="redis://localhost:6379")
