"""Централизованный модуль валидации входных данных системы VetCare."""

import math
import re

from vetcare.domain.exceptions import ValidationError

EMAIL_PATTERN = re.compile(
    r"^[A-Za-z0-9](?:[A-Za-z0-9._%+-]*[A-Za-z0-9])?@"
    r"(?:[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?\.)+[A-Za-z]{2,}$"
)
PHONE_ALLOWED_PATTERN = re.compile(r"^[+\d\s()-]+$")
MIN_EMAIL_LEN = 5
MAX_EMAIL_LEN = 120
MIN_PHONE_LEN = 7
MAX_PHONE_LEN = 25
MIN_PHONE_DIGITS = 7
MAX_PHONE_DIGITS = 15
MIN_PASSWORD_LEN = 6
MAX_PASSWORD_LEN = 128


def require_non_empty_string(
    value: object,
    field_name: str,
    *,
    min_len: int = 1,
    max_len: int = 200,
) -> str:
    """Проверяет обязательную строку на тип, непустоту и допустимую длину."""
    if not isinstance(value, str):
        raise ValidationError(
            f"Поле «{field_name}» должно быть строкой.",
            details={"field": field_name, "type": type(value).__name__},
        )
    cleaned = value.strip()
    if not cleaned:
        raise ValidationError(
            f"Поле «{field_name}» обязательно для заполнения и не может быть пустым.",
            details={"field": field_name},
        )
    if len(cleaned) < min_len or len(cleaned) > max_len:
        raise ValidationError(
            f"Поле «{field_name}» должно содержать от {min_len} до {max_len} символов.",
            details={"field": field_name, "length": len(cleaned)},
        )
    return cleaned


def validate_optional_text(
    value: object,
    field_name: str,
    *,
    max_len: int = 1000,
) -> str:
    """Нормализует необязательный текст и ограничивает максимальную длину."""
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValidationError(
            f"Поле «{field_name}» должно быть текстовой строкой.",
            details={"field": field_name},
        )
    cleaned = value.strip()
    if len(cleaned) > max_len:
        raise ValidationError(
            f"Поле «{field_name}» не должно превышать {max_len} символов.",
            details={"field": field_name, "length": len(cleaned)},
        )
    return cleaned


def validate_number_range(
    value: object,
    field_name: str,
    *,
    min_val: float,
    max_val: float,
    integer_only: bool = False,
) -> float | int:
    """Проверяет конечное число (исключая bool, NaN, Inf) на попадание в диапазон."""
    if isinstance(value, bool):
        raise ValidationError(f"Поле «{field_name}» должно быть числом, а не логическим значением.")
    if integer_only and not isinstance(value, int):
        raise ValidationError(f"Поле «{field_name}» должно быть целым числом.")
    if not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValidationError(f"Поле «{field_name}» должно быть конечным числом.")
    if value < min_val or value > max_val:
        raise ValidationError(
            f"Поле «{field_name}» должно находиться в диапазоне от {min_val} до {max_val}.",
            details={"field": field_name, "value": value},
        )
    return value


def validate_email_address(email: object) -> str:
    """Валидирует формат и длину адреса электронной почты."""
    cleaned = require_non_empty_string(
        email,
        "Email",
        min_len=MIN_EMAIL_LEN,
        max_len=MAX_EMAIL_LEN,
    ).lower()
    if ".." in cleaned or not EMAIL_PATTERN.match(cleaned):
        raise ValidationError("Некорректный формат адреса электронной почты.")
    return cleaned


def validate_phone_number(phone: object) -> str:
    """Валидирует формат номера телефона и количество цифр (7..15)."""
    cleaned = require_non_empty_string(
        phone,
        "Телефон",
        min_len=MIN_PHONE_LEN,
        max_len=MAX_PHONE_LEN,
    )
    if not PHONE_ALLOWED_PATTERN.match(cleaned):
        raise ValidationError("Номер телефона содержит недопустимые символы.")
    digits_count = sum(1 for ch in cleaned if ch.isdigit())
    if digits_count < MIN_PHONE_DIGITS or digits_count > MAX_PHONE_DIGITS:
        raise ValidationError(
            f"Номер телефона должен содержать от {MIN_PHONE_DIGITS} до {MAX_PHONE_DIGITS} цифр."
        )
    return cleaned


def validate_password_strength(password: object) -> str:
    """Проверяет тип, длину (6..128) и непустоту пароля."""
    if not isinstance(password, str):
        raise ValidationError("Пароль должен быть строкой.")
    if len(password.strip()) < MIN_PASSWORD_LEN or len(password) > MAX_PASSWORD_LEN:
        raise ValidationError(
            f"Пароль должен содержать от {MIN_PASSWORD_LEN} до {MAX_PASSWORD_LEN} "
            "непробельных символов."
        )
    return password
