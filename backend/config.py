import os

class Settings:
    PROJECT_NAME: str = "CEREBRO MED UMARBEK"
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./cerebro_med.db")
    SQLITE_SYNC_URL: str = os.getenv("SQLITE_SYNC_URL", "sqlite:///./cerebro_med.db")
    TELEGRAM_BOT_TOKEN: str = os.getenv("TELEGRAM_BOT_TOKEN", "")
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))

settings = Settings()
