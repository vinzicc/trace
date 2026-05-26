from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    supabase_url: str = Field(default="", alias="SUPABASE_URL")
    supabase_service_role_key: str = Field(default="", alias="SUPABASE_SERVICE_ROLE_KEY")
    gemini_api_key: str = Field(default="", alias="GEMINI_API_KEY")
    groq_api_key: str = Field(default="", alias="GROQ_API_KEY")
    ai_provider: Literal["gemini", "groq"] = Field(default="gemini", alias="AI_PROVIDER")
    gemini_model: str = Field(default="gemini-2.5-flash", alias="GEMINI_MODEL")
    groq_model: str = Field(default="llama-3.1-8b-instant", alias="GROQ_MODEL")
    max_search_results: int = Field(default=50, alias="MAX_SEARCH_RESULTS")
    crawl_concurrency: int = Field(default=3, alias="CRAWL_CONCURRENCY")
    request_timeout_seconds: int = Field(default=10, alias="REQUEST_TIMEOUT_SECONDS")
    default_min_score: int = Field(default=70, alias="DEFAULT_MIN_SCORE")
    app_base_url: str = Field(default="http://localhost:8000", alias="APP_BASE_URL")

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def supabase_configured(self) -> bool:
        return bool(self.supabase_url and self.supabase_service_role_key)


@lru_cache
def get_settings() -> Settings:
    return Settings()
