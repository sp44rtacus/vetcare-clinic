"""Тесты иерархии исключений, валидации и 8 сценариев устойчивости (День 7)."""

from datetime import date, datetime, timedelta
from pathlib import Path

import pytest

from config.settings import AppConfig
from vetcare.app import VetCareApp
from vetcare.domain.entities import UserRole
from vetcare.domain.exceptions import (
    BusinessRuleError,
    DuplicateError,
    InvalidStatusTransitionError,
    NotFoundError,
    PermissionDeniedError,
    SlotConflictError,
    StorageError,
    ValidationError,
    VetCareError,
)
from vetcare.domain.validators import validate_email_address, validate_phone_number
from vetcare.infrastructure.logger import setup_logging
from vetcare.main import main


def _make_app(tmp_path: Path) -> tuple[VetCareApp, object]:
    cfg = AppConfig(pbkdf2_iterations=10_000, log_file=tmp_path / "application.log")
    app = VetCareApp(config=cfg)
    app.auth_service.register_user(
        "Админ Клиники", "admin@vet.ru", "+79001110001", "admin123",
        role=UserRole.ADMIN, actor_role=UserRole.ADMIN,
    )
    app.login("admin@vet.ru", "admin123")
    vet = app.register_staff("Врач Смирнов", "vet@vet.ru", "+79001110002", "vet12345", UserRole.VET)
    app.logout()
    return app, vet


def test_exception_hierarchy_and_safe_user_messages() -> None:
    """Проверяет наследование классов исключений, error_code и user_message."""
    assert issubclass(ValidationError, VetCareError)
    assert issubclass(DuplicateError, BusinessRuleError)
    assert issubclass(SlotConflictError, BusinessRuleError)
    assert issubclass(InvalidStatusTransitionError, BusinessRuleError)
    assert issubclass(StorageError, VetCareError)

    err = StorageError("Failed open C:\\secret\\path.log", details={"path": "C:\\secret\\path.log"})
    assert err.error_code == "STORAGE_ERROR"
    assert "secret" not in err.user_message


def test_scenario_1_empty_data_rejection(tmp_path: Path) -> None:
    """Сценарий 1: передача пустых строк и None отклоняется ValidationError."""
    app, _ = _make_app(tmp_path)
    with pytest.raises(ValidationError) as exc_info:
        app.register_owner("   ", "user@mail.ru", "+79001112233", "pass123")
    assert exc_info.value.error_code == "VALIDATION_ERROR"

    app.register_owner("Иван Петров", "ivan@mail.ru", "+79001112233", "pass123")
    app.login("ivan@mail.ru", "pass123")
    with pytest.raises(ValidationError):
        app.add_pet("", "Кот", "Британец", date(2022, 1, 1), 4.0)


def test_scenario_2_wrong_type_rejection(tmp_path: Path) -> None:
    """Сценарий 2: передача неверного типа (int вместо строки, bool вместо веса)."""
    app, _ = _make_app(tmp_path)
    app.register_owner("Анна", "anna@mail.ru", "+79001112244", "pass123")
    app.login("anna@mail.ru", "pass123")

    with pytest.raises(ValidationError):
        app.add_pet(12345, "Кот", "Британец", date(2022, 1, 1), 4.0)  # type: ignore[arg-type]
    with pytest.raises(ValidationError):
        app.add_pet("Мурка", "Кошка", "Сиамская", date(2022, 1, 1), True)  # type: ignore[arg-type]


def test_scenario_3_out_of_bounds_values(tmp_path: Path) -> None:
    """Сценарий 3: выход длины строк и числовых значений за пределы диапазона."""
    app, _ = _make_app(tmp_path)
    with pytest.raises(ValidationError):
        app.register_owner("А" * 101, "long@mail.ru", "+79001112255", "pass123")
    with pytest.raises(ValidationError):
        app.register_owner("Норм Имя", "pwd@mail.ru", "+79001112256", "x" * 129)

    app.register_owner("Павел", "pavel@mail.ru", "+79001112257", "pass123")
    app.login("pavel@mail.ru", "pass123")
    with pytest.raises(ValidationError):
        app.add_pet("Слон", "Собака", "Дог", date(2020, 1, 1), 250.0)


def test_scenario_4_invalid_format_rejection() -> None:
    """Сценарий 4: некорректный формат email и номера телефона."""
    for bad_email in ("not-an-email", "a@b", "user@.ru"):
        with pytest.raises(ValidationError):
            validate_email_address(bad_email)
    for bad_phone in ("123", "abcdefg", "+7(900)123-45-67-890123"):
        with pytest.raises(ValidationError):
            validate_phone_number(bad_phone)


def test_scenario_5_not_found_error(tmp_path: Path) -> None:
    """Сценарий 5: обращение к несуществующей карте питомца или записи."""
    app, _ = _make_app(tmp_path)
    app.register_owner("Ольга", "olga@mail.ru", "+79001112266", "pass123")
    app.login("olga@mail.ru", "pass123")

    with pytest.raises(NotFoundError) as exc_info:
        app.get_pet_history("pet_nonexistent")
    assert exc_info.value.error_code == "NOT_FOUND"

    app.login("admin@vet.ru", "admin123")
    with pytest.raises(NotFoundError):
        app.confirm_appointment("apt_nonexistent")


def test_scenario_6_permission_denied_and_business_conflicts(tmp_path: Path) -> None:
    """Сценарий 6: отказ по RBAC и нарушение бизнес-правил."""
    app, vet = _make_app(tmp_path)
    app.register_owner("Клиент 1", "c1@mail.ru", "+79001112277", "pass123")
    app.login("c1@mail.ru", "pass123")
    pet = app.add_pet("Барсик", "Кот", "Дворовый", date(2022, 3, 1), 4.0)

    # Владелец не может подтверждать записи (RBAC)
    future_slot = datetime.combine(date.today() + timedelta(days=5), datetime.min.time())
    appt = app.book_appointment(pet.id, vet.id, "srv_primary", future_slot.replace(hour=10))
    with pytest.raises(PermissionDeniedError):
        app.confirm_appointment(appt.id)

    # Повторный email -> BusinessRuleError (DuplicateError)
    with pytest.raises(BusinessRuleError):
        app.register_owner("Клиент Дубль", "c1@mail.ru", "+79001112288", "pass123")


def test_scenario_7_storage_access_error_handling(tmp_path: Path) -> None:
    """Сценарий 7: ошибка открытия файла журнала (путь на каталог) оборачивается в StorageError."""
    bad_path = tmp_path / "existing_dir"
    bad_path.mkdir()
    with pytest.raises(StorageError) as exc_info:
        setup_logging(log_file=bad_path, level="DEBUG")
    assert exc_info.value.error_code == "STORAGE_ERROR"
    assert str(bad_path) not in exc_info.value.user_message


def test_scenario_8_artificial_critical_error_and_finally_cleanup(
    tmp_path: Path, monkeypatch, capsys
) -> None:
    """Сценарий 8: критический сбой в main() логируется и освобождает ресурсы."""
    log_path = tmp_path / "critical.log"
    setup_logging(log_file=log_path, level="DEBUG")

    def boom() -> None:
        raise RuntimeError("INTERNAL_DB_SECRET_DSN=postgres://admin:pwd@host/db")

    monkeypatch.setattr("vetcare.main.run_e2e_integration_demo", boom)
    exit_code = main(["--demo"])

    captured = capsys.readouterr()
    assert exit_code == 1
    assert "INTERNAL_DB_SECRET_DSN" not in captured.out
    assert "КРИТИЧЕСКАЯ ОШИБКА" in captured.out

    log_content = log_path.read_text(encoding="utf-8")
    assert "CRITICAL" in log_content
    assert "RuntimeError" in log_content
