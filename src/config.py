from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Application
    APP_ENV: str = "development"
    APP_NAME: str = "Global FX Intelligence & Crash Monitor"
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    SECRET_KEY: str = "dev-secret-key-fx-intelligence-2026"

    # Database
    DATABASE_URL: str = "sqlite+aiosqlite:///./data/global_fx.db"

    # Scheduler Intervals (minutes)
    OFFICIAL_COLLECT_INTERVAL_MINUTES: int = 15
    PARALLEL_COLLECT_INTERVAL_MINUTES: int = 5
    CRASH_DETECTION_INTERVAL_MINUTES: int = 5
    GITHUB_SCOUT_INTERVAL_HOURS: int = 12

    # Telegram
    TELEGRAM_BOT_TOKEN: str = ""
    TELEGRAM_DEFAULT_CHAT_ID: str = ""
    TELEGRAM_ALERT_COOLDOWN_MINUTES: int = 60
    TELEGRAM_MIN_ALERT_LEVEL: int = 2

    # External APIs
    EXCHANGERATE_API_KEY: str = ""
    OPEN_EXCHANGE_RATES_APP_ID: str = ""
    GITHUB_TOKEN: str = ""
    GEMINI_API_KEY: str = ""

    # Crash Detection Thresholds (Percentage)
    CRASH_1H_THRESHOLD: float = 1.0
    CRASH_3H_THRESHOLD: float = 2.0
    CRASH_6H_THRESHOLD: float = 3.0
    CRASH_24H_THRESHOLD: float = 5.0
    CRASH_7D_THRESHOLD: float = 10.0
    CRASH_30D_THRESHOLD: float = 15.0

    # Spread Detection Thresholds
    SPREAD_ALERT_THRESHOLDS: str = "5.0,10.0,20.0,50.0"
    SPREAD_ACCELERATION_24H_THRESHOLD: float = 5.0

    @property
    def spread_thresholds_list(self) -> List[float]:
        try:
            return [float(x.strip()) for x in self.SPREAD_ALERT_THRESHOLDS.split(",") if x.strip()]
        except Exception:
            return [5.0, 10.0, 20.0, 50.0]


settings = Settings()
