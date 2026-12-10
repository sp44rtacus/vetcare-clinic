"""Генератор отчёта по практической работе (День 6) в формате .docx."""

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
from generate_report_day5 import add_embedded_image  # noqa: E402


OUTPUT_PATH = ROOT_DIR / "docs" / "Отчет_День6_Ундун.docx"


def build_title_page_day6(doc: Document) -> None:
    """Формирует титульный лист отчёта по шестому дню практики."""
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
        "День 6. Отладка программного обеспечения, поиск и устранение ошибок, организация логирования",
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


def add_bug_passport(doc: Document, rows: list[list[str]]) -> None:
    """Выводит таблицу-паспорт обнаруженной и исправленной ошибки."""
    add_styled_table(doc, ["Параметр", "Описание"], rows, [4.6, 12.4])


def build_report_day6() -> None:
    """Создаёт полный .docx-отчёт по шестому дню практики."""
    doc = Document()

    for section in doc.sections:
        section.top_margin = Cm(2.0)
        section.bottom_margin = Cm(2.0)
        section.left_margin = Cm(2.5)
        section.right_margin = Cm(1.5)

    build_title_page_day6(doc)

    # 1. Тема и цель
    add_section_heading(doc, "1. Тема и цель работы")
    add_body_paragraph(
        doc,
        "Исследование ошибок программного обеспечения, применение инструментов отладки и "
        "разработка системы логирования в проекте «VetCare».",
        bold_prefix="Тема дня: ",
    )
    add_body_paragraph(
        doc,
        "освоить классификацию программных ошибок, провести аудит интегрированного приложения "
        "VetCare с помощью отладчика Python Debugger (pdb) и точек останова, устранить выявленные "
        "дефекты валидации и межмодульной интеграции, а также внедрить централизованную систему "
        "логирования в файл application.log с фильтрацией конфиденциальных данных.",
        bold_prefix="Цель работы: ",
    )

    # 2. Классификация ошибок
    add_section_heading(doc, "2. Классификация ошибок программного обеспечения")
    add_body_paragraph(
        doc,
        "Перед проведением отладки собственного проекта изучены шесть основных категорий "
        "программных ошибок:",
    )
    err_headers = ["Категория", "Определение", "Пример", "Последствия", "Обнаружение", "Устранение"]
    err_rows = [
        [
            "Синтаксические",
            "Нарушение правил грамматики языка программирования.",
            "Пропущено двоеточие после def или незакрытая скобка.",
            "Программа не запускается (SyntaxError).",
            "Парсер Python до запуска, подсветка IDE.",
            "Исправить синтаксис по номеру строки.",
        ],
        [
            "Runtime Errors\n(Времени выполнения)",
            "Сбой, возникающий непосредственно при исполнении кода.",
            "IndexError при пустом списке vets или EOFError при вводе.",
            "Аварийное прерывание текущего сценария или CLI.",
            "Трассировка стека (Call Stack), отладчик pdb.",
            "Проверять граничные условия, обрабатывать через try/except.",
        ],
        [
            "Логические",
            "Код работает без падений, но даёт неверный результат.",
            "Запись питомца на 03:17 ночи проходила мимо сетки слотов 09:00–20:00.",
            "Нарушение расписания клиники и некорректные данные.",
            "Пошаговая отладка, сверка с ТЗ и модульные тесты.",
            "Добавить проверку сетки слотов is_valid_slot() и тесты.",
        ],
        [
            "Ошибки интеграции",
            "Сбой взаимодействия между отдельными модулями системы.",
            "VetCareApp.add_pet() создавал карту с несуществующим owner_id без проверки в AuthService.",
            "«Битые» ссылки между ЭМКП и таблицей пользователей.",
            "Интеграционные тесты и анализ стека вызовов в pdb.",
            "Выполнять проверку связей в фасаде перед делегированием.",
        ],
        [
            "Ошибки обработки данных",
            "Некорректная валидация или нормализация входных значений.",
            "Пароль из пробелов ('      ') и вес float('nan')/True проходили проверку.",
            "Уязвимость паролей, порча веса питомца значением NaN.",
            "Негативное тестирование пробелами, NaN, Inf, bool.",
            "Внедрить .strip(), math.isfinite() и запрет bool.",
        ],
        [
            "Ошибки производительности",
            "Избыточное потребление ресурсов или долгое выполнение операций.",
            "Чрезмерное число итераций PBKDF2 или лишний перебор записей без индексов.",
            "Задержки отклика интерфейса и рост нагрузки на CPU.",
            "Профилировщик (cProfile), замеры времени выполнения.",
            "Оптимизировать алгоритмы, настроить параметры в AppConfig.",
        ],
    ]
    add_styled_table(doc, err_headers, err_rows, [2.3, 3.0, 3.1, 2.8, 2.9, 2.9])

    # 3. Первичный анализ
    add_section_heading(doc, "3. Результаты первичного анализа приложения")
    add_body_paragraph(
        doc,
        "При проверке граничных входных данных, межмодульных стыков и интерактивного CLI в "
        "интегрированной версии VetCare выявлены 5 реальных проблем:",
    )
    audit_headers = ["ID", "Участок кода", "Описание выявленной проблемы", "Категория", "Источник"]
    audit_rows = [
        [
            "BUG-001",
            "modules/auth/security.py,\nauth/service.py",
            "Пароль из одних пробелов ('      ') проходил проверку длины >= 6; пустой телефон не отклонялся.",
            "Обработка данных",
            "Реальная ошибка в коде Дня 5",
        ],
        [
            "BUG-002",
            "modules/emkp/validation.py",
            "Вес float('nan'), float('inf') и bool (True) проходили проверку <= 0 / > 200 и портили карту питомца.",
            "Обработка данных / Runtime",
            "Реальная ошибка + тест NaN",
        ],
        [
            "BUG-003",
            "modules/schedule/service.py",
            "book_appointment() и reschedule_appointment() принимали время вне графика клиники (напр. 03:17).",
            "Логическая ошибка",
            "Реальная ошибка расписания",
        ],
        [
            "BUG-004",
            "src/vetcare/app.py,\nsrc/vetcare/main.py",
            "add_pet() допускал привязку питомца к несуществующему owner_id; CLI не обрабатывал EOFError и пустой список врачей.",
            "Интеграция / Runtime",
            "Реальный стык и CLI",
        ],
        [
            "BUG-005",
            "Система в целом",
            "Отсутствовала единая система логирования событий в application.log и защита от попадания секретов в журнал.",
            "Эксплуатация / Безопасность",
            "Архитектурный пробел",
        ],
    ]
    add_styled_table(doc, audit_headers, audit_rows, [1.8, 3.6, 6.2, 2.8, 2.6])

    # 4. Отладка в pdb
    add_section_heading(doc, "4. Практическое применение инструментов отладки (Python Debugger pdb)")
    add_body_paragraph(
        doc,
        "Для подтверждения первопричины каждого дефекта использован встроенный отладчик Python "
        "(python -m pdb). Установлены 4 точки останова в ключевых модулях: (1) auth/security.py:12, "
        "(2) emkp/validation.py:23, (3) schedule/service.py:142 и (4) app.py:149. При пошаговом "
        "выполнении применены команды просмотра точек останова (b), продолжения (c), инспекции "
        "переменных (p), анализа стека вызовов Call Stack (w), шага с обходом Step Over (n) и шага "
        "с заходом внутрь функции Step Into (s).",
        first_line_indent=0.75,
    )
    add_embedded_image(
        doc,
        "day6_pdb_part1.png",
        "Рисунок 1 — Сессия отладчика pdb (часть 1): установка 4 точек останова и инспекция '      ' в hash_password()",
    )
    add_embedded_image(
        doc,
        "day6_pdb_part2.png",
        "Рисунок 2 — Сессия отладчика pdb (часть 2): проверка nan, слота 03:17, ghost_owner_999, Call Stack (w) и Step Into (s)",
    )

    # 5. Исправленные ошибки + До/После
    add_section_heading(doc, "5. Описание исправленных ошибок и код «До / После»")

    add_subsection_heading(doc, "5.1. Исправление BUG-001 и BUG-002")
    add_bug_passport(doc, [
        ["ID ошибки", "BUG-001"],
        ["Название", "Приём пробельного пароля и пустого номера телефона"],
        ["Условия возникновения", "Регистрация владельца с паролем '      ' (6 пробелов) или пустым телефоном."],
        ["Ожидаемое поведение", "Отклонение с исключением ValidationError."],
        ["Фактическое поведение", "Пользователь успешно создавался с пробельным паролем."],
        ["Причина", "В hash_password() проверялась длина len(password) без .strip(), а телефон не валидировался."],
        ["Способ исправления", "Добавлены проверка len(password.strip()) >= 6, isinstance(..., str) и проверка непустого телефона в register_user()."],
        ["Результат", "Ошибка устранена"],
    ])
    doc.add_paragraph().paragraph_format.space_after = Pt(4)
    add_bug_passport(doc, [
        ["ID ошибки", "BUG-002"],
        ["Название", "Пропуск float('nan'), Inf и bool в весе питомца и интервале прививки"],
        ["Условия возникновения", "Передача weight_kg=float('nan') / True в add_pet() или interval_days=True в add_vaccination()."],
        ["Ожидаемое поведение", "Выброс ValidationError с понятным сообщением."],
        ["Фактическое поведение", "Сравнения <= 0 и > 200 для NaN возвращали False, и NaN записывался в карту питомца."],
        ["Причина", "Отсутствовали проверки math.isfinite() и isinstance(..., bool)."],
        ["Способ исправления", "В validate_pet_input() и calculate_next_due_date() добавлены проверки типа и math.isfinite()."],
        ["Результат", "Ошибка устранена"],
    ])
    add_embedded_image(
        doc,
        "day6_diff_bug001_002.png",
        "Рисунок 3 — Исходный код auth/security.py и emkp/validation.py ДО и ПОСЛЕ исправления BUG-001 и BUG-002",
    )

    add_subsection_heading(doc, "5.2. Исправление BUG-003 и BUG-004")
    add_bug_passport(doc, [
        ["ID ошибки", "BUG-003"],
        ["Название", "Бронирование и перенос приёма вне рабочего графика клиники"],
        ["Условия возникновения", "Передача времени 03:17 или 14:15 в book_appointment() / reschedule_appointment()."],
        ["Ожидаемое поведение", "Разрешены только слоты в окне 09:00–20:00 с шагом 30 минут."],
        ["Фактическое поведение", "Запись создавалась на 03:17 ночи без ошибок."],
        ["Причина", "Проверялась только занятость слота (_ensure_slot_free), но не попадание в сетку расписания."],
        ["Способ исправления", "В slots.py добавлена функция is_valid_slot(), вызываемая из ScheduleService._ensure_slot_valid()."],
        ["Результат", "Ошибка устранена"],
    ])
    doc.add_paragraph().paragraph_format.space_after = Pt(4)
    add_bug_passport(doc, [
        ["ID ошибки", "BUG-004"],
        ["Название", "Привязка ЭМКП к несуществующему owner_id и уязвимость CLI к EOFError/IndexError"],
        ["Условия возникновения", "Вызов add_pet(..., owner_id='ghost_owner_999') либо пустой список врачей / EOF в CLI."],
        ["Ожидаемое поведение", "Исключение NotFoundError/ValidationError при неверном owner_id; безопасный выход в CLI."],
        ["Фактическое поведение", "Создавалась карта на несуществующего владельца; при EOF меню завершалось падением."],
        ["Причина", "Отсутствовала сверка target_owner с AuthService и обработка EOFError в main.py."],
        ["Способ исправления", "Добавлена проверка auth_service.get_user(target_owner) и роли OWNER в app.py; добавлена защита в main.py."],
        ["Результат", "Ошибка устранена"],
    ])
    add_embedded_image(
        doc,
        "day6_diff_bug003_004.png",
        "Рисунок 4 — Исходный код schedule/service.py и app.py ДО и ПОСЛЕ исправления BUG-003 и BUG-004",
    )

    # 6. Система логирования
    add_section_heading(doc, "6. Организация системы логирования (application.log)")
    add_body_paragraph(
        doc,
        "Для фиксации событий в ходе работы приложения создан модуль src/vetcare/infrastructure/logger.py "
        "(устранена проблема BUG-005). Параметры файла журнала (application.log) и уровня детализации "
        "(DEBUG) задаются через AppConfig в config/settings.py. Используются все пять уровней "
        "логирования (DEBUG, INFO, WARNING, ERROR, CRITICAL) с временной меткой, уровнем и источником.",
        first_line_indent=0.75,
    )
    add_body_paragraph(
        doc,
        "Для защиты конфиденциальных данных в обработчик файла встроен фильтр SensitiveDataFilter "
        "(функция sanitize_log_text()), который автоматически маскирует поля password, token, secret, "
        "jwt, salt и длинные токены маркером ***REDACTED*** перед записью в файл.",
        first_line_indent=0.75,
    )
    add_figure_caption(doc, "Листинг 1 — Фильтр маскировки конфиденциальных данных (src/vetcare/infrastructure/logger.py):")
    logger_code = (
        "_KV_SECRET_PATTERN = re.compile(\n"
        "    r\"(?i)\\b(password|passwd|pwd|token|secret|jwt|salt|password_hash|api_key)\\b\"\n"
        "    r\"\\s*([=:])\\s*(['\\\"]?)([^'\\\",\\s;\\]\\)]+)\\3\"\n"
        ")\n"
        "_HEX_TOKEN_PATTERN = re.compile(r\"\\b[0-9a-fA-F]{32,}\\b\")\n\n"
        "def sanitize_log_text(message: str) -> str:\n"
        "    masked = _KV_SECRET_PATTERN.sub(r\"\\1\\2\\3***REDACTED***\\3\", message)\n"
        "    return _HEX_TOKEN_PATTERN.sub(\"***REDACTED***\", masked)\n\n"
        "class SensitiveDataFilter(logging.Filter):\n"
        "    def filter(self, record: logging.LogRecord) -> bool:\n"
        "        record.msg = sanitize_log_text(record.getMessage())\n"
        "        record.args = None\n"
        "        return True"
    )
    add_code_block(doc, logger_code, font_size=8.0)
    add_embedded_image(
        doc,
        "day6_application_log.png",
        "Рисунок 5 — Записи реального журнала application.log (DEBUG, INFO, WARNING без паролей и токенов)",
    )

    # 7. Повторное тестирование
    add_section_heading(doc, "7. Результаты повторного тестирования после отладки")
    retest_headers = ["№", "Проверяемый сценарий", "Результат до исправления", "Результат после исправления"]
    retest_rows = [
        [
            "1",
            "Запуск приложения и логирование (BUG-005)",
            "События не записывались в файл; единого логгера не было.",
            "Все этапы запуска, операций, ошибок и завершения пишутся в application.log; пароли и токены замаскированы.",
        ],
        [
            "2",
            "Авторизация и регистрация (BUG-001)",
            "Пароль '      ' и пустой телефон проходили проверку.",
            "Пробельные пароли и пустой телефон отклоняются ValidationError с записью WARNING.",
        ],
        [
            "3",
            "Обработка пустых/невалидных данных (BUG-002)",
            "Вес float('nan') и True сохранялись в ЭМКП.",
            "NaN, Inf и bool блокируются ValidationError до записи в карту питомца.",
        ],
        [
            "4",
            "Работа с основными функциями (BUG-003, BUG-004)",
            "Создавалась запись на 03:17 ночи и ЭМКП с owner_id='ghost_owner_999'.",
            "Внеграфиковые слоты и несуществующий owner_id отклоняются (ValidationError / NotFoundError).",
        ],
        [
            "5",
            "Обработка ошибок и регрессия (22 теста)",
            "На момент Дня 5 было 15 тестов без проверок NaN, слотов 03:17 и логгера.",
            "Все 22 теста pytest пройдены успешно (100% PASS), регрессий не выявлено.",
        ],
    ]
    add_styled_table(doc, retest_headers, retest_rows, [0.9, 3.6, 5.2, 7.3])
    add_embedded_image(
        doc,
        "day6_pytest.png",
        "Рисунок 6 — Прохождение всех 22 тестов в pytest после отладки и внедрения логирования",
    )

    # 8. GitHub и коммит
    add_section_heading(doc, "8. Ссылка на GitHub-репозиторий и скриншот коммита")
    add_body_paragraph(
        doc,
        "Перед коммитом проверена работа .gitignore (git check-ignore -v application.log -> "
        ".gitignore:16:*.log), подтвердившая, что файлы журналов и временные отчёты не попадают в Git.",
    )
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
        "day6_git_log.png",
        "Рисунок 7 — История последних коммитов Git (git log -n 2 --stat)",
    )

    # 9. Контрольные вопросы
    add_section_heading(doc, "9. Ответы на контрольные вопросы к Дню 6")
    qa_list = [
        (
            "1. Что такое отладка программного обеспечения?",
            "Отладка — это процесс поиска, воспроизведения, анализа причин и устранения ошибок "
            "в исходном коде с помощью отладчиков, точек останова и журналов работы программы.",
        ),
        (
            "2. Чем синтаксическая ошибка отличается от логической?",
            "Синтаксическая ошибка нарушает правила языка и не даёт программе запуститься (SyntaxError). "
            "Логическая ошибка не вызывает сбоя запуска, но приводит к неверному результату работы "
            "(например, бронирование приёма на 03:17 ночи).",
        ),
        (
            "3. Что такое Runtime Error?",
            "Ошибка времени выполнения (Runtime Error) — это сбой, возникающий непосредственно при "
            "выполнении программы из-за некорректных данных или состояния (IndexError, EOFError, TypeError).",
        ),
        (
            "4. Для чего используются точки останова?",
            "Точки останова (Breakpoints) приостанавливают выполнение программы в нужной строке кода, "
            "чтобы разработчик мог проверить значения переменных, условия и маршрут выполнения.",
        ),
        (
            "5. Чем Step Into отличается от Step Over?",
            "Step Over (n в pdb) выполняет текущую строку целиком, не заходя внутрь вызываемых "
            "функций. Step Into (s в pdb) входит внутрь вызываемой функции и останавливается на её первой строке.",
        ),
        (
            "6. Что такое Call Stack?",
            "Стек вызовов (Call Stack) — это цепочка активных вложенных вызовов функций от точки "
            "запуска программы до текущей позиции отладчика (в pdb просматривается командой w).",
        ),
        (
            "7. Для чего используются Chrome DevTools?",
            "Chrome DevTools — встроенный инструментарий браузера для отладки клиентского JS-кода, "
            "инспектирования DOM и CSS, анализа сетевых запросов (Network) и поиска ошибок в консоли.",
        ),
        (
            "8. Что такое логирование и зачем оно необходимо?",
            "Логирование — это запись хронологических событий работы программы в файл (application.log) "
            "для диагностики сбоев и контроля действий без подключения интерактивного отладчика.",
        ),
        (
            "9. Чем уровни INFO, WARNING и ERROR отличаются друг от друга?",
            "INFO фиксирует штатные события (запуск, вход, запись), WARNING — потенциальные проблемы "
            "и отказы валидации (конфликт слота, неверный пароль), ERROR — сбои выполнения операций.",
        ),
        (
            "10. Почему нельзя сохранять пароли пользователей в логах?",
            "Журналы хранятся в открытом тексте, и попадание туда паролей или токенов ведёт к "
            "компрометации учётных записей. В VetCare секреты дополнительно блокируются SensitiveDataFilter.",
        ),
        (
            "11. Что такое регрессионное тестирование?",
            "Это повторный запуск полного набора тестов после исправления багов для проверки, что "
            "новые правки не сломали ранее работавшие функции.",
        ),
        (
            "12. Почему после исправления ошибки необходимо повторно проверять приложение?",
            "Повторная проверка подтверждает, что баг устранён на всех граничных случаях и не "
            "вызвал побочных сбоев в смежных модулях.",
        ),
    ]
    for q, a in qa_list:
        add_body_paragraph(doc, "", bold_prefix=q, space_after=2)
        add_body_paragraph(doc, a, bold_prefix="Ответ: ", first_line_indent=0.5, space_after=6)

    # 10. Вывод
    add_section_heading(doc, "10. Вывод по выполненной работе")
    add_body_paragraph(
        doc,
        "В рамках шестого дня практики изучена классификация ошибок ПО, выполнена пошаговая "
        "отладка приложения VetCare в отладчике pdb с установкой 4 точек останова и анализом "
        "стека вызовов, найдены и устранены 4 реальные ошибки (BUG-001..BUG-004). Разработана "
        "и внедрена система логирования в файл application.log с уровнями DEBUG–CRITICAL и "
        "фильтром SensitiveDataFilter для защиты секретов. Повторное и регрессионное тестирование "
        "подтвердило успешное прохождение всех 22 тестов pytest, а изменения зафиксированы в Git.",
        first_line_indent=0.75,
    )

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUTPUT_PATH))
    print(f"Saved Day 6 report to: {OUTPUT_PATH}")


if __name__ == "__main__":
    build_report_day6()
