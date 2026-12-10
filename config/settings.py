"""Загрузчик конфигурации информационной системы VetCare."""

from dataclasses import dataclass
import os
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class AppConfig:
    """Неизменяемые настройки приложения."""

    app_name: str = os.getenv("VETCARE_APP_NAME", "VetCare")
    env: str = os.getenv("VETCARE_ENV", "development")
    host: str = os.getenv("VETCARE_HOST", "127.0.0.1")
    port: int = int(os.getenv("VETCARE_PORT", "8000"))
    db_path: Path = BASE_DIR / os.getenv("VETCARE_DB_PATH", "vetcare.db")
    slot_minutes: int = int(os.getenv("VETCARE_SLOT_MINUTES", "30"))
    work_start_hour: int = int(os.getenv("VETCARE_WORK_START_HOUR", "9"))
    work_end_hour: int = int(os.getenv("VETCARE_WORK_END_HOUR", "20"))
    pbkdf2_iterations: int = int(os.getenv("VETCARE_PBKDF2_ITERATIONS", "100000"))
    session_ttl_minutes: int = int(os.getenv("VETCARE_SESSION_TTL_MINUTES", "120"))
    log_file: Path = BASE_DIR / os.getenv("VETCARE_LOG_FILE", "application.log")
    log_level: str = os.getenv("VETCARE_LOG_LEVEL", "DEBUG")


def load_config() -> AppConfig:
    """Возвращает экземпляр конфигурации приложения."""
    return AppConfig()


DEFAULT_CONFIG = load_config()
