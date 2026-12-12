"""Интеграционные тесты единого приложения VetCareApp и точки входа (День 5)."""

from datetime import date, datetime, time, timedelta

import pytest

from config.settings import AppConfig
from vetcare.app import VetCareApp
from vetcare.domain.entities import AppointmentStatus, UserRole
from vetcare.domain.exceptions import PermissionDeniedError, SlotConflictError
from vetcare.main import main


@pytest.fixture
def integrated_app() -> VetCareApp:
    """Возвращает настроенный фасад VetCareApp с админом и врачом."""
    cfg = AppConfig(pbkdf2_iterations=10_000, session_ttl_minutes=60)
    app = VetCareApp(config=cfg)
    app.auth_service.register_user(
        "Админ Системы", "admin@vet.ru", "+79001111111", "admin123",
        role=UserRole.ADMIN, actor_role=UserRole.ADMIN,
    )
    app.login("admin@vet.ru", "admin123")
    app.register_staff("Доктор Петров", "vet@vet.ru", "+79002222222", "vet12345", UserRole.VET)
    app.logout()
    return app


def test_scenario_1_initialization_and_di(integrated_app: VetCareApp) -> None:
    """Сценарий 1: загрузка конфигурации, связывание модулей и каталог услуг."""
    services = integrated_app.list_services()
    assert len(services) >= 8
    assert {"srv_primary", "srv_vaccine", "srv_consult"}.issubset({s.id for s in services})
    assert len(integrated_app.list_vets()) == 1


def test_scenario_2_auth_session_ttl_and_rbac(integrated_app: VetCareApp) -> None:
    """Сценарий 2: регистрация владельца, вход, проверка TTL и выход."""
    owner = integrated_app.register_owner("Иванов Иван", "ivan@mail.ru", "+79003333333", "pass123")
    session = integrated_app.login("ivan@mail.ru", "pass123")
    assert integrated_app.current_user is not None
    assert integrated_app.current_user.id == owner.id
    assert integrated_app.auth_service.is_session_valid(session.token) is True

    # Проверка истечения TTL сессии
    expired_time = session.created_at + timedelta(minutes=61)
    assert integrated_app.auth_service.is_session_valid(session.token, now=expired_time) is False

    # Запрет создания врача из-под роли OWNER
    with pytest.raises(PermissionDeniedError):
        integrated_app.register_staff("Фейк", "f@vet.ru", "+7900", "pass123", UserRole.VET)

    integrated_app.logout()
    assert integrated_app.current_user is None
    with pytest.raises(PermissionDeniedError):
        integrated_app.add_pet("Тузик", "Собака", "Мопс", date(2023, 1, 1), 6.0)


def test_scenario_3_emkp_create_and_update(integrated_app: VetCareApp) -> None:
    """Сценарий 3: создание и редактирование электронной карты питомца."""
    integrated_app.register_owner("Анна", "anna@mail.ru", "+79004444444", "pass123")
    integrated_app.login("anna@mail.ru", "pass123")
    pet = integrated_app.add_pet("Кеша", "Попугай", "Волнистый", date(2024, 2, 1), 0.05)
    updated = integrated_app.update_pet_info(pet.id, weight_kg=0.06, allergies="Цитрусовые")
    assert updated.weight_kg == 0.06
    assert updated.allergies == "Цитрусовые"


def test_scenario_4_booking_conflict_confirm_reschedule(integrated_app: VetCareApp) -> None:
    """Сценарий 4: запись на приём, конфликт слотов, подтверждение и перенос."""
    vet = integrated_app.list_vets()[0]
    integrated_app.register_owner("Ольга", "olga@mail.ru", "+79005555555", "pass123")
    integrated_app.login("olga@mail.ru", "pass123")
    pet = integrated_app.add_pet("Марта", "Кошка", "Шотландская", date(2021, 5, 1), 3.8)

    day = date.today() + timedelta(days=5)
    slot_10 = datetime.combine(day, time(10, 0))
    slot_11 = datetime.combine(day, time(11, 0))

    appt = integrated_app.book_appointment(pet.id, vet.id, "srv_primary", slot_10)
    with pytest.raises(SlotConflictError):
        integrated_app.book_appointment(pet.id, vet.id, "srv_primary", slot_10)

    integrated_app.login("admin@vet.ru", "admin123")
    appt = integrated_app.confirm_appointment(appt.id)
    appt = integrated_app.reschedule_appointment(appt.id, slot_11)
    assert appt.status == AppointmentStatus.CONFIRMED
    assert appt.scheduled_at == slot_11


def test_scenario_5_visit_vaccination_alerts_and_summary(integrated_app: VetCareApp) -> None:
    """Сценарий 5: проведение приёма, вакцинация, история и сводка клиники."""
    vet = integrated_app.list_vets()[0]
    integrated_app.register_owner("Максим", "max@mail.ru", "+79006666666", "pass123")
    integrated_app.login("max@mail.ru", "pass123")
    pet = integrated_app.add_pet("Бим", "Собака", "Бигль", date(2020, 4, 10), 11.5)

    visit_day = date.today() + timedelta(days=5)
    appt = integrated_app.book_appointment(
        pet.id, vet.id, "srv_vaccine", datetime.combine(visit_day, time(12, 0))
    )
    integrated_app.login("admin@vet.ru", "admin123")
    integrated_app.confirm_appointment(appt.id)

    integrated_app.login("vet@vet.ru", "vet12345")
    integrated_app.start_visit(appt.id)
    completed, med_rec = integrated_app.complete_visit(
        appt.id, "Плановый осмотр", "Здоров", "Повтор через год"
    )
    vac = integrated_app.add_vaccination(
        pet.id, "Нобивак RL", "NB-99", visit_day, interval_days=365
    )
    assert completed.status == AppointmentStatus.COMPLETED
    assert med_rec.diagnosis == "Здоров"
    assert vac.next_due_date == visit_day + timedelta(days=365)

    summary = integrated_app.get_clinic_summary(today=vac.next_due_date - timedelta(days=10))
    assert summary["total_appointments"] == 1
    assert summary["by_status"]["COMPLETED"] == 1
    assert summary["vaccine_alerts"] == 1


def test_no_show_lifecycle_and_filtering(integrated_app: VetCareApp) -> None:
    """Проверяет отметку неявки NO_SHOW и фильтрацию расписания."""
    vet = integrated_app.list_vets()[0]
    integrated_app.register_owner("Кирилл", "kirill@mail.ru", "+79007777777", "pass123")
    integrated_app.login("kirill@mail.ru", "pass123")
    pet = integrated_app.add_pet("Рыжик", "Кот", "Беспородный", date(2023, 6, 1), 4.1)
    future_day = date.today() + timedelta(days=6)
    appt = integrated_app.book_appointment(
        pet.id, vet.id, "srv_consult", datetime.combine(future_day, time(16, 0))
    )

    integrated_app.login("admin@vet.ru", "admin123")
    integrated_app.confirm_appointment(appt.id)
    no_show_appt = integrated_app.mark_no_show(appt.id)
    assert no_show_appt.status == AppointmentStatus.NO_SHOW
    filtered = integrated_app.schedule_service.list_appointments(
        vet_id=vet.id, target_date=future_day, status=AppointmentStatus.NO_SHOW
    )
    assert len(filtered) == 1


def test_entrypoint_demo_and_interactive_exit(monkeypatch) -> None:
    """Проверяет запуск единой точки входа в режимах --demo и --interactive."""
    assert main(["--demo"]) == 0
    inputs = iter(["1", "0"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))
    assert main(["--interactive"]) == 0
