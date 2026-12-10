"""Регрессионные автотесты на исправления дефектов Дня 9 (ручное тестирование)."""

import builtins
from datetime import date, datetime

import pytest

from vetcare.app import VetCareApp
from vetcare.domain.entities import UserRole
from vetcare.domain.exceptions import PermissionDeniedError, ValidationError
from vetcare.main import _execute_cli_action, _parse_weight_input


def _make_clinic() -> tuple[VetCareApp, object, object]:
    """Инициализирует клинику со стартовыми админом, врачом и владельцем."""
    app = VetCareApp()
    app.auth_service.register_user(
        "Смирнова Анна Петровна",
        "admin@vetcare.ru",
        "+79990000001",
        "admin123",
        role=UserRole.ADMIN,
        actor_role=UserRole.ADMIN,
    )
    app.login("admin@vetcare.ru", "admin123")
    vet = app.register_staff(
        "Соколов Игорь Дмитриевич",
        "vet@vetcare.ru",
        "+79990000002",
        "vetpass1",
        UserRole.VET,
    )
    owner = app.register_owner(
        "Ундун Сергей",
        "undun@mail.ru",
        "+79991112233",
        "owner123",
    )
    app.logout()
    return app, vet, owner


def test_bug_001_datetime_and_unrealistic_birth_date_rejected() -> None:
    """Проверяет BUG-001: datetime вместо date и дата старше 50 лет вызывают ValidationError."""
    app, _, _ = _make_clinic()
    app.login("undun@mail.ru", "owner123")

    with pytest.raises(ValidationError):
        app.add_pet("Рекс", "Собака", "Овчарка", datetime(2022, 1, 1, 12, 0), 12.0)  # type: ignore[arg-type]

    with pytest.raises(ValidationError):
        app.add_pet("Долгожитель", "Кот", "Метис", date(1800, 1, 1), 4.0)


def test_bug_002_staff_cannot_create_pet_on_themselves() -> None:
    """Проверяет BUG-002: VET и ADMIN без owner_id (OWNER) не могут создать карту на себя."""
    app, _, _ = _make_clinic()

    app.login("vet@vetcare.ru", "vetpass1")
    with pytest.raises(PermissionDeniedError):
        app.add_pet("КартаВрача", "Кот", "Сфинкс", date(2022, 5, 5), 3.2)

    app.login("admin@vetcare.ru", "admin123")
    with pytest.raises(ValidationError):
        app.add_pet("КартаАдмина", "Собака", "Мопс", date(2022, 5, 5), 5.0)


def test_bug_003_vaccination_before_birth_date_and_datetime_rejected() -> None:
    """Проверяет BUG-003: вакцинация до даты рождения или с datetime отклоняется ValidationError."""
    app, _, _ = _make_clinic()
    app.login("undun@mail.ru", "owner123")
    pet = app.add_pet("Барсик", "Кот", "Британец", date(2024, 5, 10), 4.4)

    app.login("vet@vetcare.ru", "vetpass1")
    with pytest.raises(ValidationError):
        app.add_vaccination(pet.id, "Мультифел-4", "MF-01", date(2020, 1, 1))

    with pytest.raises(ValidationError):
        app.add_vaccination(pet.id, "Мультифел-4", "MF-01", datetime(2025, 5, 10, 9, 0))  # type: ignore[arg-type]


def test_bug_004_cli_comma_weight_and_sequential_bookings(monkeypatch, capsys) -> None:
    """Проверяет BUG-004: вес с запятой 4,5 и две последовательные записи на приём в CLI."""
    assert _parse_weight_input(" 4,5 ") == 4.5

    app, _, _ = _make_clinic()

    # Гость сразу получает отказ на пункте 5 без ввода полей
    _execute_cli_action("5", app)
    guest_out = capsys.readouterr().out
    assert "PERMISSION_DENIED" in guest_out

    app.login("undun@mail.ru", "owner123")
    pet1 = app.add_pet("Барсик", "Кот", "Британец", date(2022, 5, 10), 4.4)
    pet2 = app.add_pet("Мурка", "Кошка", "Сибирская", date(2023, 2, 14), 3.6)

    inputs = iter([pet1.id, "", pet2.id, ""])
    monkeypatch.setattr(builtins, "input", lambda _="": next(inputs))
    assert _execute_cli_action("5", app) is True
    assert _execute_cli_action("5", app) is True
    cli_out = capsys.readouterr().out
    assert cli_out.count("[+] Создана запись") == 2


def test_bug_005_update_pet_weight_delegation() -> None:
    """Проверяет BUG-005: обновление веса делегируется в update_pet_info и округляет значение."""
    app, _, owner = _make_clinic()
    app.login("undun@mail.ru", "owner123")
    pet = app.add_pet("Кеша", "Кот", "Британец", date(2022, 5, 10), 4.0)
    updated = app.emkp_service.update_pet_weight(pet.id, 4.567, owner.id, UserRole.OWNER)
    assert updated.weight_kg == 4.57
