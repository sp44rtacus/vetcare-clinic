"""Генератор отчёта по практической работе (День 4) в формате .docx."""

import sys
from pathlib import Path
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt, RGBColor

ROOT_DIR = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = Path(__file__).resolve().parent
for p in (str(ROOT_DIR), str(SCRIPTS_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

from generate_report import (  # noqa: E402
    add_body_paragraph,
    add_run,
    add_section_heading,
    add_styled_table,
    add_subsection_heading,
)
from generate_report_day2 import (  # noqa: E402
    add_code_block,
    add_figure_caption,
)


OUTPUT_PATH = ROOT_DIR / "docs" / "Отчет_День4_Ундун.docx"


def build_title_page_day4(doc: Document) -> None:
    """Формирует титульный лист отчёта по четвёртому дню практики."""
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
        "День 4. Организация структуры проекта, стандарты кодирования и реализация программных модулей",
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


def build_report_day4() -> None:
    """Создаёт полный .docx-отчёт по четвёртому дню практики."""
    doc = Document()

    for section in doc.sections:
        section.top_margin = Cm(2.0)
        section.bottom_margin = Cm(2.0)
        section.left_margin = Cm(2.5)
        section.right_margin = Cm(1.5)

    build_title_page_day4(doc)

    # Тема и цель
    add_section_heading(doc, "Тема и цель практической работы")
    add_body_paragraph(
        doc,
        "Подготовка архитектуры программного продукта к реализации. Создание структуры проекта, "
        "определение стандартов разработки и программная реализация первых модулей системы «VetCare».",
        bold_prefix="Тема дня: ",
    )
    add_body_paragraph(
        doc,
        "организовать модульную структуру каталогов проекта на языке Python в соответствии с "
        "диаграммой компонентов и диаграммой классов, разработать нормативный стандарт кодирования "
        "CODING_STANDARDS.md, спланировать и реализовать три ключевых программных модуля "
        "(аутентификация и RBAC, ведение ЭМКП и вакцинации, расписание и запись на приём), "
        "а также выполнить их первичную проверку через сквозной запуск и модульные тесты pytest.",
        bold_prefix="Цель работы: ",
    )

    # Этап 1: Структура проекта
    add_section_heading(doc, "Этап 1. Описание и организация структуры проекта")
    add_body_paragraph(
        doc,
        "На основании диаграммы компонентов и диаграммы развёртывания, разработанных на третьем "
        "дне практики, сформирована модульная структура каталогов проекта «VetCare». Выделены "
        "независимые слои: конфигурация приложения (config/), доменные сущности и исключения "
        "(src/vetcare/domain/), функциональные модули бизнес-логики (src/vetcare/modules/auth, "
        "emkp, schedule), заготовки слоя веб-маршрутов и шаблонов (routers/, templates/, static/), "
        "автоматические тесты (tests/) и проектная документация (docs/).",
        first_line_indent=0.75,
    )
    add_figure_caption(doc, "Рисунок 1 — Дерево каталогов и файлов проекта «VetCare»:")
    tree_text = (
        "vetcare-clinic/\n"
        "├── config/                         # Конфигурация приложения\n"
        "│   ├── .env.example                # Шаблон переменных окружения\n"
        "│   └── settings.py                 # Настройки AppConfig (dataclass)\n"
        "├── docs/                           # Документация, диаграммы и отчёты\n"
        "│   ├── CODING_STANDARDS.md         # Стандарты кодирования проекта\n"
        "│   ├── diagrams/                   # Комплект из 10 диаграмм (UML, IDEF0, DFD)\n"
        "│   ├── requirements.md             # Спецификация FR-01..12 и NFR-01..10\n"
        "│   └── use-case.md                 # Сценарии Use Case\n"
        "├── src/\n"
        "│   └── vetcare/\n"
        "│       ├── domain/                 # Доменное ядро (SSOT)\n"
        "│       │   ├── entities.py         # UserRole, AppointmentStatus, сущности\n"
        "│       │   └── exceptions.py       # Иерархия доменных исключений\n"
        "│       ├── modules/                # Программные модули системы\n"
        "│       │   ├── auth/               # Модуль 1: Аутентификация и RBAC\n"
        "│       │   │   ├── security.py     # PBKDF2-SHA256 и anti-timing verify\n"
        "│       │   │   └── service.py      # AuthService\n"
        "│       │   ├── emkp/               # Модуль 2: ЭМКП и вакцинация\n"
        "│       │   │   ├── validation.py   # Валидация карт и расчёт ревакцинации\n"
        "│       │   │   └── service.py      # EmkpService\n"
        "│       │   └── schedule/           # Модуль 3: Расписание и запись\n"
        "│       │       ├── slots.py        # Генератор и фильтр слотов\n"
        "│       │       └── service.py      # ScheduleService\n"
        "│       ├── routers/, templates/    # Заготовки веб-слоя под День 5\n"
        "│       └── main.py                 # Демо-запуск взаимодействия модулей\n"
        "├── tests/\n"
        "│   ├── test_structure.py           # Тесты документации и диаграмм\n"
        "│   └── test_modules_day4.py        # Тесты 3 модулей (6 сценариев)\n"
        "├── pyproject.toml\n"
        "├── requirements.txt\n"
        "└── README.md"
    )
    add_code_block(doc, tree_text, font_size=8.1)

    # Этап 2: CODING_STANDARDS.md
    add_section_heading(doc, "Этап 2. Стандарты кодирования (CODING_STANDARDS.md)")
    add_body_paragraph(
        doc,
        "Для обеспечения единого стиля кода на Python 3.12+, читаемости и безопасности разработан "
        "документ docs/CODING_STANDARDS.md. Он регламентирует именование сущностей, правила PEP 8, "
        "ограничения сложности, обработку исключений, безопасность и правила коммитов в Git:",
    )
    std_headers = ["Элемент стандарта", "Правило именования / оформления", "Пример в проекте «VetCare»"]
    std_rows = [
        ["Классы и Enums", "PascalCase (существительные)", "AuthService, PetCard, AppointmentStatus"],
        ["Исключения", "PascalCase с суффиксом Error", "SlotConflictError, PermissionDeniedError"],
        ["Функции и методы", "snake_case (глаголы действия)", "book_appointment(), verify_password()"],
        ["Переменные и поля", "snake_case (без сокращений)", "scheduled_at, next_due_date, weight_kg"],
        ["Константы", "UPPER_SNAKE_CASE", "VALID_APPOINTMENT_TRANSITIONS, ACTIVE_SLOT_STATUSES"],
        ["Приватные элементы", "_leading_underscore", "_ensure_slot_free(), _users_by_email"],
        ["Файлы и модули", "snake_case.py", "security.py, validation.py, slots.py"],
        ["Форматирование и лимиты", "PEP 8, 4 пробела, строка <= 100, файл <= 800", "Type Hints + PEP 257 docstrings в каждом файле"],
        ["Безопасность", "PBKDF2-HMAC-SHA256 + secrets.compare_digest", "Соль 16 байт, 100 000 итераций, RBAC в сервисах"],
    ]
    add_styled_table(doc, std_headers, std_rows, [3.8, 6.0, 7.2])

    # Этап 3: Планирование модулей
    add_section_heading(doc, "Этап 3. Планирование программных модулей и обоснование архитектуры")
    add_body_paragraph(
        doc,
        "На основе диаграммы компонентов выделены 3 независимых программных модуля, реализующих "
        "ключевую бизнес-логику системы «VetCare»:",
    )
    mod_headers = ["Модуль", "Назначение", "Входные данные", "Результат", "Взаимодействие", "Ответственный"]
    mod_rows = [
        [
            "Auth Module\n(modules/auth)",
            "Регистрация пользователей, хэширование паролей, вход и проверка прав RBAC.",
            "ФИО, email, телефон, пароль, роль.",
            "Объект User, токен сессии AuthSession или исключение.",
            "Передаёт роли и проверяет врачей для ScheduleService.",
            "Ундун С. А.",
        ],
        [
            "EMKP & Vaccine\n(modules/emkp)",
            "Ведение электронных карт питомцев, протоколов осмотра и графика прививок.",
            "Данные питомца, диагноз, назначения, вакцина и дата.",
            "PetCard, MedicalRecord, VaccinationRecord с датой ревакцинации.",
            "Используется ScheduleService при записи и завершении приёма.",
            "Ундун С. А.",
        ],
        [
            "Schedule Module\n(modules/schedule)",
            "Расчёт свободных слотов, онлайн-запись без накладок, перенос и завершение приёма.",
            "ID питомца и врача, услуга, дата/время слота, статус.",
            "Обновлённый Appointment или SlotConflictError.",
            "Проверяет права и врачей через Auth; сохраняет протокол в Emkp.",
            "Ундун С. А.",
        ],
    ]
    add_styled_table(doc, mod_headers, mod_rows, [2.7, 3.2, 2.8, 3.0, 3.1, 2.2])

    add_subsection_heading(doc, "Обоснование выбора архитектуры модулей")
    add_body_paragraph(
        doc,
        "Выбрана слоистая модульная архитектура с выделением общего доменного ядра (src/vetcare/domain/) "
        "и изолированных функциональных пакетов (modules/auth, modules/emkp, modules/schedule). "
        "Внутри каждого пакета чистые вычисления и проверки (хэширование, валидация ЭМКП, расчёт "
        "слотов) отделены от сервисных классов управления состоянием. Такое разделение обеспечивает "
        "соблюдение принципа единственной ответственности (SRP), позволяет тестировать бизнес-логику "
        "быстрыми тестами без поднятия веб-сервера и гарантирует лёгкое подключение FastAPI-маршрутов "
        "и SQLite-хранилища на финальном этапе практики.",
        first_line_indent=0.75,
    )

    # Этап 4: Фрагменты исходного кода
    add_section_heading(doc, "Этап 4. Реализация модулей и фрагменты исходного кода")
    add_body_paragraph(
        doc,
        "Все три модуля реализованы в соответствии с CODING_STANDARDS.md с использованием аннотаций "
        "типов, неизменяемых сущностей и типизированных исключений. Ниже приведены ключевые фрагменты кода:",
    )

    add_figure_caption(doc, "Листинг 1 — Хэширование и проверка пароля в модуле Auth (src/vetcare/modules/auth/security.py):")
    listing1 = (
        "def hash_password(password: str, iterations: int = 100_000) -> tuple[str, str]:\n"
        "    \"\"\"Хэширует пароль алгоритмом PBKDF2-HMAC-SHA256 с индивидуальной солью.\"\"\"\n"
        "    if len(password) < 6:\n"
        "        raise ValidationError(\"Пароль должен содержать не менее 6 символов.\")\n"
        "    salt = os.urandom(16)\n"
        "    derived = hashlib.pbkdf2_hmac(\"sha256\", password.encode(\"utf-8\"), salt, iterations)\n"
        "    return derived.hex(), salt.hex()\n\n"
        "def verify_password(password: str, password_hash_hex: str, salt_hex: str, iterations: int = 100_000) -> bool:\n"
        "    salt = bytes.fromhex(salt_hex)\n"
        "    derived = hashlib.pbkdf2_hmac(\"sha256\", password.encode(\"utf-8\"), salt, iterations)\n"
        "    return secrets.compare_digest(derived.hex(), password_hash_hex)"
    )
    add_code_block(doc, listing1, font_size=8.0)
    add_body_paragraph(
        doc,
        "Пояснение: пароль не хранится в открытом виде (требование NFR-02). Для каждого пользователя "
        "генерируется случайная 16-байтная соль, а проверка выполняется через secrets.compare_digest "
        "для защиты от атак по времени.",
        space_after=6,
    )

    add_figure_caption(doc, "Листинг 2 — Внесение вакцинации и расчёт срока ревакцинации (src/vetcare/modules/emkp/service.py):")
    listing2 = (
        "def add_vaccination(self, pet_id: str, vet_id: str, actor_role: UserRole,\n"
        "                    vaccine_name: str, batch_series: str, administered_at: date, interval_days: int = 365):\n"
        "    if actor_role != UserRole.VET:\n"
        "        raise PermissionDeniedError(\"Вносить сведения о вакцинации может только Ветеринарный врач.\")\n"
        "    self.get_pet(pet_id)\n"
        "    if not vaccine_name.strip() or not batch_series.strip():\n"
        "        raise ValidationError(\"Необходимо указать наименование вакцины и серию препарата.\")\n"
        "    next_due = calculate_next_due_date(administered_at, interval_days)\n"
        "    vac = VaccinationRecord(id=f\"vac_{uuid.uuid4().hex[:8]}\", pet_id=pet_id, vet_id=vet_id,\n"
        "        vaccine_name=vaccine_name.strip(), batch_series=batch_series.strip(),\n"
        "        administered_at=administered_at, next_due_date=next_due)\n"
        "    self._vaccinations[vac.id] = vac\n"
        "    return vac"
    )
    add_code_block(doc, listing2, font_size=8.0)
    add_body_paragraph(
        doc,
        "Пояснение: метод проверяет роль ветеринарного врача (RBAC), валидирует серию препарата и "
        "автоматически рассчитывает дату следующей плановой ревакцинации (FR-10).",
        space_after=6,
    )

    add_figure_caption(doc, "Листинг 3 — Онлайн-бронирование слота с защитой от накладок (src/vetcare/modules/schedule/service.py):")
    listing3 = (
        "def book_appointment(self, pet_id: str, vet_id: str, service_id: str, scheduled_at: datetime,\n"
        "                     actor_id: str, actor_role: UserRole, notes: str = \"\") -> Appointment:\n"
        "    if actor_role not in (UserRole.OWNER, UserRole.ADMIN):\n"
        "        raise PermissionDeniedError(\"Запись на приём доступна только Владельцу или Администратору.\")\n"
        "    pet = self._emkp.get_pet(pet_id)\n"
        "    if actor_role == UserRole.OWNER and pet.owner_id != actor_id:\n"
        "        raise PermissionDeniedError(\"Нельзя записать на приём чужого питомца.\")\n"
        "    self._ensure_slot_free(vet_id, scheduled_at)\n"
        "    appt = Appointment(id=f\"apt_{uuid.uuid4().hex[:8]}\", pet_id=pet_id, vet_id=vet_id,\n"
        "        service_id=service_id, scheduled_at=scheduled_at, status=AppointmentStatus.PENDING, notes=notes.strip())\n"
        "    self._appointments[appt.id] = appt\n"
        "    return appt"
    )
    add_code_block(doc, listing3, font_size=8.0)
    add_body_paragraph(
        doc,
        "Пояснение: перед созданием записи проверяется принадлежность питомца владельцу и свобода "
        "выбранного временного слота у врача (_ensure_slot_free), что исключает двойную запись (FR-06).",
        space_after=6,
    )

    # Этап 5: Проверка модулей
    add_section_heading(doc, "Этап 5. Первичная проверка работоспособности модулей")
    add_body_paragraph(
        doc,
        "Работоспособность модулей проверена сквозным демонстрационным запуском src/vetcare/main.py "
        "и набором автоматизированных тестов pytest (8 тестов, все пройдены успешно):",
    )
    add_figure_caption(doc, "Рисунок 2 — Консольный вывод работы программных модулей (python src/vetcare/main.py):")
    demo_out = (
        "========================================================================\n"
        "Запуск программных модулей информационной системы «VetCare»\n"
        "========================================================================\n"
        "[1] Модуль аутентификации и RBAC (AuthService):\n"
        "  + Администратор и врач созданы: Смирнова Анна Петровна, Соколов Игорь Дмитриевич\n"
        "  + Владелец вошёл в систему: Ундун Сергей Алексеевич (токен: Mdu2bbcHJb_t...)\n\n"
        "[2] Модуль электронных карт питомцев (EmkpService):\n"
        "  + Создана ЭМКП [pet_c96b7c98]: Барсик (Кот, 4.6 кг)\n\n"
        "[3] Модуль расписания и записи на приём (ScheduleService):\n"
        "  + Доступно слотов на 2026-09-25: 22 (выбран: 14:00)\n"
        "  + Создана заявка [apt_ea85d724]: статус PENDING\n"
        "  + Приём завершён: статус COMPLETED, диагноз: «Клинически здоров»\n"
        "  + Внесена вакцинация: Мультифел-4, следующая ревакцинация: 2027-09-25\n"
        "========================================================================\n"
        "Все три модуля отработали штатно и согласованно."
    )
    add_code_block(doc, demo_out, font_size=8.2)

    add_figure_caption(doc, "Рисунок 3 — Результаты автоматической проверки модулей и структуры (python -m pytest -v):")
    pytest_out = (
        "tests/test_modules_day4.py::test_auth_login_success_and_wrong_password PASSED         [ 12%]\n"
        "tests/test_modules_day4.py::test_auth_duplicate_email_and_rbac_restriction PASSED     [ 25%]\n"
        "tests/test_modules_day4.py::test_emkp_create_pet_and_validation PASSED                [ 37%]\n"
        "tests/test_modules_day4.py::test_emkp_vaccination_calculation_and_due_status PASSED   [ 50%]\n"
        "tests/test_modules_day4.py::test_schedule_double_booking_prevented_and_cancel_frees_slot PASSED [ 62%]\n"
        "tests/test_modules_day4.py::test_schedule_full_visit_lifecycle_and_reschedule PASSED  [ 75%]\n"
        "tests/test_structure.py::test_project_documentation_exists PASSED                     [ 87%]\n"
        "tests/test_structure.py::test_day3_diagrams_suite_complete PASSED                     [100%]\n"
        "============================== 8 passed in 2.03s =============================="
    )
    add_code_block(doc, pytest_out, font_size=8.0)

    add_subsection_heading(doc, "Таблица результатов первичной проверки")
    check_headers = ["№", "Проверяемый модуль", "Проверка", "Ожидаемый результат", "Фактический результат"]
    check_rows = [
        [
            "1",
            "Auth Module",
            "Вход с корректными email и паролем",
            "Успешная авторизация, выдача токена",
            "Токен сессии выдан, роль OWNER подтверждена (PASS)",
        ],
        [
            "2",
            "Auth Module",
            "Вход с неверным паролем / создание врача владельцем",
            "Отказ во входе (AuthenticationError) / отказ по RBAC",
            "Выброшены AuthenticationError и PermissionDeniedError (PASS)",
        ],
        [
            "3",
            "EMKP & Vaccine",
            "Создание ЭМКП и ввод отрицательного веса (-1.5 кг)",
            "Создание карты при норме; ошибка валидации при < 0",
            "Карта создана; при -1.5 кг выброшена ValidationError (PASS)",
        ],
        [
            "4",
            "EMKP & Vaccine",
            "Внесение вакцинации и проверка сроков",
            "Авторасчёт +365 дней и статус soon/overdue",
            "Рассчитана дата 2027-01-10; статусы soon/overdue верны (PASS)",
        ],
        [
            "5",
            "Schedule Module",
            "Запись двух питомцев на один занятый слот",
            "Блокировка второго бронирования (SlotConflictError)",
            "Выброшена SlotConflictError; после отмены слот освободился (PASS)",
        ],
        [
            "6",
            "Schedule + EMKP",
            "Перенос визита, приём врачом и сохранение протокола",
            "Переход CONFIRMED -> IN_PROGRESS -> COMPLETED, запись протокола",
            "Визит завершён (COMPLETED), диагноз сохранён в ЭМКП (PASS)",
        ],
    ]
    add_styled_table(doc, check_headers, check_rows, [0.9, 3.0, 4.1, 4.5, 4.5])

    # Этап 6: Git
    add_section_heading(doc, "Этап 6. Фиксация результатов в Git и GitHub")
    p_repo = doc.add_paragraph()
    p_repo.paragraph_format.space_before = Pt(2)
    p_repo.paragraph_format.space_after = Pt(6)
    add_run(p_repo, "Ссылка на GitHub-репозиторий: ", size=12, bold=True)
    add_run(
        p_repo,
        "https://github.com/sp44rtacus/vetcare-clinic",
        size=12,
        color=RGBColor(0x05, 0x63, 0xC1),
    )

    add_figure_caption(doc, "Рисунок 4 — Журнал коммитов репозитория Git (Conventional Commits):")
    git_log_day4 = (
        "PS C:\\Users\\sundu\\.gemini\\antigravity\\scratch\\vetcare-clinic> git log --oneline -n 7\n"
        "cfea349 (HEAD -> main) feat: implement core modules (auth, emkp, schedule) and CODING_STANDARDS.md for Day 4\n"
        "623ee3a docs: add Day 3 practice report and generator script\n"
        "ba3cd81 docs: add Day 3 UML, IDEF0, and DFD diagrams suite\n"
        "5ec9fca docs: add Day 2 practice report and generator script\n"
        "135c5fc docs: add requirements, use case diagram, and project structure\n"
        "1fc69d6 docs: add practice report for Day 1 and generator script\n"
        "18893d4 feat: initial project concept and documentation for Day 1"
    )
    add_code_block(doc, git_log_day4, font_size=8.2)

    # Контрольные вопросы
    add_section_heading(doc, "Ответы на контрольные вопросы к Дню 4")
    qa_list = [
        (
            "1. Что такое модульная архитектура программного обеспечения?",
            "Модульная архитектура — это способ проектирования ПО, при котором система разбивается "
            "на независимые, слабосвязанные программные компоненты (модули), каждый из которых "
            "инкапсулирует свою задачу и взаимодействует с остальными через чёткие интерфейсы.",
        ),
        (
            "2. Для чего необходимо разделять приложение на модули?",
            "Разделение на модули снижает сложность кода, локализует ошибки, упрощает командную "
            "работу без конфликтов слияния, облегчает модульное тестирование и позволяет менять или "
            "расширять отдельные части системы без переписывания всего приложения.",
        ),
        (
            "3. Что такое принцип единственной ответственности (SRP)?",
            "Single Responsibility Principle (первый принцип SOLID) гласит, что каждый класс или "
            "модуль должен отвечать только за одну логическую зону ответственности и иметь ровно "
            "одну причину для изменения (например, AuthService отвечает за вход и RBAC, а не за расписание).",
        ),
        (
            "4. Чем модуль отличается от библиотеки?",
            "Модуль — это часть архитектуры конкретного проекта, реализующая его прикладную "
            "бизнес-логику (например, модуль расписания VetCare). Библиотека — это универсальный "
            "набор готовых функций общего назначения (например, hashlib, pytest, python-docx), "
            "который можно подключить в любой проект.",
        ),
        (
            "5. Для чего нужны стандарты кодирования?",
            "Стандарты кодирования задают единые правила оформления, именования, обработки ошибок "
            "и безопасности для всей кодовой базы, повышая читаемость кода и снижая риск дефектов.",
        ),
        (
            "6. Почему важно соблюдать единый стиль именования?",
            "Единый стиль именования делает код самодокументируемым: по формату имени сразу ясно, "
            "является ли элемент классом (PascalCase), функцией/переменной (snake_case) или "
            "константой (UPPER_SNAKE_CASE).",
        ),
        (
            "7. Какие преимущества даёт разделение бизнес-логики и пользовательского интерфейса?",
            "Бизнес-логику можно тестировать быстро и изолированно без запуска браузера или "
            "веб-сервера, а сам пользовательский интерфейс (HTML, мобильное приложение, CLI) можно "
            "менять независимо от правил расчёта и валидации.",
        ),
        (
            "8. Что такое входные и выходные данные модуля?",
            "Входные данные — параметры и структуры, передаваемые модулю на обработку (например, "
            "идентификатор врача, питомца и выбранный слот). Выходные данные — результат работы "
            "модуля (созданный объект Appointment, список свободных слотов или доменное исключение).",
        ),
        (
            "9. Для чего используется файл .gitignore?",
            "Файл .gitignore исключает из отслеживания Git временные, кэшированные и секретные "
            "файлы (__pycache__, .venv, *.db, .env), чтобы не засорять репозиторий и не допустить утечки паролей/ключей.",
        ),
        (
            "10. Почему нежелательно объединять весь программный код в одном файле?",
            "Хранение всего кода в одном файле усложняет навигацию и поиск ошибок, нарушает SRP, "
            "делает невозможным чистое тестирование отдельных компонентов и вызывает постоянные "
            "конфликты при работе с Git.",
        ),
    ]
    for q, a in qa_list:
        add_body_paragraph(doc, "", bold_prefix=q, space_after=2)
        add_body_paragraph(doc, a, bold_prefix="Ответ: ", first_line_indent=0.5, space_after=6)

    # Вывод
    add_section_heading(doc, "Вывод по выполненной работе")
    add_body_paragraph(
        doc,
        "В ходе четвёртого дня практики успешно выполнен переход от архитектурных моделей к "
        "программной реализации базовых компонентов системы «VetCare»:",
    )
    conclusions = [
        "сформирована модульная структура каталогов (config/, src/vetcare/domain/, src/vetcare/modules/, tests/, docs/), соответствующая диаграмме компонентов;",
        "разработан документ стандартов кодирования docs/CODING_STANDARDS.md с правилами именования, PEP 8, обработки ошибок, безопасности и работы с Git;",
        "спланированы и реализованы 3 программных модуля: AuthService (аутентификация PBKDF2 и RBAC), EmkpService (ЭМКП, осмотры, вакцинация) и ScheduleService (слоты, защита от накладок, статусы визита);",
        "проведена первичная проверка: сквозной сценарий src/vetcare/main.py и 8 автоматических тестов pytest выполнены без ошибок;",
        "изменения зафиксированы в Git (коммит cfea349), подготовлены ответы на 10 контрольных вопросов и отчёт.",
    ]
    for idx, text in enumerate(conclusions, start=1):
        add_body_paragraph(doc, f"{idx}. {text}", space_after=4)

    add_body_paragraph(
        doc,
        "Реализованные модули создают готовое ядро для интеграции с базой данных SQLite и "
        "веб-интерфейсом FastAPI/Jinja2 на пятом дне практики.",
        first_line_indent=0.75,
    )

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUTPUT_PATH))
    print(f"Saved Day 4 report to: {OUTPUT_PATH}")


if __name__ == "__main__":
    build_report_day4()
