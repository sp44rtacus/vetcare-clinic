"""Загрузчик конфигурации информационной системы VetCare (с поддержкой .env)."""

import os
from dataclasses import dataclass
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def _parse_dotenv_file(env_path: Path) -> dict[str, str]:
    """Читает пары KEY=VALUE из локального .env файла без внешних библиотек."""
    parsed: dict[str, str] = {}
    if not env_path.is_file():
        return parsed
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        clean_key = key.strip()
        if clean_key.startswith("export "):
            clean_key = clean_key[len("export ") :].strip()
        clean_val = value.strip().strip('"').strip("'")
        if clean_key:
            parsed[clean_key] = clean_val
    return parsed


def _resolve_env(dotenv_values: dict[str, str], key: str, default: str) -> str:
    """Возвращает значение переменной с приоритетом системного окружения над .env."""
    if key in os.environ:
        return os.environ[key]
    return dotenv_values.get(key, default)


@dataclass(frozen=True)
class AppConfig:
    """Неизменяемые настройки приложения."""

    app_name: str = "VetCare"
    env: str = "development"
    host: str = "127.0.0.1"
    port: int = 8000
    db_path: Path = BASE_DIR / "vetcare.db"
    slot_minutes: int = 30
    work_start_hour: int = 9
    work_end_hour: int = 20
    pbkdf2_iterations: int = 100000
    session_ttl_minutes: int = 120
    log_file: Path = BASE_DIR / "application.log"
    log_level: str = "DEBUG"


def load_config(base_dir: Path | None = None) -> AppConfig:
    """Загружает конфигурацию из .env файлов и переменных окружения."""
    root = base_dir or BASE_DIR
    merged_dotenv: dict[str, str] = {}
    merged_dotenv.update(_parse_dotenv_file(root / "config" / ".env"))
    merged_dotenv.update(_parse_dotenv_file(root / ".env"))

    return AppConfig(
        app_name=_resolve_env(merged_dotenv, "VETCARE_APP_NAME", "VetCare"),
        env=_resolve_env(merged_dotenv, "VETCARE_ENV", "development"),
        host=_resolve_env(merged_dotenv, "VETCARE_HOST", "127.0.0.1"),
        port=int(
            os.environ.get("PORT") or _resolve_env(merged_dotenv, "VETCARE_PORT", "8000")
        ),
        db_path=root / _resolve_env(merged_dotenv, "VETCARE_DB_PATH", "vetcare.db"),
        slot_minutes=int(_resolve_env(merged_dotenv, "VETCARE_SLOT_MINUTES", "30")),
        work_start_hour=int(_resolve_env(merged_dotenv, "VETCARE_WORK_START_HOUR", "9")),
        work_end_hour=int(_resolve_env(merged_dotenv, "VETCARE_WORK_END_HOUR", "20")),
        pbkdf2_iterations=int(_resolve_env(merged_dotenv, "VETCARE_PBKDF2_ITERATIONS", "100000")),
        session_ttl_minutes=int(
            _resolve_env(merged_dotenv, "VETCARE_SESSION_TTL_MINUTES", "120")
        ),
        log_file=root / _resolve_env(merged_dotenv, "VETCARE_LOG_FILE", "application.log"),
        log_level=_resolve_env(merged_dotenv, "VETCARE_LOG_LEVEL", "DEBUG"),
    )


DEFAULT_CONFIG = load_config()
