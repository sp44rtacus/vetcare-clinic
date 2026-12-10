"""Генератор отчёта по практической работе (День 5) в формате .docx."""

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
    add_bullet,
    add_run,
    add_section_heading,
    add_styled_table,
)
from generate_report_day2 import (  # noqa: E402
    add_code_block,
    add_figure_caption,
)


OUTPUT_PATH = ROOT_DIR / "docs" / "Отчет_День5_Ундун.docx"
DIAGRAMS_DIR = ROOT_DIR / "docs" / "diagrams"


def build_title_page_day5(doc: Document) -> None:
    """Формирует титульный лист отчёта по пятому дню практики."""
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
        "День 5. Завершение разработки программных модулей и интеграция в единое приложение",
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


def add_embedded_image(doc: Document, filename: str, caption: str, width_cm: float = 16.5) -> None:
    """Вставляет изображение и подпись под ним."""
    img_path = DIAGRAMS_DIR / filename
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(4)
    p_img.paragraph_format.space_after = Pt(4)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(str(img_path), width=Cm(width_cm))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_after = Pt(8)
    add_run(p_cap, caption, size=10.5, italic=True)


def build_report_day5() -> None:
    """Создаёт полный .docx-отчёт по пятому дню практики."""
    doc = Document()

    for section in doc.sections:
        section.top_margin = Cm(2.0)
        section.bottom_margin = Cm(2.0)
        section.left_margin = Cm(2.5)
        section.right_margin = Cm(1.5)

    build_title_page_day5(doc)

    # 1. Тема и цель
    add_section_heading(doc, "1. Тема и цель работы")
    add_body_paragraph(
        doc,
        "Завершение реализации программных компонентов, создание единой точки входа приложения "
        "и интеграция отдельных модулей в единую программную систему «VetCare».",
        bold_prefix="Тема дня: ",
    )
    add_body_paragraph(
        doc,
        "доработать базовые программные модули проекта (Auth, EMKP, Schedule), объединить их через "
        "централизованный фасад и внедрение зависимостей (Dependency Injection), создать единую "
        "точку запуска приложения (src/vetcare/main.py), провести тестирование интеграции по пяти "
        "пользовательским сценариям и проверить соответствие реализации диаграммам Дня 3.",
        bold_prefix="Цель работы: ",
    )

    # 2. Анализ состояния проекта
    add_section_heading(doc, "2. Анализ текущего состояния проекта и аудит компонентов")
    add_body_paragraph(
        doc,
        "На старте пятого дня проведён аудит модулей Дня 4 на соответствие диаграмме компонентов, "
        "диаграмме состояний и стандарту CODING_STANDARDS.md. Все три модуля работали в тестах, но "
        "требовали доработки публичных интерфейсов и устранения разрывов при сквозном запуске:",
    )
    audit_headers = ["Модуль / Компонент", "Состояние на начало Дня 5", "Выявленные пробелы и выполненные доработки", "Статус"]
    audit_rows = [
        [
            "Модуль авторизации\n(modules/auth)",
            "Реализован частично (регистрация, PBKDF2 и вход)",
            "Добавлены get_user_by_email(), list_users_by_role(), контроль срока действия сессии "
            "expires_at и is_session_valid() с TTL из AppConfig, а также logout().",
            "Завершён",
        ],
        [
            "Модуль ЭМКП и прививок\n(modules/emkp)",
            "Реализованы создание карты, осмотр и прививка",
            "Добавлены list_pets_by_owner(), комплексное обновление update_pet_info() "
            "и выборка напоминаний по прививкам get_upcoming_vaccinations().",
            "Завершён",
        ],
        [
            "Модуль расписания\n(modules/schedule)",
            "Реализованы слоты, бронь, перенос и приём",
            "Подключён справочник услуг ServiceItem (register_service, list_services), "
            "фильтрация list_appointments() и перевод неявки в статус NO_SHOW.",
            "Завершён",
        ],
        [
            "Конфигурация, фасад и точка входа",
            "В main.py был демо-скрипт без фасада; старый файл src/vetcare/config.py конфликтовал с config/",
            "Удалён устаревший config.py, добавлены config/__init__.py и load_config(), создан фасад "
            "VetCareApp (app.py) и единая точка входа main.py (--demo / --interactive).",
            "Завершён",
        ],
    ]
    add_styled_table(doc, audit_headers, audit_rows, [3.2, 4.0, 7.6, 2.2])

    # 3. Перечень завершенных модулей
    add_section_heading(doc, "3. Перечень завершённых программных модулей")
    add_body_paragraph(
        doc,
        "После доработки и рефакторинга по стандарту CODING_STANDARDS.md полностью готовы и "
        "подключены к системе следующие программные компоненты:",
    )
    modules_done = [
        (
            "1. Auth Module (src/vetcare/modules/auth/): ",
            "управление пользователями, хэширование PBKDF2-HMAC-SHA256 с солью, anti-timing проверка "
            "secrets.compare_digest(), ролевой контроль RBAC и управление сессиями с контролем TTL.",
        ),
        (
            "2. EMKP & Vaccine Module (src/vetcare/modules/emkp/): ",
            "создание и обновление электронных карт питомцев, поиск по базе, оформление протоколов "
            "осмотра и назначений, учёт прививок с расчётом даты ревакцинации и выборкой просрочек.",
        ),
        (
            "3. Schedule Module (src/vetcare/modules/schedule/): ",
            "генерация и фильтрация свободных слотов врачей, онлайн-бронирование с защитой от накладок, "
            "подтверждение, перенос, отмена, отметка неявки (NO_SHOW), проведение приёма и каталог услуг.",
        ),
        (
            "4. Application Orchestrator / Facade (src/vetcare/app.py): ",
            "класс VetCareApp, связывающий конфигурацию и три модуля через внедрение зависимостей (DI), "
            "хранящий контекст активной сессии и обеспечивающий единую проверку прав RBAC.",
        ),
    ]
    for prefix, body in modules_done:
        add_body_paragraph(doc, body, bold_prefix=prefix, first_line_indent=0.5, space_after=4)

    # 4. Описание точки входа
    add_section_heading(doc, "4. Описание единой точки входа приложения")
    add_body_paragraph(
        doc,
        "Единой точкой запуска приложения является файл src/vetcare/main.py. При запуске функция "
        "main() разбирает аргументы командной строки через argparse, загружает конфигурацию через "
        "load_config() (путь к БД, рабочие часы, длительность слота, параметры хэширования и TTL), "
        "инициализирует фасад VetCareApp, перехватывает непредвиденные исключения верхнего уровня и "
        "возвращает корректный код завершения ОС (0 при штатном завершении, 1 при сбое).",
        first_line_indent=0.75,
    )
    add_bullet(doc, "выполняет сквозной прогон всех 5 обязательных сценариев интеграции с проверкой RBAC, защиты от двойного бронирования и расчёта сводки клиники;", bold_prefix="Режим --demo (по умолчанию): ")
    add_bullet(doc, "предоставляет консольное диалоговое меню для просмотра услуг/врачей, регистрации, входа, добавления питомца, записи на приём и безопасного выхода по команде «0».", bold_prefix="Режим --interactive: ")

    # 5. Фрагменты исходного кода
    add_section_heading(doc, "5. Фрагменты исходного кода интеграции")
    add_figure_caption(doc, "Листинг 1 — Фасад интеграции модулей и управление сессионным контекстом (src/vetcare/app.py):")
    listing1 = (
        "class VetCareApp:\n"
        "    \"\"\"Единый фасад приложения VetCare (Dependency Injection + Session Context + RBAC).\"\"\"\n\n"
        "    def __init__(self, config=None, auth_service=None, emkp_service=None, schedule_service=None) -> None:\n"
        "        self.config: AppConfig = config or load_config()\n"
        "        self.auth_service: AuthService = auth_service or AuthService(iterations=self.config.pbkdf2_iterations)\n"
        "        self.emkp_service: EmkpService = emkp_service or EmkpService()\n"
        "        self.schedule_service: ScheduleService = schedule_service or ScheduleService(\n"
        "            auth_service=self.auth_service, emkp_service=self.emkp_service,\n"
        "            start_hour=self.config.work_start_hour, end_hour=self.config.work_end_hour,\n"
        "            slot_minutes=self.config.slot_minutes,\n"
        "        )\n"
        "        self._current_session: AuthSession | None = None\n"
        "        self._current_user: User | None = None\n"
        "        self._seed_default_services()\n\n"
        "    def _require_auth(self) -> User:\n"
        "        if self._current_user is None or self._current_session is None:\n"
        "            raise PermissionDeniedError(\"Операция запрещена: требуется вход в систему.\")\n"
        "        if not self.auth_service.is_session_valid(self._current_session.token):\n"
        "            self.logout()\n"
        "            raise PermissionDeniedError(\"Срок действия сессии истёк. Выполните повторный вход.\")\n"
        "        return self._current_user"
    )
    add_code_block(doc, listing1, font_size=7.9)

    add_figure_caption(doc, "Листинг 2 — Единая точка входа и маршрутизация режимов запуска (src/vetcare/main.py):")
    listing2 = (
        "def main(argv: list[str] | None = None) -> int:\n"
        "    \"\"\"Точка входа приложения с разбором флагов запуска и кодом возврата.\"\"\"\n"
        "    parser = argparse.ArgumentParser(description=\"VetCare — Информационная система клиники\")\n"
        "    parser.add_argument(\"--interactive\", action=\"store_true\", help=\"Запуск интерактивного меню CLI\")\n"
        "    parser.add_argument(\"--demo\", action=\"store_true\", help=\"Запуск сквозной демонстрации\")\n"
        "    args = parser.parse_args(argv)\n"
        "    try:\n"
        "        if args.interactive:\n"
        "            run_interactive_cli()\n"
        "        else:\n"
        "            run_e2e_integration_demo()\n"
        "        return 0\n"
        "    except Exception as exc:\n"
        "        print(f\"[КРИТИЧЕСКАЯ ОШИБКА ПРИЛОЖЕНИЯ]: {exc}\")\n"
        "        return 1"
    )
    add_code_block(doc, listing2, font_size=8.0)

    # 6. Взаимодействие модулей
    add_section_heading(doc, "6. Описание взаимодействия между модулями")
    add_body_paragraph(
        doc,
        "Взаимодействие компонентов реализовано по паттернам «Фасад» (VetCareApp) и «Внедрение "
        "зависимостей» (Dependency Injection). Точка входа main.py и автотесты обращаются только к "
        "методам фасада VetCareApp, не взаимодействуя напрямую с внутренними структурами сервисов. "
        "Перед выполнением любой операции фасад проверяет активность и TTL токена в AuthService, "
        "определяет текущую роль (ADMIN, VET или OWNER) и передаёт вызов в EmkpService или "
        "ScheduleService. В свою очередь ScheduleService использует внедрённые ссылки на AuthService "
        "(проверка статуса врача) и EmkpService (валидация принадлежности питомца при бронировании "
        "и сохранение медицинского протокола при завершении визита).",
        first_line_indent=0.75,
    )
    add_embedded_image(
        doc,
        "module_integration_architecture.png",
        "Рисунок 1 — Архитектурная схема взаимодействия модулей системы «VetCare» через фасад VetCareApp",
    )

    # 7. Структура проекта
    add_section_heading(doc, "7. Структура проекта на момент интеграции")
    add_body_paragraph(
        doc,
        "На Рисунке 2 показана актуальная структура каталогов и файлов проекта после интеграции "
        "модулей, создания фасада app.py и добавления интеграционных тестов:",
    )
    add_embedded_image(
        doc,
        "day5_project_tree.png",
        "Рисунок 2 — Актуальное дерево каталогов и файлов проекта vetcare-clinic",
    )

    # 8. Скриншоты запущенного приложения и тестов
    add_section_heading(doc, "8. Скриншоты работающего приложения и интеграционных тестов")
    add_body_paragraph(
        doc,
        "При запуске python src/vetcare/main.py приложение последовательно выполняет 5 сквозных "
        "сценариев работы ветеринарной клиники, а запуск python -m pytest -v подтверждает "
        "прохождение всех 15 модульных, структурных и интеграционных тестов:",
    )
    add_embedded_image(
        doc,
        "day5_console_demo.png",
        "Рисунок 3 — Вывод терминала при запуске единой точки входа (python src/vetcare/main.py)",
    )
    add_embedded_image(
        doc,
        "day5_pytest.png",
        "Рисунок 4 — Результаты выполнения 15 автоматических тестов pytest",
    )

    # 9. Таблица тестирования 5 сценариев
    add_section_heading(doc, "9. Таблица результатов первичного тестирования (5 сценариев)")
    test_headers = ["№", "Сценарий", "Ожидаемый результат", "Фактический результат", "Статус"]
    test_rows = [
        [
            "1",
            "Запуск приложения и инициализация DI",
            "Загрузка AppConfig, связывание AuthService, EmkpService и ScheduleService в VetCareApp, заполнение 3 услуг.",
            "Конфиг DB=vetcare.db (слот 30 мин) загружен; модули связаны, зарегистрировано 3 базовые услуги.",
            "Пройден",
        ],
        [
            "2",
            "Регистрация, авторизация и RBAC",
            "Создание персонала и владельца, вход по паролю, выдача токена с TTL, запрет создания врача для OWNER.",
            "Выдан токен сессии с expires_at; при попытке OWNER создать врача выброшена PermissionDeniedError.",
            "Пройден",
        ],
        [
            "3",
            "Создание и редактирование ЭМКП",
            "Создание электронной карты питомца и обновление веса и аллергий через фасад.",
            "Создана ЭМКП для кота Барсика (4.4 кг), вес обновлён до 4.6 кг с сохранением аллергий.",
            "Пройден",
        ],
        [
            "4",
            "Запись на приём, накладки, перенос",
            "Расчёт свободных слотов, бронь слота, блокировка повторной брони, подтверждение и перенос администратором.",
            "Найдено 22 слота; дубль отклонён (SlotConflictError); админ подтвердил и перенёс визит на 15:00.",
            "Пройден",
        ],
        [
            "5",
            "Приём врача, вакцинация и сводка",
            "Проведение приёма, сохранение протокола, внесение прививки (+365 дней), получение истории и сводки.",
            "Статус COMPLETED, диагноз сохранён, ревакцинация 2027-09-25 рассчитана, сводка сформирована.",
            "Пройден",
        ],
    ]
    add_styled_table(doc, test_headers, test_rows, [0.9, 3.2, 4.7, 5.8, 2.4])

    # 10. Проверка соответствия архитектуре
    add_section_heading(doc, "10. Результаты проверки соответствия архитектуре")
    add_body_paragraph(
        doc,
        "Выполнено сопоставление фактически интегрированной системы с диаграммами Дня 3 "
        "(Component Diagram, Class Diagram, State Machine) и требованиями Дня 2:",
    )
    arch_headers = ["Проектный артефакт (День 3)", "Фактическая реализация (День 5)", "Обоснование и статус"]
    arch_rows = [
        [
            "Component Diagram:\nSchedule, EMKP & Vaccine, Auth",
            "Реализованы модули src/vetcare/modules/auth, emkp, schedule и фасад интеграции VetCareApp (app.py).",
            "Полное соответствие логическому разделению и интерфейсам взаимодействия.",
        ],
        [
            "Class Diagram и State Machine:\nUser, Pet, Service, Appointment (6 состояний)",
            "Все сущности реализованы в domain/entities.py; поддержаны все 6 состояний (включая NO_SHOW) и матрица переходов.",
            "Полное соответствие атрибутам, статусам и методам предметной области.",
        ],
        [
            "Component & Deployment:\nWeb UI (Jinja2/FastAPI) и SQLite ORM",
            "На этапе модульной интеграции интерфейс представлен единой точкой входа CLI (main.py), а хранение — в памяти с конфигом SQLite.",
            "Осознанная поэтапная адаптация Дня 5: позволяет проверить всю бизнес-логику 15 тестами до подключения HTTP-роутеров и БД.",
        ],
        [
            "Требования FR-01..FR-12 и NFR-02/NFR-03",
            "Покрыты регистрация, RBAC, ЭМКП, слоты без накладок, перенос, отмена, протокол приёма, график прививок и поиск.",
            "Соответствует; пароли защищены PBKDF2-SHA256 с солью, переходы валидируются.",
        ],
    ]
    add_styled_table(doc, arch_headers, arch_rows, [4.5, 6.2, 6.3])

    # 11. GitHub и скриншот коммита
    add_section_heading(doc, "11. Ссылка на GitHub-репозиторий и скриншот коммита")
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
    add_embedded_image(
        doc,
        "day5_git_log.png",
        "Рисунок 5 — История коммитов репозитория Git (git log -n 2 --stat)",
    )

    # 12. Контрольные вопросы
    add_section_heading(doc, "12. Ответы на контрольные вопросы к Дню 5")
    qa_list = [
        (
            "1. Что такое интеграция программных модулей?",
            "Интеграция программных модулей — это объединение отдельно разработанных и проверенных "
            "компонентов в единую работающую систему с настройкой взаимодействия, передачи данных "
            "и обработки ошибок на стыках модулей.",
        ),
        (
            "2. Чем модульное приложение отличается от монолитного?",
            "В монолите вся логика жёстко переплетена в едином неделимом блоке кода. В модульном "
            "приложении функции разделены на независимые компоненты (Auth, EMKP, Schedule) с чёткими "
            "контрактами, которые можно развивать, тестировать и заменять изолированно.",
        ),
        (
            "3. Для чего нужна точка входа приложения?",
            "Единая точка входа (src/vetcare/main.py) загружает конфигурацию, инициализирует и "
            "связывает сервисы, запускает выбранный режим работы (--demo или --interactive), "
            "перехватывает ошибки верхнего уровня и возвращает ОС корректный код завершения.",
        ),
        (
            "4. Какие проблемы могут возникнуть при интеграции компонентов?",
            "Типовые проблемы: конфликты имён пакетов (как обнаруженный конфликт src/vetcare/config.py "
            "с корневым config/), несовпадение форматов и типов данных, циклические импорты и "
            "несогласованная обработка исключений.",
        ),
        (
            "5. Что такое интерфейс взаимодействия между модулями?",
            "Это набор публичных методов, параметров, возвращаемых доменных объектов и исключений, "
            "через которые один модуль обращается к другому без доступа к его приватным полям.",
        ),
        (
            "6. Почему важно проверять совместимость компонентов?",
            "Даже если каждый модуль прошёл юнит-тесты по отдельности, при соединении возможны сбои "
            "передачи идентификаторов, ролей RBAC или форматов дат. Проверка совместимости "
            "гарантирует корректную работу сквозных пользовательских сценариев.",
        ),
        (
            "7. Что такое интеграционное тестирование?",
            "Это тестирование совместной работы нескольких реальных модулей в рамках общих сценариев "
            "для проверки корректности обмена данными и взаимодействия через публичные интерфейсы.",
        ),
        (
            "8. Чем интеграционное тестирование отличается от модульного?",
            "Модульное (unit) тестирование проверяет одну функцию или класс в изоляции, а "
            "интеграционное объединяет несколько модулей (например, через фасад VetCareApp) и "
            "проверяет сквозную цепочку действий от входа пользователя до сохранения результатов.",
        ),
        (
            "9. Для чего необходимо поддерживать актуальность архитектурных диаграмм?",
            "Актуальные диаграммы отражают реальные связи и зависимости в коде, упрощают поиск "
            "дефектов, ускоряют доработку новых функций и предотвращают расхождения в документации.",
        ),
        (
            "10. Какие преимущества даёт использование Git при командной разработке?",
            "Git сохраняет полную историю изменений с авторством, позволяет работать над разными "
            "модулями в отдельных ветках без потери кода, безопасно откатывать ошибки и "
            "синхронизировать проект через удалённый репозиторий GitHub.",
        ),
    ]
    for q, a in qa_list:
        add_body_paragraph(doc, "", bold_prefix=q, space_after=2)
        add_body_paragraph(doc, a, bold_prefix="Ответ: ", first_line_indent=0.5, space_after=6)

    # 13. Вывод
    add_section_heading(doc, "13. Вывод по выполненной работе")
    add_body_paragraph(
        doc,
        "В ходе выполнения пятого дня практики модули информационной системы «VetCare» (Auth, "
        "EMKP & Vaccine, Schedule) были доработаны и объединены в единое приложение через фасад "
        "VetCareApp (src/vetcare/app.py) и точку входа src/vetcare/main.py. Проведена сверка с "
        "архитектурными диаграммами Дня 3 и устранена выявленная при аудите проблема конфликта импорта "
        "конфигурации. Работоспособность интегрированной системы подтверждена запуском 5 сквозных "
        "сценариев в CLI и успешным прохождением всех 15 автоматических тестов pytest.",
        first_line_indent=0.75,
    )

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUTPUT_PATH))
    print(f"Saved Day 5 report to: {OUTPUT_PATH}")


if __name__ == "__main__":
    build_report_day5()
