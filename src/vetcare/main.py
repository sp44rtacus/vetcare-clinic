"""Демонстрационный запуск взаимодействия программных модулей системы VetCare."""

from datetime import date, datetime, time

from vetcare.domain.entities import UserRole
from vetcare.modules.auth.service import AuthService
from vetcare.modules.emkp.service import EmkpService
from vetcare.modules.schedule.service import ScheduleService


def run_demo() -> None:
    """Выполняет сквозной сценарий работы модулей Auth, EMKP и Schedule."""
    print("=" * 72)
    print("Запуск программных модулей информационной системы «VetCare»")
    print("=" * 72)

    auth = AuthService()
    emkp = EmkpService()
    schedule = ScheduleService(auth_service=auth, emkp_service=emkp)

    # 1. Модуль Auth: регистрация участников и вход
    print("\n[1] Модуль аутентификации и RBAC (AuthService):")
    admin = auth.register_user(
        "Смирнова Анна Петровна", "admin@vetcare.ru", "+79990000001", "admin123",
        role=UserRole.ADMIN, actor_role=UserRole.ADMIN,
    )
    vet = auth.register_user(
        "Соколов Игорь Дмитриевич", "sokolov@vetcare.ru", "+79990000002", "vetpass123",
        role=UserRole.VET, actor_role=UserRole.ADMIN,
    )
    owner = auth.register_user(
        "Ундун Сергей Алексеевич", "undun@example.ru", "+79991112233", "ownerpass123",
    )
    session = auth.authenticate("undun@example.ru", "ownerpass123")
    print(f"  + Администратор и врач созданы: {admin.full_name}, {vet.full_name}")
    print(f"  + Владелец вошёл в систему: {owner.full_name} (токен: {session.token[:12]}...)")

    # 2. Модуль EMKP: создание электронной карты питомца
    print("\n[2] Модуль электронных карт питомцев (EmkpService):")
    pet = emkp.create_pet(
        owner_id=owner.id,
        name="Барсик",
        species="Кот",
        breed="Британская короткошёрстная",
        birth_date=date(2022, 5, 10),
        weight_kg=4.6,
        actor_id=owner.id,
        actor_role=owner.role,
        allergies="Нет",
    )
    print(f"  + Создана ЭМКП [{pet.id}]: {pet.name} ({pet.species}, {pet.weight_kg} кг)")

    # 3. Модуль Schedule: расписание, запись и приём
    print("\n[3] Модуль расписания и записи на приём (ScheduleService):")
    visit_day = date(2026, 9, 25)
    free_slots = schedule.get_free_slots(vet.id, visit_day)
    target_slot = datetime.combine(visit_day, time(hour=14, minute=0))
    print(f"  + Доступно слотов на {visit_day}: {len(free_slots)} (выбран: {target_slot.strftime('%H:%M')})")

    appt = schedule.book_appointment(
        pet_id=pet.id, vet_id=vet.id, service_id="srv_primary",
        scheduled_at=target_slot, actor_id=owner.id, actor_role=owner.role,
        notes="Плановый осмотр и ежегодная прививка",
    )
    print(f"  + Создана заявка [{appt.id}]: статус {appt.status.value}")

    appt = schedule.confirm_appointment(appt.id, actor_role=admin.role)
    appt = schedule.start_visit(appt.id, vet_id=vet.id, actor_role=vet.role)
    appt, med_rec = schedule.complete_visit(
        appointment_id=appt.id,
        vet_id=vet.id,
        actor_role=vet.role,
        complaints="Плановый профилактический визит",
        diagnosis="Клинически здоров",
        prescriptions="Наблюдение 24 часа после вакцинации",
    )
    vac = emkp.add_vaccination(
        pet_id=pet.id,
        vet_id=vet.id,
        actor_role=vet.role,
        vaccine_name="Мультифел-4",
        batch_series="MF-2026-09",
        administered_at=visit_day,
        interval_days=365,
    )
    print(f"  + Приём завершён: статус {appt.status.value}, диагноз: «{med_rec.diagnosis}»")
    print(f"  + Внесена вакцинация: {vac.vaccine_name}, следующая ревакцинация: {vac.next_due_date}")
    print("=" * 72)
    print("Все три модуля отработали штатно и согласованно.")


if __name__ == "__main__":
    run_demo()
