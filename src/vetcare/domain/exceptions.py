"""Иерархия пользовательских классов исключений системы VetCare."""

from typing import Any


class VetCareError(Exception):
    """Базовый корень иерархии исключений с разделением message и безопасного user_message."""

    default_code: str = "VETCARE_ERROR"
    default_user_message: str | None = None

    def __init__(
        self,
        message: str,
        *,
        error_code: str | None = None,
        user_message: str | None = None,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message)
        self.message: str = message
        self.error_code: str = error_code or self.default_code
        self.user_message: str = user_message or self.default_user_message or message
        self.details: dict[str, Any] = dict(details) if details else {}


class ValidationError(VetCareError):
    """Ошибка валидации типов, форматов, обязательности и диапазонов входных данных."""

    default_code = "VALIDATION_ERROR"


class AuthenticationError(VetCareError):
    """Ошибка аутентификации или недействительной/истёкшей сессии."""

    default_code = "AUTHENTICATION_ERROR"


class PermissionDeniedError(VetCareError):
    """Отказ в доступе по ролевой модели (RBAC) или принадлежности карты."""

    default_code = "PERMISSION_DENIED"


class NotFoundError(VetCareError):
    """Отсутствие запрашиваемой сущности (пользователь, ЭМКП, запись, услуга)."""

    default_code = "NOT_FOUND"


class BusinessRuleError(VetCareError):
    """Базовый класс нарушений предметных правил и ограничений клиники."""

    default_code = "BUSINESS_RULE_VIOLATION"


class DuplicateError(BusinessRuleError):
    """Попытка создать дубликат уникальной сущности (например, email)."""

    default_code = "DUPLICATE_CONFLICT"


class SlotConflictError(BusinessRuleError):
    """Выбранный временной слот у врача уже занят другим активным визитом."""

    default_code = "SLOT_CONFLICT"


class InvalidStatusTransitionError(BusinessRuleError):
    """Недопустимый переход жизненного цикла записи на приём."""

    default_code = "INVALID_STATUS_TRANSITION"


class StorageError(VetCareError):
    """Сбой доступа к файлу журнала, конфигурации или локальному хранилищу."""

    default_code = "STORAGE_ERROR"
    default_user_message = (
        "Временная ошибка доступа к хранилищу данных. Подробности записаны в журнал."
    )
