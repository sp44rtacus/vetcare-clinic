"""Единая система логирования VetCare с фильтрацией конфиденциальных данных."""

import logging
from pathlib import Path
import re

from vetcare.domain.exceptions import StorageError


_KV_SECRET_PATTERN = re.compile(
    r"(?i)\b(password|passwd|pwd|token|secret|jwt|salt|password_hash|api_key)\b"
    r"\s*([=:])\s*(['\"]?)([^'\",\s;\]\)]+)\3"
)
_HEX_TOKEN_PATTERN = re.compile(r"\b[0-9a-fA-F]{32,}\b")


def sanitize_log_text(message: str) -> str:
    """Маскирует пароли, токены, соли и длинные хэши в строке журнала."""
    masked = _KV_SECRET_PATTERN.sub(r"\1\2\3***REDACTED***\3", message)
    return _HEX_TOKEN_PATTERN.sub("***REDACTED***", masked)


class SensitiveDataFilter(logging.Filter):
    """Фильтр логирования, предотвращающий утечку секретов в файл журнала."""

    def filter(self, record: logging.LogRecord) -> bool:
        """Очищает сформированное сообщение записи перед отправкой в обработчик."""
        record.msg = sanitize_log_text(record.getMessage())
        record.args = None
        return True


def close_logging() -> None:
    """Сбрасывает буферы и закрывает все файловые обработчики журнала."""
    root_logger = logging.getLogger("vetcare")
    for handler in list(root_logger.handlers):
        try:
            handler.flush()
            handler.close()
        except OSError:
            pass
        finally:
            root_logger.removeHandler(handler)


def setup_logging(
    log_file: Path | str = "application.log",
    level: str = "DEBUG",
) -> logging.Logger:
    """Настраивает корневой логгер vetcare с записью в файл и защитой секретов."""
    root_logger = logging.getLogger("vetcare")
    numeric_level = getattr(logging, level.upper(), logging.DEBUG)
    root_logger.setLevel(numeric_level)
    root_logger.propagate = False

    close_logging()

    log_path = Path(log_file)
    try:
        log_path.parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(log_path, encoding="utf-8")
    except OSError as err:
        raise StorageError(
            f"Не удалось открыть файл журнала: {log_path} ({err})",
            user_message="Временная ошибка доступа к журналу событий приложения.",
            details={"path": str(log_path), "os_error": str(err)},
        ) from err

    formatter = logging.Formatter(
        fmt="%(asctime)s %(levelname)s [%(name)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    file_handler.setLevel(numeric_level)
    file_handler.setFormatter(formatter)
    file_handler.addFilter(SensitiveDataFilter())
    root_logger.addHandler(file_handler)

    return root_logger


def get_logger(name: str) -> logging.Logger:
    """Возвращает именованный дочерний логгер в пространстве vetcare."""
    return logging.getLogger(name)
