"""Application configuration loaded from environment variables."""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file from the backend directory
_env_path = Path(__file__).parent / ".env"
load_dotenv(_env_path)


class Settings:
    """Application settings sourced from environment variables."""

    def __init__(self):
        self.GOOGLE_API_KEY: str = os.getenv("GOOGLE_API_KEY", "")
        self.TAVILY_API_KEY: str = os.getenv("TAVILY_API_KEY", "")
        self.GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")

        # Database path for SQLite checkpointer
        self.DB_DIR = Path(__file__).parent / "db"
        self.DB_DIR.mkdir(exist_ok=True)
        self.DB_PATH = str(self.DB_DIR / "research.db")

    def validate(self) -> list[str]:
        """Return a list of missing required config keys."""
        missing = []
        if not self.GOOGLE_API_KEY:
            missing.append("GOOGLE_API_KEY")
        if not self.TAVILY_API_KEY:
            missing.append("TAVILY_API_KEY")
        return missing


settings = Settings()
