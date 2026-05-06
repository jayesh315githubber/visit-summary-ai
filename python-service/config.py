from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    openai_api_key: str
    openai_model: str = "gpt-4o-mini"

    langchain_tracing_v2: bool = True
    langchain_api_key: str = ""
    langchain_project: str = "visit-summary-ai"
    langchain_endpoint: str = "https://api.smith.langchain.com"

    max_retries: int = 3
    hide_pii_in_logs: bool = True
    max_transcript_chars: int = 50_000
    port: int = 8000


settings = Settings()
