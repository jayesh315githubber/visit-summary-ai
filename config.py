from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # OpenAI
    openai_api_key: str
    openai_model: str = "gpt-4o-mini"

    # LangSmith — set these in .env to enable tracing
    langchain_tracing_v2: bool = True
    langchain_api_key: str = ""
    langchain_project: str = "visit-summary-ai"
    langchain_endpoint: str = "https://api.smith.langchain.com"

    # App
    max_retries: int = 3
    hide_pii_in_logs: bool = True
    max_transcript_chars: int = 50_000

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
