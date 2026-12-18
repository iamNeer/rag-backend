from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    # LLM (local Ollama by default; any OpenAI-compatible server works)
    LLM_BASE_URL: str = "http://localhost:11434/v1"
    LLM_MODEL: str = "llama3.2:1b"
    LLM_API_KEY: str = "ollama"

    # Qdrant: if QDRANT_URL is empty, a local folder is used (no server needed)
    QDRANT_URL: str = ""
    QDRANT_API_KEY: str | None = None
    QDRANT_PATH: str = "./qdrant_data"
    QDRANT_COLLECTION: str = "documents"

    REDIS_URL: str = "redis://localhost:6379/0"

    DATABASE_URL: str = "sqlite:///./app.db"

    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()