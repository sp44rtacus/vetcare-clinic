"""Криптографические утилиты для безопасного хранения паролей и генерации токенов."""

import hashlib
import os
import secrets

from vetcare.domain.exceptions import ValidationError


def hash_password(password: str, iterations: int = 100_000) -> tuple[str, str]:
    """Хэширует пароль алгоритмом PBKDF2-HMAC-SHA256 с индивидуальной солью."""
    if not isinstance(password, str) or len(password.strip()) < 6:
        raise ValidationError("Пароль должен содержать не менее 6 непробельных символов.")
    salt = os.urandom(16)
    derived = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
    return derived.hex(), salt.hex()


def verify_password(
    password: str,
    password_hash_hex: str,
    salt_hex: str,
    iterations: int = 100_000,
) -> bool:
    """Проверяет пароль с защитой от атак по времени (constant-time comparison)."""
    salt = bytes.fromhex(salt_hex)
    derived = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
    return secrets.compare_digest(derived.hex(), password_hash_hex)


def generate_session_token() -> str:
    """Генерирует криптостойкий сессионный токен."""
    return secrets.token_urlsafe(24)
