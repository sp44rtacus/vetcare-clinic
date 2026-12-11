"""Сервис онлайн-записи, контроля накладок и управления статусами приёмов."""

import uuid
from dataclasses import replace
from datetime import date, datetime

from vetcare.domain.entities import (
    ACTIVE_SLOT_STATUSES,
    VALID_APPOINTMENT_TRANSITIONS,
    Appointment,
    AppointmentStatus,
    MedicalRecord,
    ServiceItem,
    UserRole,
)
from vetcare.domain.exceptions import (
    InvalidStatusTransitionError,
    NotFoundError,
    PermissionDeniedError,
    SlotConflictError,
    ValidationError,
)
from vetcare.domain.validators import validate_optional_text
from vetcare.infrastructure.logger import get_logger
from vetcare.modules.auth.service import AuthService
from vetcare.modules.emkp.service import EmkpService
from vetcare.modules.schedule.slots import (
    filter_free_slots,
    generate_daily_slots,
    is_valid_slot,
)

logger = get_logger("vetcare.schedule")


class ScheduleService:
    """Управляет расписанием врачей, бронированием слотов и жизненным циклом визита."""

    def __init__(
        self,
        auth_service: AuthService,
        emkp_service: EmkpService,
        start_hour: int = 9,
        end_hour: int = 20,
        slot_minutes: int = 30,
        storage=None,
    ) -> None:
        self._auth = auth_service
        self._emkp = emkp_service
        self._start_hour = start_hour
        self._end_hour = end_hour
        self._slot_minutes = slot_minutes
        self._storage = storage
        self._appointments: dict[str, Appointment] = {}
        self._services: dict[str, ServiceItem] = {}
        if self._storage is not None:
            for srv in self._storage.load_services():
                self._services[srv.id] = srv
            for appt in self._storage.load_appointments():
                self._appointments[appt.id] = appt

    def register_service(
        self, service: ServiceItem, actor_role: UserRole = UserRole.ADMIN
    ) -> ServiceItem:
        """Добавляет или обновляет услугу в справочнике клиники (только Администратор)."""
        if actor_role != UserRole.ADMIN:
            raise PermissionDeniedError("Управлять справочником услуг может только Администратор.")
        if service.price <= 0 or service.duration_min <= 0:
            raise ValidationError("Стоимость и длительность услуги должны быть положительными.")
        self._services[service.id] = service
        if self._storage is not None:
            self._storage.save_service(service)
        return service

    def list_services(self, only_active: bool = True) -> list[ServiceItem]:
        """Возвращает список услуг клиники."""
        items = list(self._services.values())
        return [s for s in items if s.is_active] if only_active else items

    def get_service(self, service_id: str) -> ServiceItem:
        """Возвращает услугу по идентификатору."""
        item = self._services.get(service_id)
        if item is None:
            raise NotFoundError(f"Услуга {service_id} не найдена в справочнике.")
        return item

    def get_appointment(self, appointment_id: str) -> Appointment:
        """Возвращает запись на приём по ID."""
        appt = self._appointments.get(appointment_id)
        if appt is None:
            raise NotFoundError(f"Запись на приём {appointment_id} не найдена.")
        return appt

    def get_free_slots(
        self,
        vet_id: str,
        target_date: date,
        *,
        include_past: bool = False,
        now: datetime | None = None,
    ) -> list[datetime]:
        """Возвращает свободные слоты выбранного врача на указанную дату."""
        vet = self._auth.get_user(vet_id)
        if vet.role != UserRole.VET:
            raise NotFoundError(f"Специалист {vet_id} не является ветеринарным врачом.")
        all_slots = generate_daily_slots(
            target_date,
            start_hour=self._start_hour,
            end_hour=self._end_hour,
            slot_minutes=self._slot_minutes,
        )
        occupied = {
            a.scheduled_at
            for a in self._appointments.values()
            if a.vet_id == vet_id and a.status in ACTIVE_SLOT_STATUSES
        }
        min_dt = None if include_past else (now or datetime.now())
        return filter_free_slots(all_slots, occupied, min_dt=min_dt)

    def _ensure_slot_valid(
        self,
        scheduled_at: datetime,
        *,
        allow_past: bool = False,
        now: datetime | None = None,
    ) -> None:
        """Проверяет попадание времени приёма в график клиники и недопустимость записи в прошлое."""
        if not is_valid_slot(
            scheduled_at,
            start_hour=self._start_hour,
            end_hour=self._end_hour,
            slot_minutes=self._slot_minutes,
        ):
            logger.warning("Invalid slot time requested: %s", scheduled_at.isoformat())
            raise ValidationError(
                f"Время {scheduled_at.strftime('%H:%M')} вне рабочего графика клиники "
                f"({self._start_hour:02d}:00–{self._end_hour:02d}:00, "
                f"шаг {self._slot_minutes} мин)."
            )
        ref_now = now or datetime.now()
        if not allow_past and scheduled_at <= ref_now:
            logger.warning("Past slot booking rejected: at=%s", scheduled_at.isoformat())
            raise ValidationError("Нельзя записаться или перенести приём на прошедшее время.")

    def _ensure_slot_free(self, vet_id: str, scheduled_at: datetime, exclude_id: str = "") -> None:
        """Проверяет отсутствие пересечений у врача на заданное время."""
        for appt in self._appointments.values():
            if appt.id == exclude_id:
                continue
            if (
                appt.vet_id == vet_id
                and appt.scheduled_at == scheduled_at
                and appt.status in ACTIVE_SLOT_STATUSES
            ):
                logger.warning(
                    "Slot conflict detected: vet_id=%s at=%s", vet_id, scheduled_at.isoformat()
                )
                raise SlotConflictError(
                    f"Слот {scheduled_at.strftime('%Y-%m-%d %H:%M')} у врача уже занят."
                )

    def _transition(self, appt: Appointment, target_status: AppointmentStatus) -> Appointment:
        """Выполняет валидируемый переход статуса записи по матрице State Machine."""
        allowed = VALID_APPOINTMENT_TRANSITIONS.get(appt.status, set())
        if target_status not in allowed:
            raise InvalidStatusTransitionError(
                f"Недопустимый переход статуса: {appt.status.value} -> {target_status.value}."
            )
        updated = replace(appt, status=target_status)
        self._appointments[appt.id] = updated
        if self._storage is not None:
            self._storage.save_appointment(updated)
        logger.info(
            "Appointment status changed: id=%s %s -> %s",
            appt.id,
            appt.status.value,
            target_status.value,
        )
        return updated

    def book_appointment(
        self,
        pet_id: str,
        vet_id: str,
        service_id: str,
        scheduled_at: datetime,
        actor_id: str,
        actor_role: UserRole,
        notes: str = "",
        *,
        allow_past: bool = False,
        now: datetime | None = None,
    ) -> Appointment:
        """Создаёт запись на приём со статусом PENDING после проверки прав и слота."""
        if actor_role not in (UserRole.OWNER, UserRole.ADMIN):
            raise PermissionDeniedError(
                "Запись на приём доступна только Владельцу или Администратору."
            )

        pet = self._emkp.get_pet(pet_id)
        if actor_role == UserRole.OWNER and pet.owner_id != actor_id:
            raise PermissionDeniedError("Нельзя записать на приём чужого питомца.")

        vet = self._auth.get_user(vet_id)
        if vet.role != UserRole.VET:
            raise NotFoundError(f"Пользователь {vet_id} не является ветеринарным врачом.")
        if self._services and service_id not in self._services:
            raise NotFoundError(f"Услуга {service_id} не найдена в справочнике клиники.")

        self._ensure_slot_valid(scheduled_at, allow_past=allow_past, now=now)
        self._ensure_slot_free(vet_id, scheduled_at)
        clean_notes = validate_optional_text(notes, "Комментарий к записи", max_len=500)
        appt = Appointment(
            id=f"apt_{uuid.uuid4().hex[:8]}",
            pet_id=pet_id,
            vet_id=vet_id,
            service_id=service_id,
            scheduled_at=scheduled_at,
            status=AppointmentStatus.PENDING,
            notes=clean_notes,
        )
        self._appointments[appt.id] = appt
        if self._storage is not None:
            self._storage.save_appointment(appt)
        logger.info(
            "Appointment booked: id=%s pet_id=%s vet_id=%s at=%s",
            appt.id,
            pet_id,
            vet_id,
            scheduled_at.isoformat(),
        )
        return appt

    def confirm_appointment(self, appointment_id: str, actor_role: UserRole) -> Appointment:
        """Подтверждает заявку в регистратуре (только Администратор)."""
        if actor_role != UserRole.ADMIN:
            raise PermissionDeniedError("Подтверждать запись может только Администратор.")
        return self._transition(self.get_appointment(appointment_id), AppointmentStatus.CONFIRMED)

    def reschedule_appointment(
        self,
        appointment_id: str,
        new_dt: datetime,
        actor_role: UserRole,
        *,
        allow_past: bool = False,
        now: datetime | None = None,
    ) -> Appointment:
        """Переносит подтверждённую запись на новый свободный слот (только Администратор)."""
        if actor_role != UserRole.ADMIN:
            raise PermissionDeniedError("Переносить запись может только Администратор.")
        appt = self.get_appointment(appointment_id)
        if appt.status != AppointmentStatus.CONFIRMED:
            raise InvalidStatusTransitionError(
                "Перенос доступен только для подтверждённых записей."
            )
        self._ensure_slot_valid(new_dt, allow_past=allow_past, now=now)
        self._ensure_slot_free(appt.vet_id, new_dt, exclude_id=appt.id)
        updated = replace(appt, scheduled_at=new_dt)
        self._appointments[appt.id] = updated
        if self._storage is not None:
            self._storage.save_appointment(updated)
        return updated

    def cancel_appointment(
        self,
        appointment_id: str,
        actor_id: str,
        actor_role: UserRole,
    ) -> Appointment:
        """Отменяет запись на приём и освобождает временной слот."""
        if actor_role not in (UserRole.OWNER, UserRole.ADMIN):
            raise PermissionDeniedError("Отменять запись может Владелец или Администратор.")
        appt = self.get_appointment(appointment_id)
        if actor_role == UserRole.OWNER:
            pet = self._emkp.get_pet(appt.pet_id)
            if pet.owner_id != actor_id:
                raise PermissionDeniedError("Владелец может отменять только свои записи.")
        return self._transition(appt, AppointmentStatus.CANCELLED)

    def _require_assigned_vet(
        self, appointment_id: str, vet_id: str, actor_role: UserRole
    ) -> Appointment:
        """Проверяет, что операцию выполняет назначенный на приём врач."""
        if actor_role != UserRole.VET:
            raise PermissionDeniedError("Действие с приёмом доступно только Ветеринарному врачу.")
        appt = self.get_appointment(appointment_id)
        if appt.vet_id != vet_id:
            raise PermissionDeniedError("Врач может работать только с назначенным ему приёмом.")
        return appt

    def start_visit(self, appointment_id: str, vet_id: str, actor_role: UserRole) -> Appointment:
        """Начинает приём пациента (только назначенный Ветеринарный врач)."""
        appt = self._require_assigned_vet(appointment_id, vet_id, actor_role)
        return self._transition(appt, AppointmentStatus.IN_PROGRESS)

    def complete_visit(
        self,
        appointment_id: str,
        vet_id: str,
        actor_role: UserRole,
        complaints: str,
        diagnosis: str,
        prescriptions: str,
    ) -> tuple[Appointment, MedicalRecord]:
        """Фиксирует протокол осмотра через EmkpService и переводит визит в COMPLETED."""
        appt = self._require_assigned_vet(appointment_id, vet_id, actor_role)
        if appt.status != AppointmentStatus.IN_PROGRESS:
            raise InvalidStatusTransitionError(
                "Завершить можно только приём в статусе IN_PROGRESS."
            )

        record = self._emkp.add_medical_record(
            appointment_id=appt.id,
            pet_id=appt.pet_id,
            vet_id=vet_id,
            actor_role=actor_role,
            complaints=complaints,
            diagnosis=diagnosis,
            prescriptions=prescriptions,
        )
        completed = self._transition(appt, AppointmentStatus.COMPLETED)
        return completed, record

    def mark_no_show(self, appointment_id: str, actor_role: UserRole) -> Appointment:
        """Фиксирует неявку клиента на подтверждённый приём (Администратор или Врач)."""
        if actor_role not in (UserRole.ADMIN, UserRole.VET):
            raise PermissionDeniedError("Отметить неявку может только персонал клиники.")
        return self._transition(self.get_appointment(appointment_id), AppointmentStatus.NO_SHOW)

    def list_appointments(
        self,
        vet_id: str | None = None,
        target_date: date | None = None,
        status: AppointmentStatus | None = None,
    ) -> list[Appointment]:
        """Возвращает отфильтрованный список записей на приём, отсортированный по времени."""
        result = [
            appt
            for appt in self._appointments.values()
            if (vet_id is None or appt.vet_id == vet_id)
            and (target_date is None or appt.scheduled_at.date() == target_date)
            and (status is None or appt.status == status)
        ]
        return sorted(result, key=lambda item: item.scheduled_at)
