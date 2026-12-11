"""Тесты исправления ошибок BUG-001..BUG-004 и системы логирования (День 6)."""

from datetime import date, datetime, time, timedelta
from pathlib import Path

import pytest

from config.settings import AppConfig
from vetcare.app import VetCareApp
from vetcare.domain.entities import UserRole
from vetcare.domain.exceptions import (
    AuthenticationError,
    NotFoundError,
    ValidationError,
)
from vetcare.infrastructure.logger import get_logger, sanitize_log_text, setup_logging
from vetcare.main import main


def test_bug_001_whitespace_password_and_empty_phone_rejected(tmp_path: Path) -> None:
    """BUG-001: пробельный пароль и пустой телефон должны отклоняться ValidationError."""
    cfg = AppConfig(pbkdf2_iterations=10_000, log_file=tmp_path / "app.log")
    app = VetCareApp(config=cfg)
    with pytest.raises(ValidationError):
        app.register_owner("Тест Пробел", "space@mail.ru", "+79001112233", "      ")
    with pytest.raises(ValidationError):
        app.register_owner("Тест Телефон", "phone@mail.ru", "   ", "valid123")


def test_bug_002_nan_inf_bool_weight_and_interval_rejected(tmp_path: Path) -> None:
    """BUG-002: NaN, Inf и bool в весе питомца и интервале прививки отклоняются."""
    cfg = AppConfig(pbkdf2_iterations=10_000, log_file=tmp_path / "app.log")
    app = VetCareApp(config=cfg)
    app.register_owner("Анна", "anna@mail.ru", "+79001112233", "pass123")
    app.login("anna@mail.ru", "pass123")

    for bad_weight in (float("nan"), float("inf"), float("-inf"), True):
        with pytest.raises(ValidationError):
            app.add_pet("Барсик", "Кот", "Британец", date(2022, 1, 1), bad_weight)

    app.auth_service.register_user(
        "Врач", "vet@vet.ru", "+79001112244", "vet12345",
        role=UserRole.VET, actor_role=UserRole.ADMIN,
    )
    pet = app.add_pet("Барсик", "Кот", "Британец", date(2022, 1, 1), 4.5)
    app.login("vet@vet.ru", "vet12345")
    with pytest.raises(ValidationError):
        app.add_vaccination(pet.id, "Мультифел", "MF-1", date(2026, 9, 25), interval_days=True)


def test_bug_003_off_hours_and_non_grid_slots_rejected(tmp_path: Path) -> None:
    """BUG-003: запись вне рабочего графика и некратные минуты отклоняются ValidationError."""
    cfg = AppConfig(pbkdf2_iterations=10_000, log_file=tmp_path / "app.log")
    app = VetCareApp(config=cfg)
    vet = app.auth_service.register_user(
        "Врач", "vet@vet.ru", "+79001112244", "vet12345",
        role=UserRole.VET, actor_role=UserRole.ADMIN,
    )
    app.register_owner("Иван", "ivan@mail.ru", "+79001112255", "pass123")
    app.login("ivan@mail.ru", "pass123")
    pet = app.add_pet("Рекс", "Собака", "Овчарка", date(2021, 5, 5), 20.0)

    future_day = date.today() + timedelta(days=5)
    for bad_dt in (
        datetime.combine(future_day, time(3, 17)),
        datetime.combine(future_day, time(20, 0)),
        datetime.combine(future_day, time(14, 15)),
    ):
        with pytest.raises(ValidationError):
            app.book_appointment(pet.id, vet.id, "srv_primary", bad_dt)


def test_bug_004_ghost_owner_rejected_and_cli_resilience(tmp_path: Path, monkeypatch) -> None:
    """BUG-004: несуществующий owner_id отклоняется, а CLI не падает на невалидном вводе."""
    cfg = AppConfig(pbkdf2_iterations=10_000, log_file=tmp_path / "app.log")
    app = VetCareApp(config=cfg)
    app.auth_service.register_user(
        "Админ", "admin@vet.ru", "+79001112200", "admin123",
        role=UserRole.ADMIN, actor_role=UserRole.ADMIN,
    )
    app.login("admin@vet.ru", "admin123")
    with pytest.raises(NotFoundError):
        app.add_pet("Призрак", "Кот", "Нет", date(2023, 1, 1), 3.0, owner_id="ghost_owner_999")

    # Имитируем неизвестную команду и некорректный ввод веса в CLI, затем выход
    inputs = iter(["99", "4", "Бобик", "Собака", "nan", "0"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))
    assert main(["--interactive"]) == 0


def test_logging_levels_and_file_persistence(tmp_path: Path) -> None:
    """BUG-005: проверяет запись уровней DEBUG, INFO, WARNING, ERROR, CRITICAL в файл."""
    log_path = tmp_path / "application.log"
    setup_logging(log_file=log_path, level="DEBUG")
    test_log = get_logger("vetcare.test")
    test_log.debug("Debug trace")
    test_log.info("Application started")
    test_log.warning("Invalid input data")
    test_log.error("Operation failed")
    test_log.critical("Fatal system failure")

    content = log_path.read_text(encoding="utf-8")
    for level in ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"):
        assert level in content


def test_sensitive_data_never_logged_in_application_log(tmp_path: Path) -> None:
    """Проверяет отсутствие сырых паролей и токенов сессии в журнале application.log."""
    log_path = tmp_path / "application.log"
    cfg = AppConfig(pbkdf2_iterations=10_000, log_file=log_path)
    app = VetCareApp(config=cfg)
    raw_password = "SuperSecretVetPassword999!"
    app.register_owner("Тест Секрет", "sec@mail.ru", "+79009998877", raw_password)
    session = app.login("sec@mail.ru", raw_password)
    with pytest.raises(AuthenticationError):
        app.login("sec@mail.ru", "WrongPassAttempt888")

    content = log_path.read_text(encoding="utf-8")
    assert raw_password not in content
    assert "WrongPassAttempt888" not in content
    assert session.token not in content


def test_sanitize_log_text_helper() -> None:
    """Проверяет маскировку паролей, токенов и длинных hex-строк фильтром."""
    raw = "auth failed password=MyPass123 token: abcdef1234567890abcdef1234567890ab"
    masked = sanitize_log_text(raw)
    assert "MyPass123" not in masked
    assert "abcdef1234567890" not in masked
    assert "***REDACTED***" in masked
