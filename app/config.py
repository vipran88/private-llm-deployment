from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    # Ollama backend
    ollama_base_url: str = "http://ollama:11434"
    ollama_model: str = "qwen2.5:7b"
    ollama_request_timeout_seconds: float = 120.0

    # API auth
    api_key: str = "change-me"

    # App
    app_name: str = "private-llm-deployment"
    log_level: str = "INFO"


settings = Settings()
