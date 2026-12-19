from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

ENV_FILE = Path(__file__).resolve().parent.parent / ".env"


class Settings(BaseSettings):
    database_url: str
    llm_provider: str = "groq"
    llm_model: str = ""
    groq_api_key: str = ""
    model_config = SettingsConfigDict(env_file=ENV_FILE)


settings = Settings()