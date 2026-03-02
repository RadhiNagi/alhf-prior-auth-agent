"""
Application configuration.
Reads settings from environment variables (set in docker-compose.yml).
"""
import os


class Settings:
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    CHROMA_HOST: str = os.getenv("CHROMA_HOST", "chromadb")
    CHROMA_PORT: int = int(os.getenv("CHROMA_PORT", "8000"))
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql://alhf:alhf_pass@postgres:5432/alhf_db"
    )


settings = Settings()