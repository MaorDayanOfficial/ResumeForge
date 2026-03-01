from pydantic_settings import BaseSettings
from typing import Optional
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


def _find_and_sanitize_env() -> str:
    """Find .env file and ensure it's valid UTF-8 ASCII."""
    for p in [Path("."), Path(".."), Path("../.."), Path(__file__).parent.parent.parent]:
        f = (p / ".env").resolve()
        if f.exists():
            try:
                raw = f.read_bytes()
                raw.decode("utf-8")  # test if valid
            except UnicodeDecodeError:
                # Fix non-UTF-8 bytes (e.g. em-dash from Windows)
                logger.warning(f"Fixing non-UTF-8 .env at {f}")
                text = raw.decode("utf-8", errors="replace")
                clean = "\n".join(
                    "".join(c if ord(c) < 128 else "" for c in line)
                    for line in text.splitlines()
                )
                f.write_text(clean + "\n", encoding="utf-8")
            return str(f)
    return ".env"


class Settings(BaseSettings):
    APP_NAME: str = "ResumeForge"
    APP_VERSION: str = "1.2.0"
    DEBUG: bool = False

    DATABASE_URL: str = "sqlite+aiosqlite:///./resumeforge.db"
    CORS_ORIGINS: str = "http://localhost:3000,http://127.0.0.1:3000"

    CLAUDE_API_KEY: Optional[str] = None
    GEMINI_API_KEY: Optional[str] = None
    AI_MAX_TOKENS: int = 4096

    UPLOAD_DIR: str = "./uploads"

    # Security
    MAX_UPLOAD_SIZE_MB: int = 10
    RATE_LIMIT_PER_MINUTE: int = 60

    class Config:
        env_file = _find_and_sanitize_env()
        case_sensitive = True
        extra = "ignore"


settings = Settings()
