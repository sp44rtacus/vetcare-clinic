"""Начальное заполнение демонстрационных данных для веб-интерфейса VetCare."""

from datetime import date, datetime, time, timedelta

from vetcare.app import VetCareApp
from vetcare.domain.entities import UserRole


def seed_web_demo_data(vet_app: VetCareApp) -> None:
    """Наполняет клинику стартовыми аккаунтами, ЭМКП, прививками и записями."""
    if vet_app.auth_service.list_users_by_role(UserRole.ADMIN):
        return

    auth = vet_app.auth_service
    emkp = vet_app.emkp_service
    sched = vet_app.schedule_service

    auth.register_user(
        "Смирнова Анна Петровна",
        "admin@vetcare.ru",
        "+79990000001",
        "admin123",
        role=UserRole.ADMIN,
        actor_role=UserRole.ADMIN,
    )
    vet1 = auth.register_user(
        "Соколов Игорь Дмитриевич",
        "sokolov@vetcare.ru",
        "+79990000002",
        "vetpass123",
        role=UserRole.VET,
        actor_role=UserRole.ADMIN,
    )
    vet2 = auth.register_user(
        "Орлова Елена Викторовна",
        "orlova@vetcare.ru",
        "+79990000003",
        "vetpass123",
        role=UserRole.VET,
        actor_role=UserRole.ADMIN,
    )

    owner1 = auth.register_user(
        "Петров Алексей Сергеевич",
        "petrov@vetcare.ru",
        "+79991112233",
        "owner123",
        role=UserRole.OWNER,
        actor_role=UserRole.GUEST,
    )
    owner2 = auth.register_user(
        "Кузнецова Мария Игоревна",
        "kuznetsova@vetcare.ru",
        "+79994445566",
        "owner123",
        role=UserRole.OWNER,
        actor_role=UserRole.GUEST,
    )

    barsik = emkp.create_pet(
        owner_id=owner1.id,
        name="Барсик",
        species="Кот",
        breed="Британская короткошёрстная",
        birth_date=date(2023, 5, 10),
        weight_kg=4.6,
        actor_id=owner1.id,
        actor_role=UserRole.OWNER,
        allergies="Куриный белок",
    )
    rex = emkp.create_pet(
        owner_id=owner1.id,
        name="Рекс",
        species="Собака",
        breed="Лабрадор",
        birth_date=date(2021, 8, 20),
        weight_kg=29.5,
        actor_id=owner1.id,
        actor_role=UserRole.OWNER,
        allergies="Нет",
    )
    molly = emkp.create_pet(
        owner_id=owner2.id,
        name="Молли",
        species="Собака",
        breed="Вельш-корги",
        birth_date=date(2022, 11, 4),
        weight_kg=11.2,
        actor_id=owner2.id,
        actor_role=UserRole.OWNER,
        allergies="Нет",
    )

    today = date.today()
    emkp.add_vaccination(
        pet_id=barsik.id,
        vet_id=vet1.id,
        actor_role=UserRole.VET,
        vaccine_name="Мультифел-4",
        batch_series="MF-2026-04",
        administered_at=today - timedelta(days=30),
    )
    emkp.add_vaccination(
        pet_id=rex.id,
        vet_id=vet2.id,
        actor_role=UserRole.VET,
        vaccine_name="Нобивак DHPPi + RL",
        batch_series="NB-2025-11",
        administered_at=today - timedelta(days=355),
    )
    emkp.add_vaccination(
        pet_id=molly.id,
        vet_id=vet2.id,
        actor_role=UserRole.VET,
        vaccine_name="Рабикан (бешенство)",
        batch_series="RB-2025-09",
        administered_at=today - timedelta(days=380),
    )

    tomorrow = today + timedelta(days=1)
    # Прошедший/завершённый приём (вчера в 14:00, чтобы в ЭМКП сразу была запись осмотра)
    past_dt = datetime.combine(today - timedelta(days=2), time(14, 0))
    done_appt = sched.book_appointment(
        pet_id=barsik.id,
        vet_id=vet1.id,
        service_id="srv_primary",
        scheduled_at=past_dt,
        actor_id=owner1.id,
        actor_role=UserRole.OWNER,
        notes="Плановый весенний осмотр",
        allow_past=True,
    )
    sched.confirm_appointment(done_appt.id, actor_role=UserRole.ADMIN)
    sched.start_visit(done_appt.id, vet_id=vet1.id, actor_role=UserRole.VET)
    sched.complete_visit(
        done_appt.id,
        vet_id=vet1.id,
        actor_role=UserRole.VET,
        complaints="Плановый чекап, снижение аппетита не отмечалось",
        diagnosis="Клинически здоров",
        prescriptions="Исключить куриный белок, витаминный курс 14 дней",
    )

    appt_confirmed = sched.book_appointment(
        pet_id=rex.id,
        vet_id=vet2.id,
        service_id="srv_vaccine",
        scheduled_at=datetime.combine(tomorrow, time(10, 0)),
        actor_id=owner1.id,
        actor_role=UserRole.OWNER,
        notes="Плановая ревакцинация Нобивак",
    )
    sched.confirm_appointment(appt_confirmed.id, actor_role=UserRole.ADMIN)

    sched.book_appointment(
        pet_id=molly.id,
        vet_id=vet1.id,
        service_id="srv_consult",
        scheduled_at=datetime.combine(tomorrow, time(11, 30)),
        actor_id=owner2.id,
        actor_role=UserRole.OWNER,
        notes="Консультация по рациону",
    )
