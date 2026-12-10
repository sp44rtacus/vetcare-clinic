"""Генератор отчёта по практической работе (День 9) в формате .docx."""

import sys
from pathlib import Path
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt

ROOT_DIR = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = Path(__file__).resolve().parent
for p in (str(ROOT_DIR), str(SCRIPTS_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

from generate_report import (  # noqa: E402
    add_body_paragraph,
    add_bullet,
    add_run,
    add_section_heading,
    add_styled_table,
    add_subsection_heading,
)
from generate_report_day2 import add_figure_caption  # noqa: E402


OUTPUT_PATH = ROOT_DIR / "docs" / "Отчет_День9_Ундун.docx"
SCREENSHOTS_DIR = ROOT_DIR / "docs" / "testing" / "screenshots"


def add_screenshot(doc: Document, filename: str, caption: str, width_cm: float = 16.5) -> None:
    """Вставляет реальный скриншот из docs/testing/screenshots/ с подписью."""
    img_path = SCREENSHOTS_DIR / filename
    if not img_path.is_file():
        raise FileNotFoundError(f"Screenshot not found: {img_path}")
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(str(img_path), width=Cm(width_cm))
    add_figure_caption(doc, caption)


def build_title_page_day9(doc: Document) -> None:
    """Формирует титульный лист отчёта по девятому дню практики."""
    for text in (
        "ДЕПАРТАМЕНТ ОБРАЗОВАНИЯ И НАУКИ",
        "ГОСУДАРСТВЕННОЕ БЮДЖЕТНОЕ ПРОФЕССИОНАЛЬНОЕ ОБРАЗОВАТЕЛЬНОЕ УЧРЕЖДЕНИЕ",
    ):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(4)
        add_run(p, text, size=12, bold=True)

    doc.add_paragraph().paragraph_format.space_before = Pt(48)

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_after = Pt(8)
    add_run(p_title, "ОТЧЕТ ПО ПРАКТИЧЕСКОЙ РАБОТЕ", size=16, bold=True)

    p_day = doc.add_paragraph()
    p_day.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_day.paragraph_format.space_after = Pt(28)
    add_run(
        p_day,
        "День 9. Проведение ручного тестирования программного проекта",
        size=13,
        bold=True,
    )

    p_topic_label = doc.add_paragraph()
    p_topic_label.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_topic_label.paragraph_format.space_after = Pt(6)
    add_run(p_topic_label, "Тема индивидуального программного проекта:", size=12)

    p_topic = doc.add_paragraph()
    p_topic.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_topic.paragraph_format.space_after = Pt(48)
    add_run(
        p_topic,
        "«Информационная система ветеринарной клиники\n"
        "(запись на приём, электронная карта питомца, график прививок и назначений) — VetCare»",
        size=13,
        bold=True,
    )

    meta_lines = [
        "Выполнил: студент группы ИСП 431",
        "Специальность: 09.02.07 «Информационные системы и программирование»",
        "Ундун С. А.",
        "",
        "Проверил: преподаватель",
        "Роман Владимирович",
    ]
    for line in meta_lines:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(4)
        add_run(p, line, size=12)

    doc.add_paragraph().paragraph_format.space_before = Pt(64)

    p_year = doc.add_paragraph()
    p_year.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_run(p_year, "2026 г.", size=12)

    doc.add_page_break()


def _add_bug_report_block(
    doc: Document,
    bug_id: str,
    title: str,
    description: str,
    steps: list[str],
    expected: str,
    actual: str,
    env: str,
    severity: str,
    priority: str,
    evidence: str,
) -> None:
    """Оформляет структурированный баг-репорт в отчёте."""
    add_subsection_heading(doc, f"{bug_id}. {title}")
    add_bullet(doc, description, bold_prefix="Описание проблемы: ")
    add_body_paragraph(doc, "", bold_prefix="Шаги воспроизведения:", space_after=2)
    for idx, step in enumerate(steps, start=1):
        add_body_paragraph(doc, f"{idx}. {step}", first_line_indent=0.5, space_after=2)
    add_bullet(doc, expected, bold_prefix="Ожидаемый результат: ")
    add_bullet(doc, actual, bold_prefix="Фактический результат: ")
    add_bullet(doc, env, bold_prefix="Окружение: ")
    add_bullet(doc, f"Severity: {severity} | Priority: {priority}", bold_prefix="Классификация: ")
    add_bullet(doc, evidence, bold_prefix="Доказательства: ")


def build_report_day9() -> None:
    """Создаёт полный .docx-отчёт по девятому дню практики."""
    doc = Document()

    for section in doc.sections:
        section.top_margin = Cm(2.0)
        section.bottom_margin = Cm(2.0)
        section.left_margin = Cm(2.5)
        section.right_margin = Cm(1.5)

    build_title_page_day9(doc)

    # 1. Цель и задачи
    add_section_heading(doc, "1. Цель и задачи работы")
    add_body_paragraph(
        doc,
        "Проведение функционального и нефункционального тестирования. Выполнение тест-кейсов, "
        "фиксация результатов, оформление баг-репортов и исправление критических дефектов.",
        bold_prefix="Тема дня: ",
    )
    add_body_paragraph(
        doc,
        "провести практическое ручное и негативное тестирование программного продукта «VetCare» "
        "по тест-кейсам, разработанным в 8-й день практики, зафиксировать фактические результаты, "
        "классифицировать обнаруженные реальные дефекты, устранить приоритетные ошибки в отдельной "
        "ветке Git и подтвердить качество повторным регрессионным тестированием.",
        bold_prefix="Цель работы: ",
    )

    # 2. Описание тестовой среды
    add_section_heading(doc, "2. Описание тестовой среды")
    add_styled_table(
        doc,
        ["Параметр среды", "Значение при тестировании"],
        [
            ["Операционная система", "Microsoft Windows 11"],
            ["Интерпретатор и инструменты", "Python 3.12.10, pytest 9.2.0, python-docx"],
            ["Базовая версия (коммит до правок)", "987ff48 (ветка main)"],
            ["Рабочая ветка исправлений", "fix/manual-testing (после ретеста слита в main)"],
            ["Способы запуска", "python src/vetcare/main.py --demo | python src/vetcare/main.py --interactive | API VetCareApp"],
            ["Хранилище и журнал", "In-memory репозитории модулей Auth/EMKP/Schedule, журнал application.log"],
            ["Тестовые учётные записи", "Админ: admin@vetcare.ru; Врач: sokolov@vetcare.ru; Владелец: new_owner@mail.ru / undun@mail.ru"],
            ["Тестовые питомцы и данные", "Барсик (Кот, 2022-05-10 / 2024-05-10, 4.4 кг), Мурка (Кошка, 3.6 кг), услуги srv_primary, srv_vaccine"],
        ],
        [5.5, 11.5],
    )
    add_screenshot(
        doc,
        "01_app_demo_run.png",
        "Рисунок 1 — Проверка исходной работоспособности приложения VetCare (режим --demo, сборка 987ff48)",
    )

    # 3. Выполнение тест-кейсов
    add_section_heading(doc, "3. Перечень выполненных тест-кейсов (TC-01–TC-18)")
    add_body_paragraph(
        doc,
        "Проверены все 18 тест-кейсов из docs/testing/TEST_CASES.md. Дата выполнения: 11.12.2026 "
        "(по графику практики 02.12.2026), исполнитель: Ундун С. А. На первичном прогоне сборки 987ff48 "
        "зафиксированы 14 Passed и 4 Failed (включая расширенные проверки типа даты, прав VET и CLI-слотов), "
        "Blocked = 0. После исправлений все 18 кейсов прошли успешно (18 Passed, 0 Failed).",
        first_line_indent=0.75,
    )
    add_styled_table(
        doc,
        ["ID", "Ожидаемый результат", "Фактический результат (первичный прогон)", "Статус (до / после)", "Комментарий"],
        [
            ["TC-01", "Регистрация владельца OWNER, INFO в логе", "[+] Зарегистрирован владелец: Ундун Сергей", "Passed / Passed", "Проверено в CLI"],
            ["TC-02", "Отказ при дубле email в верхнем регистре", "[ОШИБКА DUPLICATE_CONFLICT] при NEW_OWNER@mail.ru", "Passed / Passed", "Проверено в CLI"],
            ["TC-03", "Отклонение пробельного пароля и телефона 123", "Выброшено ValidationError", "Passed / Passed", "Валидация сработала"],
            ["TC-04", "Успешный вход в систему и активная сессия", "[+] Вход выполнен: Ундун Сергей", "Passed / Passed", "Меню сменилось"],
            ["TC-05", "Отказ при неверном пароле и истечении TTL", "AuthenticationError + is_session_valid() == False", "Passed / Passed", "Проверено (+61 мин)"],
            ["TC-06", "Блокировка ролей OWNER и Гость по RBAC", "Гость отклонён, но VET смог создать карту на себя", "Failed / Passed", "Дефект BUG-002"],
            ["TC-07", "Создание ЭМКП и обновление веса 4.4 / 4,5", "4.4 принято, но ввод 4,5 в CLI выдал [ОШИБКА ВВОДА]", "Passed* / Passed", "Улучшено в BUG-004"],
            ["TC-08", "Изоляция карт между двумя владельцами", "PermissionDeniedError (чужой питомец)", "Passed / Passed", "Доступ закрыт"],
            ["TC-09", "Отклонение NaN, bool, будущей даты и неверного типа", "datetime(2022,1,1,12,0) уронил код с TypeError", "Failed / Passed", "Дефект BUG-001"],
            ["TC-10", "NotFoundError при owner_id='ghost_owner_999'", "Выброшено NotFoundError", "Passed / Passed", "Контракт соблюдён"],
            ["TC-11", "Вывод свободных слотов и запись в CLI", "2-я запись в CLI упала с SLOT_CONFLICT на 10:00", "Failed / Passed", "Дефект BUG-004"],
            ["TC-12", "Анти-дубль слота и запрет 03:17 / 14:15", "SlotConflictError и ValidationError", "Passed / Passed", "Проверено в --demo"],
            ["TC-13", "PENDING -> CONFIRMED -> CANCELLED и освобождение", "Слот 11:30 успешно освободился и занят повторно", "Passed / Passed", "State Machine ОК"],
            ["TC-14", "NO_SHOW и запрет отмены COMPLETED", "NO_SHOW поставлен, отмена дала InvalidStatusTransitionError", "Passed / Passed", "Проверено"],
            ["TC-15", "Протокол осмотра и расчёт ревакцинации", "Принята прививка 2020-01-01 до рождения питомца 2024-05-10", "Failed / Passed", "Дефект BUG-003"],
            ["TC-16", "Поиск по кличке, статус soon и сводка клиники", "Барсик найден, vaccine_alerts=1, COMPLETED=1", "Passed / Passed", "Проверено"],
            ["TC-17", "Маскировка секретов в application.log", "Пароли/токены скрыты (***REDACTED***), путь скрыт", "Passed / Passed", "Безопасность ОК"],
            ["TC-18", "Устойчивость CLI при 99, abc, pet_999, 0", "Выведены понятные ошибки, код возврата 0", "Passed / Passed", "Проверено в CLI"],
        ],
        [1.4, 4.3, 5.2, 2.7, 3.4],
    )
    add_screenshot(
        doc,
        "02_manual_cli_tc_run.png",
        "Рисунок 2 — Интерактивный ручной прогон тест-кейсов TC-01, TC-02, TC-04, TC-06, TC-07 и TC-18 в CLI",
    )

    # 4. Негативное тестирование
    add_section_heading(doc, "4. Результаты негативного тестирования (8 сценариев)")
    add_styled_table(
        doc,
        ["ID", "Ситуация и исходные условия", "Действия пользователя", "Ожидаемое поведение", "Фактический результат"],
        [
            ["NS-01", "Пустое обязательное поле", "Передача '' в кличку add_pet()", "ValidationError, отказ", "Passed (VALIDATION_ERROR)"],
            ["NS-02", "Некорректный формат данных", "Ввод bad-email и телефона '123'", "ValidationError", "Passed (VALIDATION_ERROR)"],
            ["NS-03", "Сверхдлинная строка (>300 симв.)", "Передача allergies='А'*301", "ValidationError о длине", "Passed (VALIDATION_ERROR)"],
            ["NS-04", "Отрицательное число", "Ввод веса -5.0 кг", "ValidationError о диапазоне", "Passed (0.01..200.0)"],
            ["NS-05", "Повторная отправка операции", "Повторная бронь занятого слота 14:00", "SlotConflictError", "Passed (SLOT_CONFLICT)"],
            ["NS-06", "Доступ к несуществующей записи", "Вызов get_pet_history('pet_missing_999')", "NotFoundError", "Passed (NOT_FOUND)"],
            ["NS-07", "Операция без необходимых прав", "OWNER вызывает confirm_appointment()", "PermissionDeniedError", "Passed (PERMISSION_DENIED)"],
            ["NS-08", "Недоступность файлового ресурса", "Передача каталога 'docs' в setup_logging()", "StorageError без утечки пути", "Passed (STORAGE_ERROR)"],
        ],
        [1.4, 3.8, 4.0, 3.9, 3.9],
    )

    # 5. Обнаруженные дефекты и классификация
    add_section_heading(doc, "5. Обнаруженные дефекты и классификация (Severity и Priority)")
    add_body_paragraph(
        doc,
        "При ручном и углублённом тестировании сборки 987ff48 обнаружены 5 реальных дефектов "
        "(ни одна ошибка не выдумывалась искусственно). Дефекты распределены по серьёзности "
        "(Critical, Major, Minor, Trivial) и приоритету (High, Medium, Low):",
        first_line_indent=0.75,
    )
    add_styled_table(
        doc,
        ["ID", "Дефект", "Severity", "Priority", "Обоснование присвоенных категорий"],
        [
            [
                "BUG-001",
                "Необработанный TypeError при передаче datetime вместо date в валидатор дат",
                "Critical",
                "High",
                "Вызывает неперехваченное падение приложения на уровне ядра (не ValidationError); чинится в первую очередь.",
            ],
            [
                "BUG-002",
                "Сотрудники VET и ADMIN могут создать карту питомца на самих себя",
                "Critical",
                "High",
                "Нарушает фундаментальное правило целостности ролей RBAC и создаёт некорректные связи владельцев.",
            ],
            [
                "BUG-003",
                "Допускается вакцинация раньше рождения питомца и дата рождения 1800-01-01",
                "Major",
                "High",
                "Искажает хронологическую достоверность медицинских данных ЭМКП без падения процесса.",
            ],
            [
                "BUG-004",
                "Зашитый слот 10:00 в CLI (пункт 5), сбой на весе 4,5 и поздняя проверка прав Гостя",
                "Major",
                "Medium",
                "Мешает повторной записи в CLI и локальному вводу веса, однако сервисный слой через API работает исправно.",
            ],
            [
                "BUG-005",
                "Дублирование get_logger() в main.py и логики в update_pet_weight()",
                "Minor",
                "Low",
                "На функциональность не влияет, снижает сопровождаемость и нарушает DRY из CODING_STANDARDS.md.",
            ],
        ],
        [1.5, 5.2, 2.0, 2.0, 6.3],
    )

    # 6. Детальные баг-репорты
    add_section_heading(doc, "6. Баг-репорты (BUG_REPORTS.md)")
    bugs = [
        (
            "BUG-001",
            "Падение приложения с TypeError при передаче datetime вместо date",
            "В Python datetime наследуется от date, поэтому isinstance(birth_date, date) пропускает datetime и падает на сравнении birth_date > ref_today.",
            [
                "Авторизоваться как OWNER (undun@mail.ru).",
                "Вызвать app.add_pet('Рекс', 'Собака', 'Овчарка', datetime(2022, 1, 1, 12, 0), 12.0).",
            ],
            "Система выбрасывает контролируемое исключение ValidationError.",
            "Возникает необработанное исключение TypeError: can't compare datetime.datetime to datetime.date.",
            "VetCare сборка 987ff48, Windows 11, Python 3.12.10, emkp/validation.py.",
            "Critical",
            "High",
            "Скриншот 03_bugs_reproduction.png и автотест test_bug_001.",
        ),
        (
            "BUG-002",
            "Нарушение инварианта владельца в add_pet() для ролей VET и ADMIN",
            "VetCareApp.add_pet() проверял роль владельца только при target_owner != actor.id, а EmkpService блокировал только GUEST.",
            [
                "Авторизоваться как ветеринарный врач (vet@vetcare.ru).",
                "Вызвать app.add_pet('КартаВрача', 'Кот', 'Сфинкс', date(2022, 5, 5), 3.2) без owner_id.",
            ],
            "Операция отклоняется (PermissionDeniedError для VET / ValidationError для ADMIN).",
            "Карта создана с owner_id врача (pet.owner_id == vet.id).",
            "VetCare сборка 987ff48, Windows 11, Python 3.12.10, src/vetcare/app.py, emkp/service.py.",
            "Critical",
            "High",
            "Скриншот 03_bugs_reproduction.png и test_bug_002.",
        ),
        (
            "BUG-003",
            "Приём прививки с датой раньше рождения питомца и аномальной даты 1800-01-01",
            "EmkpService.add_vaccination() не сверял administered_at с pet.birth_date, а validate_pet_input() не ограничивал нижний год рождения.",
            [
                "Создать карту питомца Барсик с birth_date = date(2024, 5, 10).",
                "От имени VET вызвать add_vaccination(pet.id, 'Мультифел-4', 'MF-01', date(2020, 1, 1)).",
            ],
            "Выброшено ValidationError о нарушении хронологии.",
            "Вакцинация за 2020-01-01 успешно сохранена для питомца 2024 года рождения.",
            "VetCare сборка 987ff48, Windows 11, Python 3.12.10, emkp/validation.py и service.py.",
            "Major",
            "High",
            "Скриншот 03_bugs_reproduction.png и test_bug_003.",
        ),
        (
            "BUG-004",
            "Ограничения CLI: фиксированный слот 10:00, сбой на 4,5 и поздняя проверка прав Гостя",
            "В пункте 5 CLI жёстко использовалось 10:00 без выбора из свободных слотов; вес с запятой 4,5 не парсился; Гость вводил ID до ошибки прав.",
            [
                "В --interactive войти как OWNER и создать двух питомцев (попытка ввести вес 4,5 -> ошибка).",
                "Дважды подряд выбрать пункт 5 (Запись на приём).",
            ],
            "Вес 4,5 принимается, а пункт 5 предлагает свободные слоты на день.",
            "На второй записи CLI падает в [ОШИБКА SLOT_CONFLICT]: Слот 10:00 уже занят.",
            "VetCare сборка 987ff48, CLI src/vetcare/main.py.",
            "Major",
            "Medium",
            "Скриншот 02_manual_cli_tc_run.png и вывод повторной проверки.",
        ),
        (
            "BUG-005",
            "Дублирование инициализации логгера и метода update_pet_weight()",
            "Две одинаковые строки logger = get_logger('vetcare.main') в main.py (строки 21 и 24) и дубль проверок в update_pet_weight().",
            [
                "Проверить исходный код src/vetcare/main.py и src/vetcare/modules/emkp/service.py.",
            ],
            "Отсутствие дублирования кода согласно CODING_STANDARDS.md.",
            "Дубликат инициализации логгера и копия проверок в update_pet_weight().",
            "VetCare сборка 987ff48, src/vetcare/main.py, service.py.",
            "Minor",
            "Low",
            "Скриншот 04_code_diff_fixes.png.",
        ),
    ]
    for b in bugs:
        _add_bug_report_block(doc, *b)
    add_screenshot(
        doc,
        "03_bugs_reproduction.png",
        "Рисунок 3 — Доказательства воспроизведения реальных дефектов BUG-001, BUG-002 и BUG-003 до исправления",
    )

    # 7. Процесс исправления
    add_section_heading(doc, "7. Процесс исправления ошибок в ветке fix/manual-testing")
    add_bullet(
        doc,
        "В src/vetcare/modules/emkp/validation.py добавлена функция _ensure_pure_date() (проверяет isinstance(value, date) and not isinstance(value, datetime)), ограничение возраста 50 лет и сверка administered_at >= birth_date в calculate_next_due_date().",
        bold_prefix="Исправление BUG-001 и BUG-003: ",
    )
    add_bullet(
        doc,
        "В src/vetcare/app.py и emkp/service.py введено требование: создавать карты может только OWNER или ADMIN, а итоговый owner_user обязан иметь роль UserRole.OWNER.",
        bold_prefix="Исправление BUG-002: ",
    )
    add_bullet(
        doc,
        "В src/vetcare/main.py добавлен _parse_weight_input() (замена ',' на '.'), ранняя проверка прав Гостя и вывод свободных слотов с выбором времени в пункте 5.",
        bold_prefix="Исправление BUG-004: ",
    )
    add_bullet(
        doc,
        "Удалён дубль logger = get_logger('vetcare.main') в main.py, а EmkpService.update_pet_weight() переведён на делегирование в update_pet_info().",
        bold_prefix="Исправление BUG-005: ",
    )
    add_screenshot(
        doc,
        "04_code_diff_fixes.png",
        "Рисунок 4 — Фрагмент изменений кода (git diff -- src/) при устранении дефектов в ветке fix/manual-testing",
    )

    # 8. Повторное и регрессионное тестирование
    add_section_heading(doc, "8. Результаты повторного и регрессионного тестирования")
    add_body_paragraph(
        doc,
        "После внесения правок добавлены 5 автоматизированных регрессионных тестов в "
        "tests/test_manual_testing_fixes_day9.py, повторно проверены все затронутые сценарии и "
        "выполнен полный регрессионный прогон всех 38 тестов pytest (38 passed, 0 failed).",
        first_line_indent=0.75,
    )
    add_styled_table(
        doc,
        ["ID дефекта", "Внесённое исправление", "Повторная проверка", "Результат"],
        [
            ["BUG-001", "Добавлен _ensure_pure_date() и порог возраста 50 лет", "TC-09 + test_bug_001", "Passed"],
            ["BUG-002", "Усилена проверка прав OWNER/ADMIN и роли владельца", "TC-06 + test_bug_002", "Passed"],
            ["BUG-003", "Проверка хронологии administered_at >= pet.birth_date", "TC-15 + test_bug_003", "Passed"],
            ["BUG-004", "Поддержка 4,5 в весе, вывод слотов и ранняя проверка прав в CLI", "TC-07, TC-11 + test_bug_004", "Passed"],
            ["BUG-005", "Удаление дубля логгера и делегирование update_pet_weight()", "Код-ревью + test_bug_005", "Passed"],
        ],
        [2.2, 7.8, 4.4, 2.6],
    )
    add_screenshot(
        doc,
        "05_retest_and_pytest_pass.png",
        "Рисунок 5 — Успешное повторное прохождение исправленных кейсов и регрессия pytest",
    )

    # 9. Git и документация
    add_section_heading(doc, "9. Фиксация в Git и оформление документации")
    add_bullet(
        doc,
        "Вся тестовая документация собрана в каталоге docs/testing/ (включая TEST_EXECUTION_REPORT.md, BUG_REPORTS.md и screenshots/).",
        bold_prefix="Структура docs/testing/: ",
    )
    add_bullet(
        doc,
        "Исправления закоммичены в ветку fix/manual-testing (1b3c7e0: test: perform manual testing and fix defects) и объединены с веткой main (https://github.com/sp44rtacus/vetcare-clinic).",
        bold_prefix="Работа с веткой в Git: ",
    )
    add_screenshot(
        doc,
        "06_git_history_day9.png",
        "Рисунок 6 — История ветвления fix/manual-testing и слияния исправлений в ветку main",
    )

    # 10. Контрольные вопросы
    add_section_heading(doc, "10. Ответы на контрольные вопросы")
    qa_list = [
        (
            "1. Чем фактический результат отличается от ожидаемого?",
            "Ожидаемый результат определяется заранее в спецификации и тест-кейсе (как система ДОЛЖНА сработать), а фактический — то, что приложение реально выдало или сделало при выполнении шагов проверки.",
        ),
        (
            "2. Что означает статус Failed?",
            "Статус Failed означает, что в ходе выполнения тест-кейса обнаружено расхождение между ожидаемым и фактическим результатами (найден дефект).",
        ),
        (
            "3. Чем Severity отличается от Priority?",
            "Severity (серьёзность) характеризует техническое влияние дефекта на работоспособность и данные системы, а Priority (приоритет) определяет бизнес-срочность и очередность его исправления разработчиком.",
        ),
        (
            "4. Какие дефекты считаются критическими?",
            "Critical — это дефекты, вызывающие аварийное падение системы, необработанные исключения в ядре, потерю/искажение критически важных данных или обход ролевой модели безопасности (как BUG-001 и BUG-002).",
        ),
        (
            "5. Для чего нужны шаги воспроизведения ошибки?",
            "Чёткие пошаговые действия позволяют разработчику точно и быстро повторить сбой в своей среде и убедиться в его исчезновении после исправления.",
        ),
        (
            "6. Что такое регрессионное тестирование?",
            "Повторное выполнение существующих тестов после правок кода, направленное на проверку того, что новые изменения и багфиксы не сломали ранее работавший функционал.",
        ),
        (
            "7. Почему после исправления ошибки необходимо повторно выполнять тест-кейс?",
            "Чтобы фактически подтвердить (Retest), что дефект действительно устранился на целевых данных, а не остался скрытым или частично исправленным.",
        ),
        (
            "8. Можно ли считать приложение полностью протестированным после успешного выполнения 15 тестов?",
            "Нет. 15 тест-кейсов проверяют лишь ключевые сценарии и риски; исчерпывающее тестирование всех комбинаций данных и окружений невозможно, кроме того часть модулей (веб-роутеры, БД) в VetCare ещё предстоит подключить.",
        ),
        (
            "9. Почему нельзя придумывать баг-репорты ради выполнения количественного требования?",
            "Выдуманные баги искажают реальную картину качества продукта, тратят время команды на фиктивные задачи и подрывают доверие к тестовой отчётности.",
        ),
        (
            "10. Какие доказательства необходимо приложить к баг-репорту?",
            "Скриншоты работы или ошибки, полный текст сообщения/трассировки, фрагменты журналов (application.log), тестовые входные данные и параметры окружения.",
        ),
    ]
    for q, a in qa_list:
        add_body_paragraph(doc, "", bold_prefix=q, space_after=2)
        add_body_paragraph(doc, a, bold_prefix="Ответ: ", first_line_indent=0.5, space_after=6)

    # 11. Итоговые выводы
    add_section_heading(doc, "11. Итоговые выводы")
    add_body_paragraph(
        doc,
        "В ходе девятого дня практики выполнено полноценное ручное и негативное тестирование "
        "информационной системы «VetCare» (18 тест-кейсов TC-01..TC-18 и 8 негативных проверок NS-01..NS-08). "
        "Обнаружены и задокументированы 5 реальных дефектов (BUG-001..BUG-005), два из которых относились "
        "к категории Critical (TypeError на datetime и создание карты сотрудником на себя). Все 5 дефектов "
        "устранены в отдельной ветке fix/manual-testing, подтверждены повторным ручным тестированием и "
        "полным прогоном 38 регрессионных автотестов pytest (38/38 passed), а документация TEST_EXECUTION_REPORT.md, "
        "BUG_REPORTS.md и скриншоты сохранены в docs/testing/ и объединены с веткой main.",
        first_line_indent=0.75,
    )

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUTPUT_PATH))
    print(f"Saved Day 9 report to: {OUTPUT_PATH}")


if __name__ == "__main__":
    build_report_day9()
