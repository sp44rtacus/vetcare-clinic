"""Сервис регистрации, аутентификации и проверки ролевых прав (RBAC)."""

import uuid
from datetime import UTC, datetime, timedelta

from vetcare.domain.entities import AuthSession, User, UserRole
from vetcare.domain.exceptions import (
    AuthenticationError,
    DuplicateError,
    NotFoundError,
    PermissionDeniedError,
)
from vetcare.domain.validators import (
    require_non_empty_string,
    validate_email_address,
    validate_phone_number,
)
from vetcare.infrastructure.logger import get_logger
from vetcare.modules.auth.security import (
    generate_session_token,
    hash_password,
    verify_password,
)

DEFAULT_PBKDF2_ITERATIONS = 100_000
DEFAULT_SESSION_TTL_MINUTES = 120
MIN_FULL_NAME_LEN = 2
MAX_FULL_NAME_LEN = 100

logger = get_logger("vetcare.auth")


class AuthService:
    """Управляет учётными записями пользователей, входом и сессиями RBAC."""

    def __init__(self, iterations: int = DEFAULT_PBKDF2_ITERATIONS, storage=None) -> None:
        self._iterations = iterations
        self._storage = storage
        self._users_by_id: dict[str, User] = {}
        self._users_by_email: dict[str, User] = {}
        self._sessions: dict[str, AuthSession] = {}
        if self._storage is not None:
            for u in self._storage.load_users():
                self._users_by_id[u.id] = u
                self._users_by_email[u.email] = u
            for s in self._storage.load_sessions():
                self._sessions[s.token] = s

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
        clean_name = require_non_empty_string(
            full_name, "ФИО", min_len=MIN_FULL_NAME_LEN, max_len=MAX_FULL_NAME_LEN
        )
        clean_phone = validate_phone_number(phone)
        normalized_email = validate_email_address(email)
        if normalized_email in self._users_by_email:
            logger.warning("Duplicate email registration attempt: email=%s", normalized_email)
            raise DuplicateError(f"Пользователь с email {normalized_email} уже зарегистрирован.")

        pwd_hash, pwd_salt = hash_password(password, self._iterations)
        user = User(
            id=f"usr_{uuid.uuid4().hex[:8]}",
            full_name=clean_name,
            email=normalized_email,
            phone=clean_phone,
            password_hash=pwd_hash,
            password_salt=pwd_salt,
            role=role,
        )
        self._users_by_id[user.id] = user
        self._users_by_email[user.email] = user
        if self._storage is not None:
            self._storage.save_user(user)
        logger.info("User registered: id=%s role=%s", user.id, user.role.value)
        return user

    def authenticate(
        self,
        email: str,
        password: str,
        ttl_minutes: int = DEFAULT_SESSION_TTL_MINUTES,
    ) -> AuthSession:
        """Проверяет учётные данные и возвращает активную сессию с TTL."""
        normalized_email = validate_email_address(email)
        if not isinstance(password, str) or not password.strip():
            raise AuthenticationError("Необходимо ввести пароль.")
        user = self._users_by_email.get(normalized_email)
        if user is None:
            logger.warning("Failed login for unknown email=%s", normalized_email)
            raise AuthenticationError("Пользователь с указанным email не найден.")
        if not verify_password(password, user.password_hash, user.password_salt, self._iterations):
            logger.warning("Invalid password attempt for user_id=%s", user.id)
            raise AuthenticationError("Неверный пароль.")

        now = datetime.now(UTC)
        session = AuthSession(
            token=generate_session_token(),
            user_id=user.id,
            role=user.role,
            created_at=now,
            expires_at=now + timedelta(minutes=ttl_minutes),
        )
        self._sessions[session.token] = session
        if self._storage is not None:
            self._storage.save_session(session)
        logger.info("User authenticated: id=%s role=%s", user.id, user.role.value)
        logger.debug("Session created for user_id=%s ttl_min=%d", user.id, ttl_minutes)
        return session

    def is_session_valid(self, token: str, now: datetime | None = None) -> bool:
        """Проверяет активность и срок действия сессии."""
        session = self._sessions.get(token)
        if session is None:
            return False
        if session.expires_at is None:
            return True
        ref_now = now or datetime.now(UTC)
        return ref_now < session.expires_at

    def logout(self, token: str) -> None:
        """Завершает сессию пользователя, удаляя её из реестра."""
        removed = self._sessions.pop(token, None)
        if self._storage is not None:
            self._storage.delete_session(token)
        if removed is not None:
            logger.info("User session closed: user_id=%s", removed.user_id)

    def get_session(self, token: str) -> AuthSession:
        """Возвращает активную сессию по токену."""
        session = self._sessions.get(token)
        if session is None:
            raise AuthenticationError("Сессия недействительна или не найдена.")
        if not self.is_session_valid(token):
            self._sessions.pop(token, None)
            if self._storage is not None:
                self._storage.delete_session(token)
            raise AuthenticationError("Срок действия сессии истёк.")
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

    def get_user_by_email(self, email: str) -> User:
        """Возвращает пользователя по email."""
        normalized = email.strip().lower()
        user = self._users_by_email.get(normalized)
        if user is None:
            raise NotFoundError(f"Пользователь с email {normalized} не найден.")
        return user

    def list_users_by_role(self, role: UserRole) -> list[User]:
        """Возвращает список пользователей указанной роли."""
        return [u for u in self._users_by_id.values() if u.role == role]
