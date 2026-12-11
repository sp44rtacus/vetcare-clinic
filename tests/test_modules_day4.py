"""Модульные и интеграционные тесты для 3 базовых модулей VetCare (День 4)."""

from datetime import date, datetime, time, timedelta

import pytest

from vetcare.domain.entities import AppointmentStatus, UserRole
from vetcare.domain.exceptions import (
    AuthenticationError,
    DuplicateError,
    InvalidStatusTransitionError,
    PermissionDeniedError,
    SlotConflictError,
    ValidationError,
)
from vetcare.modules.auth.service import AuthService
from vetcare.modules.emkp.service import EmkpService
from vetcare.modules.emkp.validation import get_vaccination_status
from vetcare.modules.schedule.service import ScheduleService


@pytest.fixture
def services():
    """Создаёт изолированный набор сервисов с предзаполненными ролями."""
    auth = AuthService(iterations=10_000)
    emkp = EmkpService()
    schedule = ScheduleService(auth_service=auth, emkp_service=emkp)

    admin = auth.register_user(
        "Админ Тест", "admin@vet.ru", "+79000000001", "secret12",
        role=UserRole.ADMIN, actor_role=UserRole.ADMIN,
    )
    vet = auth.register_user(
        "Доктор Айболит", "vet@vet.ru", "+79000000002", "secret12",
        role=UserRole.VET, actor_role=UserRole.ADMIN,
    )
    owner = auth.register_user(
        "Владелец Иван", "ivan@mail.ru", "+79000000003", "secret12",
    )
    other_owner = auth.register_user(
        "Владелец Пётр", "petr@mail.ru", "+79000000004", "secret12",
    )
    return {
        "auth": auth,
        "emkp": emkp,
        "schedule": schedule,
        "admin": admin,
        "vet": vet,
        "owner": owner,
        "other_owner": other_owner,
    }


def test_auth_login_success_and_wrong_password(services) -> None:
    """Проверяет успешную аутентификацию и отказ при неверном пароле."""
    auth: AuthService = services["auth"]
    session = auth.authenticate("ivan@mail.ru", "secret12")
    assert session.role == UserRole.OWNER
    assert len(session.token) > 16

    with pytest.raises(AuthenticationError):
        auth.authenticate("ivan@mail.ru", "wrong_pass")


def test_auth_duplicate_email_and_rbac_restriction(services) -> None:
    """Проверяет запрет дубля email и запрет создания врача без прав администратора."""
    auth: AuthService = services["auth"]
    with pytest.raises(DuplicateError):
        auth.register_user("Дубль", "ivan@mail.ru", "+79000000099", "secret12")

    with pytest.raises(PermissionDeniedError):
        auth.register_user(
            "Самозванец", "fake@vet.ru", "+79000000098", "secret12",
            role=UserRole.VET, actor_role=UserRole.OWNER,
        )


def test_emkp_create_pet_and_validation(services) -> None:
    """Проверяет создание ЭМКП, валидацию веса и изоляцию карт между владельцами."""
    emkp: EmkpService = services["emkp"]
    owner = services["owner"]
    other = services["other_owner"]

    pet = emkp.create_pet(
        owner_id=owner.id, name="Мурка", species="Кошка", breed="Сиамская",
        birth_date=date(2023, 3, 15), weight_kg=3.4,
        actor_id=owner.id, actor_role=owner.role,
    )
    assert pet.name == "Мурка"

    with pytest.raises(ValidationError):
        emkp.create_pet(
            owner_id=owner.id, name="Баг", species="Кот", breed="Нет",
            birth_date=date(2023, 1, 1), weight_kg=-1.5,
            actor_id=owner.id, actor_role=owner.role,
        )

    with pytest.raises(PermissionDeniedError):
        emkp.get_pet_history(pet.id, actor_id=other.id, actor_role=other.role)


def test_emkp_vaccination_calculation_and_due_status(services) -> None:
    """Проверяет расчёт даты ревакцинации и индикацию приближающихся сроков."""
    emkp: EmkpService = services["emkp"]
    owner = services["owner"]
    vet = services["vet"]

    pet = emkp.create_pet(
        owner_id=owner.id, name="Рекс", species="Собака", breed="Овчарка",
        birth_date=date(2021, 1, 1), weight_kg=24.0,
        actor_id=owner.id, actor_role=owner.role,
    )
    vac = emkp.add_vaccination(
        pet_id=pet.id, vet_id=vet.id, actor_role=vet.role,
        vaccine_name="Нобивак DHPPi", batch_series="NB-44",
        administered_at=date(2026, 1, 10), interval_days=365,
    )
    assert vac.next_due_date == date(2027, 1, 10)
    assert get_vaccination_status(vac.next_due_date, today=date(2027, 1, 1)) == "soon"
    assert get_vaccination_status(vac.next_due_date, today=date(2027, 1, 15)) == "overdue"


def test_schedule_double_booking_prevented_and_cancel_frees_slot(services) -> None:
    """Проверяет защиту от двойного бронирования и освобождение слота при отмене."""
    emkp: EmkpService = services["emkp"]
    schedule: ScheduleService = services["schedule"]
    owner = services["owner"]
    other = services["other_owner"]
    vet = services["vet"]

    pet1 = emkp.create_pet(
        owner_id=owner.id, name="Шарик", species="Собака", breed="Дворняга",
        birth_date=date(2020, 6, 1), weight_kg=12.0,
        actor_id=owner.id, actor_role=owner.role,
    )
    pet2 = emkp.create_pet(
        owner_id=other.id, name="Снежок", species="Кот", breed="Мейн-кун",
        birth_date=date(2021, 7, 1), weight_kg=7.0,
        actor_id=other.id, actor_role=other.role,
    )

    slot = datetime.combine(date.today() + timedelta(days=5), time(hour=10, minute=30))
    appt1 = schedule.book_appointment(
        pet_id=pet1.id, vet_id=vet.id, service_id="srv_1",
        scheduled_at=slot, actor_id=owner.id, actor_role=owner.role,
    )
    assert appt1.status == AppointmentStatus.PENDING

    with pytest.raises(SlotConflictError):
        schedule.book_appointment(
            pet_id=pet2.id, vet_id=vet.id, service_id="srv_1",
            scheduled_at=slot, actor_id=other.id, actor_role=other.role,
        )

    cancelled = schedule.cancel_appointment(appt1.id, actor_id=owner.id, actor_role=owner.role)
    assert cancelled.status == AppointmentStatus.CANCELLED

    # После отмены слот снова доступен
    appt2 = schedule.book_appointment(
        pet_id=pet2.id, vet_id=vet.id, service_id="srv_1",
        scheduled_at=slot, actor_id=other.id, actor_role=other.role,
    )
    assert appt2.status == AppointmentStatus.PENDING


def test_schedule_full_visit_lifecycle_and_reschedule(services) -> None:
    """Проверяет перенос подтверждённого визита, приём врача и сохранение протокола."""
    emkp: EmkpService = services["emkp"]
    schedule: ScheduleService = services["schedule"]
    admin = services["admin"]
    vet = services["vet"]
    owner = services["owner"]

    pet = emkp.create_pet(
        owner_id=owner.id, name="Том", species="Кот", breed="Сфинкс",
        birth_date=date(2022, 8, 20), weight_kg=3.9,
        actor_id=owner.id, actor_role=owner.role,
    )
    slot1 = datetime.combine(date.today() + timedelta(days=6), time(hour=11, minute=0))
    slot2 = datetime.combine(date.today() + timedelta(days=6), time(hour=12, minute=30))

    appt = schedule.book_appointment(
        pet_id=pet.id, vet_id=vet.id, service_id="srv_1",
        scheduled_at=slot1, actor_id=owner.id, actor_role=owner.role,
    )
    appt = schedule.confirm_appointment(appt.id, actor_role=admin.role)
    appt = schedule.reschedule_appointment(appt.id, slot2, actor_role=admin.role)
    assert appt.scheduled_at == slot2

    # Владелец не может завершить приём или перевести его в IN_PROGRESS
    with pytest.raises(PermissionDeniedError):
        schedule.start_visit(appt.id, vet_id=vet.id, actor_role=owner.role)

    appt = schedule.start_visit(appt.id, vet_id=vet.id, actor_role=vet.role)
    completed, med_rec = schedule.complete_visit(
        appointment_id=appt.id, vet_id=vet.id, actor_role=vet.role,
        complaints="Чихание", diagnosis="Ринит", prescriptions="Промывание носа 5 дней",
    )
    assert completed.status == AppointmentStatus.COMPLETED
    assert med_rec.diagnosis == "Ринит"

    with pytest.raises(InvalidStatusTransitionError):
        schedule.cancel_appointment(completed.id, actor_id=owner.id, actor_role=owner.role)
