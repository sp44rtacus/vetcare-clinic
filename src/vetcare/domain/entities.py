"""Доменные сущности, перечисления и правила переходов состояний VetCare."""

from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from enum import Enum


class UserRole(str, Enum):
    """Роли пользователей в модели RBAC."""

    ADMIN = "ADMIN"
    VET = "VET"
    OWNER = "OWNER"
    GUEST = "GUEST"


class AppointmentStatus(str, Enum):
    """Состояния жизненного цикла записи на приём (соответствует State Machine Дня 3)."""

    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"
    NO_SHOW = "NO_SHOW"


# Матрица разрешённых переходов статусов записи на приём
VALID_APPOINTMENT_TRANSITIONS: dict[AppointmentStatus, set[AppointmentStatus]] = {
    AppointmentStatus.PENDING: {
        AppointmentStatus.CONFIRMED,
        AppointmentStatus.CANCELLED,
    },
    AppointmentStatus.CONFIRMED: {
        AppointmentStatus.CONFIRMED,  # Перенос времени с сохранением подтверждения
        AppointmentStatus.IN_PROGRESS,
        AppointmentStatus.CANCELLED,
        AppointmentStatus.NO_SHOW,
    },
    AppointmentStatus.IN_PROGRESS: {
        AppointmentStatus.COMPLETED,
    },
    AppointmentStatus.COMPLETED: set(),
    AppointmentStatus.CANCELLED: set(),
    AppointmentStatus.NO_SHOW: set(),
}

# Статусы, которые удерживают временной слот занятым
ACTIVE_SLOT_STATUSES: set[AppointmentStatus] = {
    AppointmentStatus.PENDING,
    AppointmentStatus.CONFIRMED,
    AppointmentStatus.IN_PROGRESS,
}


@dataclass(frozen=True)
class User:
    """Учётная запись пользователя системы."""

    id: str
    full_name: str
    email: str
    phone: str
    password_hash: str
    password_salt: str
    role: UserRole


@dataclass(frozen=True)
class AuthSession:
    """Сессия авторизованного пользователя."""

    token: str
    user_id: str
    role: UserRole
    created_at: datetime
    expires_at: datetime | None = None


@dataclass(frozen=True)
class PetCard:
    """Электронная медицинская карта питомца (ЭМКП)."""

    id: str
    owner_id: str
    name: str
    species: str
    breed: str
    birth_date: date
    weight_kg: float
    allergies: str = ""


@dataclass(frozen=True)
class ServiceItem:
    """Услуга ветеринарной клиники."""

    id: str
    title: str
    price: Decimal
    duration_min: int = 30
    is_active: bool = True


@dataclass(frozen=True)
class Appointment:
    """Запись на приём к ветеринарному врачу."""

    id: str
    pet_id: str
    vet_id: str
    service_id: str
    scheduled_at: datetime
    status: AppointmentStatus
    notes: str = ""


@dataclass(frozen=True)
class MedicalRecord:
    """Протокол осмотра и врачебных назначений."""

    id: str
    appointment_id: str
    pet_id: str
    vet_id: str
    complaints: str
    diagnosis: str
    prescriptions: str
    created_at: datetime


@dataclass(frozen=True)
class VaccinationRecord:
    """Запись о проведённой прививке и сроке следующей ревакцинации."""

    id: str
    pet_id: str
    vet_id: str
    vaccine_name: str
    batch_series: str
    administered_at: date
    next_due_date: date
