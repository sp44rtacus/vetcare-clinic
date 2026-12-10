"""Изолированные модульные (Unit) тесты ключевых функций системы VetCare (День 10)."""

from datetime import date, datetime
import pytest

from vetcare.domain.exceptions import ValidationError
from vetcare.domain.validators import (
    validate_email_address,
    validate_number_range,
    validate_phone_number,
)
from vetcare.infrastructure.logger import sanitize_log_text
from vetcare.modules.auth.security import hash_password, verify_password
from vetcare.modules.emkp.validation import (
    calculate_next_due_date,
    get_vaccination_status,
)
from vetcare.modules.schedule.slots import generate_daily_slots, is_valid_slot


# 1. Валидация email, телефона и числовых границ (validators.py)
@pytest.mark.parametrize(
    ("raw_email", "expected"),
    [
        ("  Undun@Mail.RU ", "undun@mail.ru"),
        ("vet.doctor+1@clinic.org", "vet.doctor+1@clinic.org"),
    ],
)
def test_ut01_validate_email_valid(raw_email: str, expected: str) -> None:
    """UT-01: нормализация и проверка корректного email."""
    assert validate_email_address(raw_email) == expected


@pytest.mark.parametrize("bad_email", ["", "no-at-symbol", "user@", "@domain.ru", "a@b"])
def test_ut02_validate_email_invalid(bad_email: str) -> None:
    """UT-02: отклонение пустого или синтаксически неверного email."""
    with pytest.raises(ValidationError):
        validate_email_address(bad_email)


@pytest.mark.parametrize("valid_phone", ["+7999123", "8 (999) 111-22-33", "+799911122334455"])
def test_ut03_validate_phone_boundaries_valid(valid_phone: str) -> None:
    """UT-03: граничные телефоны (7 и 15 цифр) принимаются."""
    assert validate_phone_number(valid_phone) == valid_phone.strip()


@pytest.mark.parametrize("bad_phone", ["123456", "+7999111223344556", "+7-abc-1234"])
def test_ut04_validate_phone_invalid(bad_phone: str) -> None:
    """UT-04: телефоны вне диапазона 7..15 цифр или с буквами отклоняются."""
    with pytest.raises(ValidationError):
        validate_phone_number(bad_phone)


def test_ut05_validate_number_range_boundaries_and_types() -> None:
    """UT-05: граничные значения (0.01, 200.0) и отказ на bool/NaN/вне диапазона."""
    assert validate_number_range(0.01, "Вес", min_val=0.01, max_val=200.0) == 0.01
    assert validate_number_range(200.0, "Вес", min_val=0.01, max_val=200.0) == 200.0
    for bad in (0.0, 200.01, float("nan"), float("inf"), True):
        with pytest.raises(ValidationError):
            validate_number_range(bad, "Вес", min_val=0.01, max_val=200.0)


# 2. Хэширование и проверка паролей (modules/auth/security.py)
def test_ut06_hash_password_unique_salt_and_verify() -> None:
    """UT-06: одинаковые пароли дают разные соли/хэши и проходят verify_password."""
    h1, s1 = hash_password("Secret123", iterations=10_000)
    h2, s2 = hash_password("Secret123", iterations=10_000)
    assert s1 != s2
    assert h1 != h2
    assert verify_password("Secret123", h1, s1, iterations=10_000) is True
    assert verify_password("WrongPass", h1, s1, iterations=10_000) is False


def test_ut07_hash_password_rejects_short_or_blank() -> None:
    """UT-07: пароль короче 6 символов или из пробелов вызывает ValidationError."""
    for bad_pwd in ("12345", "      ", 123456):
        with pytest.raises(ValidationError):
            hash_password(bad_pwd, iterations=1_000)  # type: ignore[arg-type]


# 3. Генерация и проверка временных слотов (modules/schedule/slots.py)
def test_ut08_generate_daily_slots_default_count_and_bounds() -> None:
    """UT-08: смена 09:00..20:00 с шагом 30 мин даёт ровно 22 слота."""
    slots = generate_daily_slots(date(2026, 12, 15))
    assert len(slots) == 999  # Намеренно неверное ожидание для проверки отказа CI
    assert slots[0] == datetime(2026, 12, 15, 9, 0)
    assert slots[-1] == datetime(2026, 12, 15, 19, 30)


def test_ut09_generate_daily_slots_invalid_schedule_params() -> None:
    """UT-09: некорректные часы работы или шаг <= 0 вызывают ValidationError."""
    with pytest.raises(ValidationError):
        generate_daily_slots(date(2026, 12, 15), start_hour=20, end_hour=9)
    with pytest.raises(ValidationError):
        generate_daily_slots(date(2026, 12, 15), start_hour=9, end_hour=20, slot_minutes=0)


@pytest.mark.parametrize(
    ("dt", "expected"),
    [
        (datetime(2026, 12, 15, 9, 0), True),
        (datetime(2026, 12, 15, 19, 30), True),
        (datetime(2026, 12, 15, 8, 30), False),
        (datetime(2026, 12, 15, 20, 0), False),
        (datetime(2026, 12, 15, 14, 15), False),
        (datetime(2026, 12, 15, 14, 0, 5), False),
    ],
)
def test_ut10_is_valid_slot_boundaries(dt: datetime, expected: bool) -> None:
    """UT-10: проверка границ графика и шага сетки слотов."""
    assert is_valid_slot(dt) is expected


# 4. Расчёт ревакцинации и статуса прививки (modules/emkp/validation.py)
def test_ut11_calculate_next_due_date_standard_and_error() -> None:
    """UT-11: расчёт следующей даты ревакцинации (+365 дней) и запрет невалидного интервала."""
    assert calculate_next_due_date(date(2026, 12, 1), interval_days=365) == date(2027, 12, 1)
    assert calculate_next_due_date(date(2026, 12, 1), interval_days=30, birth_date=date(2025, 1, 1)) == date(2026, 12, 31)
    with pytest.raises(ValidationError):
        calculate_next_due_date(date(2026, 12, 1), interval_days=0)


@pytest.mark.parametrize(
    ("due_date", "today", "expected_status"),
    [
        (date(2026, 12, 30), date(2026, 12, 1), "ok"),
        (date(2026, 12, 15), date(2026, 12, 1), "soon"),
        (date(2026, 12, 1), date(2026, 12, 1), "soon"),
        (date(2026, 11, 30), date(2026, 12, 1), "overdue"),
    ],
)
def test_ut12_get_vaccination_status_transitions(
    due_date: date,
    today: date,
    expected_status: str,
) -> None:
    """UT-12: определение статусов ok / soon (<=14 дней) / overdue (< today)."""
    assert get_vaccination_status(due_date, today=today, warn_days=14) == expected_status


# 5. Маскировка секретов в логах (infrastructure/logger.py)
def test_ut13_sanitize_log_text_masks_secrets_and_hex() -> None:
    """UT-13: пароли, токены и 32+ hex-строки заменяются на ***REDACTED***."""
    raw = "login user=undun password=MySecret99 token:abc_tok_123 hash=" + ("a1b2" * 8)
    sanitized = sanitize_log_text(raw)
    assert "MySecret99" not in sanitized
    assert "abc_tok_123" not in sanitized
    assert ("a1b2" * 8) not in sanitized
    assert "user=undun" in sanitized
    assert sanitized.count("***REDACTED***") == 3
