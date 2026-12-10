"""Иерархия доменных исключений информационной системы VetCare."""


class VetCareError(Exception):
    """Базовое исключение прикладной логики VetCare."""


class ValidationError(VetCareError):
    """Ошибка валидации входных данных."""


class AuthenticationError(VetCareError):
    """Ошибка аутентификации (неверный логин, пароль или токен)."""


class PermissionDeniedError(VetCareError):
    """Недостаточно ролевых прав (RBAC) для выполнения операции."""


class NotFoundError(VetCareError):
    """Запрошенный объект (пользователь, питомец, запись) не найден."""


class DuplicateError(VetCareError):
    """Попытка создать дубликат уникальной сущности (например, email)."""


class SlotConflictError(VetCareError):
    """Выбранный временной слот у врача уже занят."""


class InvalidStatusTransitionError(VetCareError):
    """Недопустимый переход жизненного цикла записи на приём."""
