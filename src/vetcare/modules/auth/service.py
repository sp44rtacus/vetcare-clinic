"""Сервис регистрации, аутентификации и проверки ролевых прав (RBAC)."""

from datetime import datetime, timezone
import re
import uuid

from vetcare.domain.entities import AuthSession, User, UserRole
from vetcare.domain.exceptions import (
    AuthenticationError,
    DuplicateError,
    NotFoundError,
    PermissionDeniedError,
    ValidationError,
)
from vetcare.modules.auth.security import (
    generate_session_token,
    hash_password,
    verify_password,
)


EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class AuthService:
    """Управляет учётными записями пользователей, входом и сессиями RBAC."""

    def __init__(self, iterations: int = 100_000) -> None:
        self._iterations = iterations
        self._users_by_id: dict[str, User] = {}
        self._users_by_email: dict[str, User] = {}
        self._sessions: dict[str, AuthSession] = {}

    def register_user(
        self,
        full_name: str,
        email: str,
        phone: str,
        password: str,
        role: UserRole = UserRole.OWNER,
        actor_role: UserRole = UserRole.GUEST,
    ) -> User:
        """Регистрирует нового пользователя с проверкой уникальности email и ролевых прав."""
        if role in (UserRole.ADMIN, UserRole.VET) and actor_role != UserRole.ADMIN:
            raise PermissionDeniedError(
                "Создавать учётные записи врачей и администраторов может только Администратор."
            )
        if not full_name.strip():
            raise ValidationError("ФИО пользователя не может быть пустым.")
        normalized_email = email.strip().lower()
        if not EMAIL_PATTERN.match(normalized_email):
            raise ValidationError("Некорректный формат адреса электронной почты.")
        if normalized_email in self._users_by_email:
            raise DuplicateError(f"Пользователь с email {normalized_email} уже зарегистрирован.")

        pwd_hash, pwd_salt = hash_password(password, self._iterations)
        user = User(
            id=f"usr_{uuid.uuid4().hex[:8]}",
            full_name=full_name.strip(),
            email=normalized_email,
            phone=phone.strip(),
            password_hash=pwd_hash,
            password_salt=pwd_salt,
            role=role,
        )
        self._users_by_id[user.id] = user
        self._users_by_email[user.email] = user
        return user

    def authenticate(self, email: str, password: str) -> AuthSession:
        """Проверяет учётные данные и возвращает активную сессию."""
        normalized_email = email.strip().lower()
        user = self._users_by_email.get(normalized_email)
        if user is None:
            raise AuthenticationError("Пользователь с указанным email не найден.")
        if not verify_password(password, user.password_hash, user.password_salt, self._iterations):
            raise AuthenticationError("Неверный пароль.")

        session = AuthSession(
            token=generate_session_token(),
            user_id=user.id,
            role=user.role,
            created_at=datetime.now(timezone.utc),
        )
        self._sessions[session.token] = session
        return session

    def get_session(self, token: str) -> AuthSession:
        """Возвращает активную сессию по токену."""
        session = self._sessions.get(token)
        if session is None:
            raise AuthenticationError("Сессия недействительна или не найдена.")
        return session

    def require_role(self, token: str, allowed_roles: set[UserRole]) -> AuthSession:
        """Проверяет авторизацию и соответствие роли разрешённому списку."""
        session = self.get_session(token)
        if session.role not in allowed_roles:
            raise PermissionDeniedError(
                f"Операция запрещена для роли {session.role.value}."
            )
        return session

    def get_user(self, user_id: str) -> User:
        """Возвращает пользователя по идентификатору."""
        user = self._users_by_id.get(user_id)
        if user is None:
            raise NotFoundError(f"Пользователь {user_id} не найден.")
        return user
