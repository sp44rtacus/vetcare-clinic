"""Единая точка входа (Single Entry Point) информационной системы VetCare."""

import argparse
from datetime import date, datetime, time
from pathlib import Path
import sys

SRC_DIR = Path(__file__).resolve().parent.parent
ROOT_DIR = SRC_DIR.parent
for path in (str(ROOT_DIR), str(SRC_DIR)):
    if path not in sys.path:
        sys.path.insert(0, path)

from config.settings import load_config  # noqa: E402
from vetcare.app import VetCareApp  # noqa: E402
from vetcare.domain.entities import UserRole  # noqa: E402
from vetcare.domain.exceptions import PermissionDeniedError, SlotConflictError, VetCareError  # noqa: E402
from vetcare.infrastructure.logger import close_logging, get_logger  # noqa: E402


logger = get_logger("vetcare.main")


def _parse_weight_input(raw_value: str) -> float:
    """Преобразует пользовательский ввод массы тела, поддерживая запятую и точку."""
    return float(raw_value.strip().replace(",", "."))


def _seed_initial_staff(app: VetCareApp) -> tuple:
    """Создаёт стартовых администратора и ветеринарного врача для работы клиники."""
    admin = app.auth_service.register_user(
        "Смирнова Анна Петровна",
        "admin@vetcare.ru",
        "+79990000001",
        "admin123",
        role=UserRole.ADMIN,
        actor_role=UserRole.ADMIN,
    )
    app.login("admin@vetcare.ru", "admin123")
    vet = app.register_staff(
        "Соколов Игорь Дмитриевич",
        "sokolov@vetcare.ru",
        "+79990000002",
        "vetpass123",
        role=UserRole.VET,
    )
    app.logout()
    return admin, vet


def run_e2e_integration_demo() -> None:
    """Выполняет автоматический сквозной прогон 5 интеграционных сценариев."""
    config = load_config()
    print("=" * 72)
    print(f"  {config.app_name} — Информационная система ветеринарной клиники")
    print(f"  Среда: {config.env} | Single Entry Point (src/vetcare/main.py)")
    print("=" * 72)

    # Сценарий 1: Инициализация приложения и DI
    print("\n[СЦЕНАРИЙ 1] Инициализация приложения и связывание модулей (DI):")
    app = VetCareApp(config=config)
    logger.info("Application started in E2E demo mode")
    services = app.list_services()
    print(f"  [+] Конфигурация загружена: DB={config.db_path.name}, слот={config.slot_minutes} мин")
    print(f"  [+] Модули Auth, EMKP и Schedule объединены в VetCareApp; услуг: {len(services)}")
    print("  [PASS] Статус сценария: ПРОЙДЕН")

    # Сценарий 2: Регистрация и авторизация (RBAC)
    print("\n[СЦЕНАРИЙ 2] Регистрация, вход в систему и проверка прав RBAC:")
    admin, vet = _seed_initial_staff(app)
    owner = app.register_owner(
        "Ундун Сергей Алексеевич", "undun@example.ru", "+79991112233", "ownerpass123"
    )
    session = app.login("undun@example.ru", "ownerpass123")
    print(f"  [+] Администратор и врач: {admin.full_name}, {vet.full_name}")
    print(f"  [+] Владелец вошёл: {owner.full_name} (токен: {session.token[:12]}...)")
    print("  [PASS] Статус сценария: ПРОЙДЕН")

    # Сценарий 3: Создание и обновление электронной карты питомца
    print("\n[СЦЕНАРИЙ 3] Создание и редактирование электронной карты питомца (ЭМКП):")
    pet = app.add_pet(
        name="Барсик",
        species="Кот",
        breed="Британская короткошёрстная",
        birth_date=date(2022, 5, 10),
        weight_kg=4.4,
        allergies="Нет",
    )
    pet = app.update_pet_info(pet.id, weight_kg=4.6, allergies="Чувствительность к курице")
    print(f"  [+] Создана и обновлена ЭМКП [{pet.id}]: {pet.name}, {pet.weight_kg} кг")
    print("  [PASS] Статус сценария: ПРОЙДЕН")

    # Сценарий 4: Онлайн-запись, защита от дубля, подтверждение и перенос
    print("\n[СЦЕНАРИЙ 4] Запись на приём, проверка накладок и управление в регистратуре:")
    visit_day = date(2026, 9, 25)
    free_slots = app.get_free_slots(vet.id, visit_day)
    slot_14 = datetime.combine(visit_day, time(hour=14, minute=0))
    slot_15 = datetime.combine(visit_day, time(hour=15, minute=0))
    appt = app.book_appointment(pet.id, vet.id, "srv_vaccine", slot_14, "Ежегодная прививка")
    print(f"  [+] Свободных слотов: {len(free_slots)} -> создана бронь [{appt.id}] ({appt.status.value})")
    try:
        app.book_appointment(pet.id, vet.id, "srv_vaccine", slot_14)
    except SlotConflictError as exc:
        print(f"  [+] Защита от двойного бронирования сработала: {exc}")
    app.login("admin@vetcare.ru", "admin123")
    appt = app.confirm_appointment(appt.id)
    appt = app.reschedule_appointment(appt.id, slot_15)
    print(f"  [+] Администратор подтвердил и перенёс визит на {appt.scheduled_at.strftime('%H:%M')}")
    print("  [PASS] Статус сценария: ПРОЙДЕН")

    # Сценарий 5: Приём врачом, назначения, вакцинация и получение истории/сводки
    print("\n[СЦЕНАРИЙ 5] Проведение приёма врачом, вакцинация и сводка клиники:")
    app.login("sokolov@vetcare.ru", "vetpass123")
    app.start_visit(appt.id)
    appt, med_rec = app.complete_visit(
        appt.id,
        complaints="Плановая вакцинация",
        diagnosis="Клинически здоров",
        prescriptions="Наблюдение 24 часа, щадящий режим",
    )
    vac = app.add_vaccination(pet.id, "Мультифел-4", "MF-2026-09", visit_day, interval_days=365)
    history = app.get_pet_history(pet.id, today=visit_day)
    summary = app.get_clinic_summary(today=visit_day)
    print(f"  [+] Визит [{appt.id}] завершён ({appt.status.value}); диагноз: «{med_rec.diagnosis}»")
    print(f"  [+] Прививка {vac.vaccine_name}, след. ревакцинация: {vac.next_due_date}")
    print(
        f"  [+] Сводка клиники: записей={summary['total_appointments']}, "
        f"COMPLETED={summary['by_status']['COMPLETED']}, осмотров в карте={len(history['medical_records'])}"
    )
    print("  [PASS] Статус сценария: ПРОЙДЕН")
    print("\n" + "=" * 72)
    print("  РЕЗУЛЬТАТ: Все 5 интеграционных сценариев выполнены успешно!")
    print("=" * 72)
    app.logout()
    logger.info("Application shutdown completed")


def _handle_cli_command(choice: str, app: VetCareApp) -> bool:
    """Выполняет выбранный пункт меню CLI; возвращает False при выходе."""
    if choice == "0":
        app.logout()
        logger.info("Application shutdown completed")
        print("Работа VetCare завершена корректно.")
        return False
    if choice == "1":
        for srv in app.list_services():
            print(f"  - [{srv.id}] {srv.title}: {srv.price} руб.")
        for vet in app.list_vets():
            print(f"  - Врач [{vet.id}] {vet.full_name}")
    elif choice == "2":
        name = input("ФИО: ")
        email = input("Email: ")
        phone = input("Телефон: ")
        pwd = input("Пароль (>=6 символов): ")
        user = app.register_owner(name, email, phone, pwd)
        print(f"[+] Зарегистрирован владелец: {user.full_name}")
    elif choice == "3":
        email = input("Email: ")
        pwd = input("Пароль: ")
        app.login(email, pwd)
        print(f"[+] Вход выполнен: {app.current_user.full_name}")
    elif choice == "4":
        name = input("Кличка: ")
        species = input("Вид (Кот/Собака): ")
        weight = _parse_weight_input(input("Вес (кг): "))
        pet = app.add_pet(name, species, "Без породы", date(2023, 1, 1), weight)
        print(f"[+] Создана карта [{pet.id}] для {pet.name}")
    elif choice == "5":
        if app.current_user is None:
            raise PermissionDeniedError("Операция запрещена: требуется вход в систему.")
        vets = app.list_vets()
        if not vets:
            print("[ОШИБКА]: В системе нет доступных ветеринарных врачей.")
            return True
        target_day = date.today()
        free_slots = app.get_free_slots(vets[0].id, target_day)
        if not free_slots:
            print("[ОШИБКА]: На сегодня свободных слотов не осталось.")
            return True
        preview_slots = ", ".join(s.strftime("%H:%M") for s in free_slots[:6])
        print(f"Доступные слоты на {target_day}: {preview_slots} ...")
        pet_id = input("ID питомца: ").strip()
        slot_str = input(f"Время ЧЧ:ММ (Enter для {free_slots[0].strftime('%H:%M')}): ").strip()
        if slot_str:
            parsed_time = datetime.strptime(slot_str, "%H:%M").time()
            slot = datetime.combine(target_day, parsed_time)
        else:
            slot = free_slots[0]
        appt = app.book_appointment(pet_id, vets[0].id, "srv_primary", slot)
        print(f"[+] Создана запись [{appt.id}] на {slot}")
    elif choice == "6":
        app.logout()
        print("Сессия закрыта.")
    else:
        logger.warning("Unknown CLI command entered: '%s'", choice)
        print("Неизвестная команда.")
    return True


def _execute_cli_action(choice: str, app: VetCareApp) -> bool:
    """Изолирует выполнение команды CLI, логируя ошибки и скрывая технические детали."""
    try:
        logger.debug("Executing CLI command '%s'", choice)
        return _handle_cli_command(choice, app)
    except VetCareError as err:
        logger.error("CLI domain error [%s]: %s", err.error_code, err.message)
        print(f"[ОШИБКА {err.error_code}]: {err.user_message}")
    except (ValueError, OverflowError, TypeError) as err:
        logger.warning("CLI input parsing error on command '%s': %s", choice, err)
        print("[ОШИБКА ВВОДА]: Некорректный числовой или текстовый формат данных.")
    except Exception:  # noqa: BLE001
        logger.critical("Unexpected failure on CLI command '%s'", choice, exc_info=True)
        print("[ОШИБКА]: Произошёл внутренний сбой операции. Подробности записаны в журнал.")
    return True


def run_interactive_cli() -> None:
    """Запускает интерактивное консольное меню для работы с VetCare."""
    app = VetCareApp()
    _seed_initial_staff(app)
    logger.info("Application started in interactive CLI mode")
    print("Интерактивный режим VetCare (тестовые учётные записи: admin@vetcare.ru / sokolov@vetcare.ru)")

    while True:
        user_label = app.current_user.full_name if app.current_user else "Гость"
        print(f"\n--- Меню [{user_label}] ---")
        print("1. Список услуг и врачей  2. Регистрация  3. Вход  4. Питомец  5. Запись  6. Выход  0. Закрыть")
        try:
            choice = input("Выберите действие > ").strip()
        except (EOFError, KeyboardInterrupt):
            app.logout()
            logger.info("Application shutdown completed (EOF/Interrupt)")
            print("\nРабота VetCare завершена.")
            break
        if not _execute_cli_action(choice, app):
            break


def main(argv: list[str] | None = None) -> int:
    """Точка входа приложения с глобальным перехватом ошибок и освобождением ресурсов."""
    parser = argparse.ArgumentParser(description="VetCare — Информационная система клиники")
    parser.add_argument("--interactive", action="store_true", help="Запуск интерактивного меню CLI")
    parser.add_argument("--demo", action="store_true", help="Запуск сквозной демонстрации (по умолчанию)")
    args = parser.parse_args(argv)

    try:
        if args.interactive:
            run_interactive_cli()
        else:
            run_e2e_integration_demo()
        return 0
    except Exception:  # noqa: BLE001
        logger.critical("Unhandled fatal application error in main()", exc_info=True)
        print("[КРИТИЧЕСКАЯ ОШИБКА]: Произошёл сбой приложения. Подробности записаны в журнал.")
        return 1
    finally:
        close_logging()


if __name__ == "__main__":
    raise SystemExit(main())
