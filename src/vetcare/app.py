"""Фасад и оркестратор интеграции модулей информационной системы VetCare."""

import sys
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from config.settings import AppConfig, load_config  # noqa: E402
from vetcare.database import SQLiteStorage  # noqa: E402
from vetcare.domain.entities import (  # noqa: E402
    Appointment,
    AppointmentStatus,
    AuthSession,
    MedicalRecord,
    PetCard,
    ServiceItem,
    User,
    UserRole,
    VaccinationRecord,
)
from vetcare.domain.exceptions import PermissionDeniedError, ValidationError  # noqa: E402
from vetcare.infrastructure.logger import close_logging, get_logger, setup_logging  # noqa: E402
from vetcare.modules.auth.service import AuthService  # noqa: E402
from vetcare.modules.emkp.service import EmkpService  # noqa: E402
from vetcare.modules.schedule.service import ScheduleService  # noqa: E402

logger = get_logger("vetcare.app")


class VetCareApp:
    """Единый фасад приложения VetCare (Dependency Injection + Session Context + RBAC)."""

    def __init__(
        self,
        config: AppConfig | None = None,
        auth_service: AuthService | None = None,
        emkp_service: EmkpService | None = None,
        schedule_service: ScheduleService | None = None,
        *,
        use_sqlite: bool = False,
        storage: SQLiteStorage | None = None,
    ) -> None:
        self.config: AppConfig = config or load_config()
        setup_logging(log_file=self.config.log_file, level=self.config.log_level)
        self._owns_storage = storage is None and use_sqlite
        self.storage: SQLiteStorage | None = storage or (
            SQLiteStorage(self.config.db_path) if use_sqlite else None
        )
        self.auth_service: AuthService = auth_service or AuthService(
            iterations=self.config.pbkdf2_iterations,
            storage=self.storage,
        )
        self.emkp_service: EmkpService = emkp_service or EmkpService(storage=self.storage)
        self.schedule_service: ScheduleService = schedule_service or ScheduleService(
            auth_service=self.auth_service,
            emkp_service=self.emkp_service,
            start_hour=self.config.work_start_hour,
            end_hour=self.config.work_end_hour,
            slot_minutes=self.config.slot_minutes,
            storage=self.storage,
        )
        self._current_session: AuthSession | None = None
        self._current_user: User | None = None
        self._seed_default_services()
        logger.info(
            "VetCareApp initialized (env=%s, slot_min=%d)",
            self.config.env,
            self.config.slot_minutes,
        )

    def _seed_default_services(self) -> None:
        """Дополняет базовый справочник услуг клиники до 8 обязательных позиций."""
        existing_ids = {s.id for s in self.schedule_service.list_services(only_active=False)}
        defaults = [
            ServiceItem("srv_primary", "Первичный осмотр ветеринара", Decimal("1200.00"), 30),
            ServiceItem(
                "srv_vaccine", "Профилактическая вакцинация + ветпаспорт", Decimal("1800.00"), 30
            ),
            ServiceItem(
                "srv_consult", "Повторная консультация и коррекция лечения", Decimal("800.00"), 30
            ),
            ServiceItem("srv_diagnostics", "УЗИ и экспресс-диагностика", Decimal("2200.00"), 30),
            ServiceItem("srv_blood", "Забор крови и лабораторный анализ", Decimal("1500.00"), 30),
            ServiceItem("srv_dentistry", "Санация и УЗ-чистка зубов", Decimal("3500.00"), 30),
            ServiceItem("srv_surgery", "Малая хирургия и обработка ран", Decimal("2800.00"), 30),
            ServiceItem("srv_chipping", "Чипирование и регистрация в базе", Decimal("1600.00"), 30),
        ]
        for item in defaults:
            if item.id not in existing_ids:
                self.schedule_service.register_service(item, actor_role=UserRole.ADMIN)

    @property
    def current_user(self) -> User | None:
        """Возвращает текущего авторизованного пользователя или None."""
        return self._current_user

    def _require_auth(self) -> User:
        """Проверяет активную сессию и возвращает авторизованного пользователя."""
        if self._current_user is None or self._current_session is None:
            raise PermissionDeniedError("Операция запрещена: требуется вход в систему.")
        if not self.auth_service.is_session_valid(self._current_session.token):
            self.logout()
            raise PermissionDeniedError("Срок действия сессии истёк. Выполните повторный вход.")
        return self._current_user

    def login(self, email: str, password: str) -> AuthSession:
        """Выполняет вход пользователя и сохраняет контекст сессии."""
        session = self.auth_service.authenticate(
            email, password, ttl_minutes=self.config.session_ttl_minutes
        )
        self._current_session = session
        self._current_user = self.auth_service.get_user(session.user_id)
        return session

    def logout(self) -> None:
        """Завершает текущую сессию пользователя."""
        if self._current_session is not None:
            self.auth_service.logout(self._current_session.token)
        self._current_session = None
        self._current_user = None

    def shutdown(self) -> None:
        """Корректно завершает работу приложения и освобождает файловые ресурсы."""
        self.logout()
        if self._owns_storage and self.storage is not None:
            self.storage.close()
        logger.info("VetCareApp shutdown completed")
        close_logging()

    def register_owner(self, full_name: str, email: str, phone: str, password: str) -> User:
        """Регистрирует нового владельца питомца (публичная регистрация)."""
        return self.auth_service.register_user(
            full_name=full_name,
            email=email,
            phone=phone,
            password=password,
            role=UserRole.OWNER,
            actor_role=UserRole.GUEST,
        )

    def register_staff(
        self,
        full_name: str,
        email: str,
        phone: str,
        password: str,
        role: UserRole,
    ) -> User:
        """Регистрирует сотрудника клиники от имени текущего администратора."""
        actor = self._require_auth()
        return self.auth_service.register_user(
            full_name=full_name,
            email=email,
            phone=phone,
            password=password,
            role=role,
            actor_role=actor.role,
        )

    def list_services(self) -> list[ServiceItem]:
        """Возвращает активный перечень услуг клиники (доступно всем)."""
        return self.schedule_service.list_services(only_active=True)

    def list_vets(self) -> list[User]:
        """Возвращает список ветеринарных врачей клиники."""
        return self.auth_service.list_users_by_role(UserRole.VET)

    def add_pet(
        self,
        name: str,
        species: str,
        breed: str,
        birth_date: date,
        weight_kg: float,
        allergies: str = "",
        owner_id: str | None = None,
    ) -> PetCard:
        """Создаёт электронную карту питомца."""
        actor = self._require_auth()
        if actor.role not in (UserRole.OWNER, UserRole.ADMIN):
            raise PermissionDeniedError(
                "Создавать карты питомцев может только Владелец или Администратор."
            )
        target_owner = owner_id or actor.id
        owner_user = self.auth_service.get_user(target_owner)
        if owner_user.role != UserRole.OWNER:
            raise ValidationError(
                "Владельцем питомца может быть только пользователь с ролью OWNER."
            )
        return self.emkp_service.create_pet(
            owner_id=target_owner,
            name=name,
            species=species,
            breed=breed,
            birth_date=birth_date,
            weight_kg=weight_kg,
            actor_id=actor.id,
            actor_role=actor.role,
            allergies=allergies,
        )

    def update_pet_info(
        self,
        pet_id: str,
        weight_kg: float | None = None,
        allergies: str | None = None,
        breed: str | None = None,
    ) -> PetCard:
        """Обновляет анкету питомца в ЭМКП."""
        actor = self._require_auth()
        return self.emkp_service.update_pet_info(
            pet_id=pet_id,
            actor_id=actor.id,
            actor_role=actor.role,
            weight_kg=weight_kg,
            allergies=allergies,
            breed=breed,
        )

    def search_pets(self, query: str = "") -> list[PetCard]:
        """Ищет карты питомцев по кличке, виду или породе."""
        actor = self._require_auth()
        return self.emkp_service.search_pets(query=query, actor_role=actor.role)

    def get_pet_history(self, pet_id: str, today: date | None = None) -> dict:
        """Возвращает карту питомца, протоколы приёмов и график прививок."""
        actor = self._require_auth()
        return self.emkp_service.get_pet_history(
            pet_id=pet_id, actor_id=actor.id, actor_role=actor.role, today=today
        )

    def get_free_slots(
        self,
        vet_id: str,
        target_date: date,
        *,
        include_past: bool = False,
        now: datetime | None = None,
    ) -> list[datetime]:
        """Возвращает свободные слоты врача на выбранную дату."""
        self._require_auth()
        return self.schedule_service.get_free_slots(
            vet_id=vet_id, target_date=target_date, include_past=include_past, now=now
        )

    def book_appointment(
        self,
        pet_id: str,
        vet_id: str,
        service_id: str,
        scheduled_at: datetime,
        notes: str = "",
        *,
        allow_past: bool = False,
        now: datetime | None = None,
    ) -> Appointment:
        """Бронирует свободный слот приёма."""
        actor = self._require_auth()
        return self.schedule_service.book_appointment(
            pet_id=pet_id,
            vet_id=vet_id,
            service_id=service_id,
            scheduled_at=scheduled_at,
            actor_id=actor.id,
            actor_role=actor.role,
            notes=notes,
            allow_past=allow_past,
            now=now,
        )

    def confirm_appointment(self, appointment_id: str) -> Appointment:
        """Подтверждает запись на приём от имени администратора."""
        actor = self._require_auth()
        return self.schedule_service.confirm_appointment(appointment_id, actor_role=actor.role)

    def reschedule_appointment(
        self,
        appointment_id: str,
        new_dt: datetime,
        *,
        allow_past: bool = False,
        now: datetime | None = None,
    ) -> Appointment:
        """Переносит подтверждённую запись на другое свободное время."""
        actor = self._require_auth()
        return self.schedule_service.reschedule_appointment(
            appointment_id=appointment_id,
            new_dt=new_dt,
            actor_role=actor.role,
            allow_past=allow_past,
            now=now,
        )

    def cancel_appointment(self, appointment_id: str) -> Appointment:
        """Отменяет запись на приём с освобождением слота."""
        actor = self._require_auth()
        return self.schedule_service.cancel_appointment(
            appointment_id=appointment_id, actor_id=actor.id, actor_role=actor.role
        )

    def start_visit(self, appointment_id: str) -> Appointment:
        """Начинает приём пациента от имени врача."""
        actor = self._require_auth()
        return self.schedule_service.start_visit(
            appointment_id=appointment_id, vet_id=actor.id, actor_role=actor.role
        )

    def complete_visit(
        self,
        appointment_id: str,
        complaints: str,
        diagnosis: str,
        prescriptions: str,
    ) -> tuple[Appointment, MedicalRecord]:
        """Завершает приём и сохраняет протокол с назначениями в ЭМКП."""
        actor = self._require_auth()
        return self.schedule_service.complete_visit(
            appointment_id=appointment_id,
            vet_id=actor.id,
            actor_role=actor.role,
            complaints=complaints,
            diagnosis=diagnosis,
            prescriptions=prescriptions,
        )

    def add_vaccination(
        self,
        pet_id: str,
        vaccine_name: str,
        batch_series: str,
        administered_at: date,
        interval_days: int = 365,
    ) -> VaccinationRecord:
        """Регистрирует вакцинацию и рассчитывает следующую дату ревакцинации."""
        actor = self._require_auth()
        return self.emkp_service.add_vaccination(
            pet_id=pet_id,
            vet_id=actor.id,
            actor_role=actor.role,
            vaccine_name=vaccine_name,
            batch_series=batch_series,
            administered_at=administered_at,
            interval_days=interval_days,
        )

    def mark_no_show(self, appointment_id: str) -> Appointment:
        """Отмечает неявку клиента на приём."""
        actor = self._require_auth()
        return self.schedule_service.mark_no_show(appointment_id, actor_role=actor.role)

    def get_clinic_summary(self, today: date | None = None) -> dict:
        """Формирует сводные показатели работы клиники для персонала."""
        actor = self._require_auth()
        if actor.role not in (UserRole.ADMIN, UserRole.VET):
            raise PermissionDeniedError("Сводка клиники доступна только персоналу.")
        appointments = self.schedule_service.list_appointments()
        by_status = {status.value: 0 for status in AppointmentStatus}
        for appt in appointments:
            by_status[appt.status.value] += 1
        alerts = self.emkp_service.get_upcoming_vaccinations(today=today)
        return {
            "total_appointments": len(appointments),
            "by_status": by_status,
            "vets_count": len(self.list_vets()),
            "owners_count": len(self.auth_service.list_users_by_role(UserRole.OWNER)),
            "vaccine_alerts": len(alerts),
        }
