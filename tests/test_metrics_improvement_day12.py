"""Тесты Дня 12 по рекомендации повышения покрытия AuthService и validators."""

from dataclasses import replace

import pytest

from vetcare.domain.entities import UserRole
from vetcare.domain.exceptions import (
    AuthenticationError,
    NotFoundError,
    PermissionDeniedError,
    ValidationError,
)
from vetcare.domain.validators import validate_number_range, validate_optional_text
from vetcare.modules.auth.service import AuthService


def test_day12_auth_service_session_and_role_branches() -> None:
    """Закрывает непокрытые ветви authenticate, is_session_valid, get_session и require_role."""
    auth = AuthService(iterations=1_000)
    owner = auth.register_user("Ундун Сергей", "undun@mail.ru", "+79991112233", "owner123")

    with pytest.raises(AuthenticationError):
        auth.authenticate("undun@mail.ru", "   ")
    with pytest.raises(AuthenticationError):
        auth.authenticate("unknown@mail.ru", "owner123")

    assert auth.is_session_valid("missing_token") is False
    auth.logout("missing_token")

    session = auth.authenticate("undun@mail.ru", "owner123", ttl_minutes=60)
    assert auth.get_session(session.token).user_id == owner.id
    assert auth.require_role(session.token, {UserRole.OWNER}).user_id == owner.id
    with pytest.raises(PermissionDeniedError):
        auth.require_role(session.token, {UserRole.ADMIN})

    # Ветка бессрочной сессии (expires_at=None)
    auth._sessions["immortal"] = replace(session, token="immortal", expires_at=None)
    assert auth.is_session_valid("immortal") is True

    # Неизвестный и просроченный токены в get_session()
    with pytest.raises(AuthenticationError):
        auth.get_session("nonexistent_tok")
    expired = auth.authenticate("undun@mail.ru", "owner123", ttl_minutes=-1)
    with pytest.raises(AuthenticationError):
        auth.get_session(expired.token)


def test_day12_auth_get_user_by_email_and_validators_edges() -> None:
    """Закрывает get_user_by_email и граничные ветви validators.py."""
    auth = AuthService(iterations=1_000)
    created = auth.register_user("Анна Петрова", "anna@mail.ru", "+79990001122", "pass123")
    assert auth.get_user_by_email("  ANNA@mail.ru ").id == created.id
    with pytest.raises(NotFoundError):
        auth.get_user_by_email("nobody@mail.ru")

    assert validate_optional_text(None, "Примечание") == ""
    with pytest.raises(ValidationError):
        validate_optional_text(12345, "Примечание")
    with pytest.raises(ValidationError):
        validate_optional_text("A" * 20, "Примечание", max_len=10)
    with pytest.raises(ValidationError):
        validate_number_range(1.5, "Интервал", min_val=1, max_val=10, integer_only=True)
