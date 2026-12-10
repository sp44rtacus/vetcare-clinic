"""Генератор отчёта по практической работе (День 11) в формате .docx."""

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
from generate_report_day2 import add_code_block  # noqa: E402
from generate_report_day5 import add_embedded_image  # noqa: E402


OUTPUT_PATH = ROOT_DIR / "docs" / "Отчет_День11_Ундун.docx"


def build_title_page_day11(doc: Document) -> None:
    """Формирует титульный лист отчёта по одиннадцатому дню практики."""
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
        "День 11. Инспекция программного кода и рефакторинг",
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


def build_report_day11() -> None:
    """Создаёт полный .docx-отчёт по одиннадцатому дню практики."""
    doc = Document()

    for section in doc.sections:
        section.top_margin = Cm(2.0)
        section.bottom_margin = Cm(2.0)
        section.left_margin = Cm(2.5)
        section.right_margin = Cm(1.5)

    build_title_page_day11(doc)

    # 1. Цель и задачи
    add_section_heading(doc, "1. Цель и задачи работы")
    add_body_paragraph(
        doc,
        "Проведение инспекции исходного кода. Проверка соблюдения стандартов программирования, "
        "выявление проблем качества кода и выполнение рефакторинга.",
        bold_prefix="Тема дня: ",
    )
    add_body_paragraph(
        doc,
        "провести комплексную ручную и автоматическую (Ruff) инспекцию исходного кода проекта "
        "«VetCare» на соответствие стандартам CODING_STANDARDS.md, подготовить чек-лист минимум из "
        "25 пунктов, выявить дублирование, избыточную сложность и магические числа, выполнить "
        "рефакторинг без изменения внешнего поведения программы и подтвердить стабильность тестами.",
        bold_prefix="Цель работы: ",
    )

    # 2. Теоретическая часть
    add_section_heading(doc, "2. Теоретическая часть")

    add_subsection_heading(doc, "2.1. Инспекция программного кода (Code Review)")
    add_body_paragraph(
        doc,
        "Инспекция кода — систематический разбор исходного текста программы с целью поиска "
        "архитектурных недочётов, нарушений стандартов и потенциальных дефектов до слияния в основную "
        "ветку. В отличие от тестирования (проверяет внешнее поведение при запуске), Code Review "
        "оценивает внутреннюю структуру, читаемость и поддерживаемость кода.",
        first_line_indent=0.75,
    )

    add_subsection_heading(doc, "2.2. Стандарты кодирования")
    add_body_paragraph(
        doc,
        "Единые правила проекта (в VetCare — docs/CODING_STANDARDS.md, PEP 8, PEP 257) регламентируют "
        "именование (PascalCase для классов, snake_case для функций и переменных, UPPER_SNAKE_CASE для "
        "констант), отступы в 4 пробела, длину строки <= 100 символов, порядок импортов, аннотации "
        "типов, обработку ошибок через доменные исключения и отсутствие мёртвого кода.",
        first_line_indent=0.75,
    )

    add_subsection_heading(doc, "2.3. Проблемы качества кода (Code Smells)")
    add_bullet(doc, "признак архитектурного или структурного недостатка, усложняющего поддержку.", bold_prefix="Code Smell — ")
    add_bullet(doc, "повторяющаяся логика в разных местах (нарушение DRY).", bold_prefix="Code Duplication — ")
    add_bullet(doc, "слишком длинный метод или «Божественный объект» (God Object), берущий на себя чужую ответственность (нарушение SRP).", bold_prefix="Long Method / God Object / SRP — ")
    add_bullet(doc, "безымянные числовые/строковые литералы в коде, глубокая вложенность условий.", bold_prefix="Magic Numbers и вложенность — ")
    add_bullet(doc, "желательно слабое зацепление между модулями (low Coupling) и высокая сфокусированность внутри модуля (high Cohesion).", bold_prefix="Coupling и Cohesion — ")

    add_subsection_heading(doc, "2.4. Приёмы рефакторинга")
    add_body_paragraph(
        doc,
        "Рефакторинг улучшает внутреннее устройство кода без изменения внешнего поведения: "
        "Extract Method (выделение метода), Rename Variable (переименование), Extract Class, "
        "Remove Duplicate Code (устранение дублей), Replace Magic Number with Constant (вынос констант), "
        "Simplify Conditional (упрощение ветвлений, ранние возвраты).",
        first_line_indent=0.75,
    )

    # 3. Подготовка и проверяемый проект
    add_section_heading(doc, "3. Подготовка проекта к инспекции")
    add_styled_table(
        doc,
        ["Параметр подготовки", "Зафиксированное значение"],
        [
            ["Стартовый коммит инспекции", "02ad657 (ветка main, чистое рабочее дерево)"],
            ["Рабочая ветка Дня 11", "refactor/code-quality"],
            ["Стартовый запуск (--demo)", "Выполнен успешно (5 сценариев PASSED)"],
            ["Стартовый прогон автотестов", "69 passed in 11.19s"],
            ["Инструмент статического анализа", "Ruff 0.17.7 (конфигурация под CODING_STANDARDS.md: line-length=100)"],
        ],
        [5.5, 11.5],
    )

    # 4. Чек-лист инспекции
    add_section_heading(doc, "4. Чек-лист инспекции (docs/CODE_REVIEW_CHECKLIST.md)")
    add_body_paragraph(
        doc,
        "Разработан полный чек-лист из 30 пунктов по всем 10 обязательным категориям с отметками "
        "«Выполнено», «Не выполнено» и «Не применимо». На момент первичной инспекции: 18 пунктов "
        "выполнено, 10 — не выполнено (по длине строк, порядку импортов, сложности CLI, дублям в "
        "сервисах, магическим числам, неполной типизации и лишним импортам), 2 — не применимо (веб/SQL).",
        first_line_indent=0.75,
    )
    add_embedded_image(
        doc,
        "day11_04_checklist_preview.png",
        "Рисунок 1 — Фрагмент заполненного чек-листа инспекции CODE_REVIEW_CHECKLIST.md (30 пунктов)",
    )

    # 5. Результаты проверки исходного кода
    add_section_heading(doc, "5. Результаты инспекции 7 ключевых файлов проекта")
    add_styled_table(
        doc,
        ["ID", "Файл и участок", "Обнаруженная проблема качества", "Категория", "Приоритет"],
        [
            ["CR-01", "main.py (_handle_cli_command)", "Цикломатическая сложность C901 = 14 > 10, монолитный if/elif", "Сложность / Читаемость", "Высокий"],
            ["CR-02", "main.py (run_e2e_integration_demo)", "Функция > 80 строк (нарушение лимита 50 строк стандарта)", "Long Method", "Высокий"],
            ["CR-03", "emkp/service.py:112, 223", "Дублирование проверки доступа к карте владельца в 2 методах", "Дублирование", "Высокий"],
            ["CR-04", "schedule/service.py:225, 242", "Дублирование проверки роли VET и принадлежности приёма", "Дублирование", "Высокий"],
            ["CR-05", "app.py:29-31", "Инициализация logger = get_logger() внутри блока импортов (# noqa: E402)", "Структура / PEP 8", "Средний"],
            ["CR-06", "validators.py, emkp/validation.py, auth, main", "Магические числа (6, 128, 0.01, 200.0, 365, 14, 100_000, 'srv_primary')", "Magic Numbers", "Средний"],
            ["CR-07", "main.py:26 (_seed_initial_staff)", "Неполная аннотация возвращаемого типа -> tuple", "Типизация", "Низкий"],
            ["CR-08", "src/, tests/, config/", "17 несортированных блоков импортов (I001)", "Форматирование", "Средний"],
            ["CR-09", "src/, tests/", "37 строк длиннее 100 символов (E501)", "Форматирование", "Низкий"],
            ["CR-10", "tests/ (День 5, 6, 7)", "Неиспользуемые импорты (F401) и переменная owner (F841)", "Лишний код", "Средний"],
            ["CR-11", "auth/service.py, emkp/service.py", "Устаревший timezone.utc вместо datetime.UTC (UP017)", "Модернизация", "Низкий"],
            ["CR-12", "domain/entities.py", "Ручной миксин (str, Enum) вместо StrEnum (UP042)", "Модернизация", "Низкий"],
        ],
        [1.3, 4.0, 6.2, 3.2, 2.3],
    )
    add_embedded_image(
        doc,
        "day11_01_code_before.png",
        "Рисунок 2 — Скриншот проблемных участков исходного кода ДО рефакторинга (app.py, main.py)",
    )

    # 6. Статический анализ
    add_section_heading(doc, "6. Результаты статического анализа (Ruff 0.17.7)")
    add_body_paragraph(
        doc,
        "Первичный запуск python -m ruff check --select E,F,W,I,B,UP,SIM,C901 --line-length 100 src tests config "
        "выявил 63 замечания. Критичными для сопровождения признаны высокая сложность функции (C901), "
        "мёртвый код (F401, F841) и несортированные импорты (I001). Превышения длины строки (E501) и "
        "обновление до Python 3.12 идиом (UTC, StrEnum) также приняты к исправлению для полного "
        "соответствия CODING_STANDARDS.md.",
        first_line_indent=0.75,
    )
    add_embedded_image(
        doc,
        "day11_02_ruff_before.png",
        "Рисунок 3 — Результаты статического анализа Ruff ДО рефакторинга (63 замечания)",
    )

    # 7. Выполненный рефакторинг
    add_section_heading(doc, "7. Описание выполненного рефакторинга (REFACTORING_REPORT.md)")
    add_bullet(
        doc,
        "монолитный _handle_cli_command() заменён словарём диспетчеризации CLI_COMMANDS и 7 небольшими функциями (_cli_show_catalog .. _cli_exit); длинная run_e2e_integration_demo() разбита на 5 отдельных сценариев _demo_scenario_init .. _demo_scenario_visit.",
        bold_prefix="Extract Method + Dispatch Table (main.py): ",
    )
    add_bullet(
        doc,
        "в EmkpService выделен метод _require_pet_access(), в ScheduleService — _require_assigned_vet().",
        bold_prefix="Remove Duplicate Code (emkp/service.py, schedule/service.py): ",
    )
    add_bullet(
        doc,
        "пороги валидации (MIN_EMAIL_LEN, MAX_PASSWORD_LEN, MIN_WEIGHT_KG, MAX_WEIGHT_KG, DEFAULT_VACCINATION_INTERVAL_DAYS, DEFAULT_PBKDF2_ITERATIONS, DEFAULT_CLI_BREED, DEFAULT_CLI_SERVICE_ID) вынесены на уровень модулей.",
        bold_prefix="Replace Magic Number with Constant: ",
    )
    add_bullet(
        doc,
        "в app.py строка logger = get_logger() перемещена после всех импортов; удалены F401/F841; перечисления переведены на StrEnum; timezone.utc заменён на UTC; настроена секция [tool.ruff] в pyproject.toml и перенесены длинные строки <= 100 символов.",
        bold_prefix="PEP 8, типизация и модернизация Python 3.12: ",
    )
    add_code_block(
        doc,
        "[tool.ruff]\n"
        "line-length = 100\n"
        'target-version = "py312"\n\n'
        "[tool.ruff.lint]\n"
        'select = ["E", "F", "W", "I", "B", "UP", "SIM", "C901"]\n'
        'ignore = ["E402"]',
    )
    add_embedded_image(
        doc,
        "day11_03_code_after.png",
        "Рисунок 4 — Скриншот исходного кода ПОСЛЕ рефакторинга (app.py, CLI_COMMANDS в main.py, _require_pet_access)",
    )

    # 8. Сравнение До / После
    add_section_heading(doc, "8. Сравнение состояния кода «До / После»")
    add_styled_table(
        doc,
        ["Показатель качества", "До рефакторинга", "После рефакторинга"],
        [
            ["Замечания статического анализа Ruff (всего)", "63", "0 (All checks passed!)"],
            ["Строки длиннее 100 символов (E501)", "37", "0"],
            ["Неотсортированные импорты (I001)", "17", "0"],
            ["Неиспользуемые импорты и переменные (F401, F841)", "3", "0"],
            ["Функции со сложностью C901 > 10", "1 (C901 = 14)", "0"],
            ["Дублирующиеся проверки прав доступа в сервисах", "2", "0"],
            ["Устаревшие конструкции Python 3.12 (UP017, UP042)", "5", "0"],
            ["Автоматические тесты pytest (и режим --demo)", "69 passed", "70 passed (0 failed)"],
        ],
        [7.5, 4.5, 5.0],
    )

    # 9. Повторное тестирование и Git
    add_section_heading(doc, "9. Результаты повторного тестирования и фиксация в Git")
    add_body_paragraph(
        doc,
        "После завершения рефакторинга повторно запущены статический анализатор "
        "python -m ruff check src tests config (0 ошибок), режим демонстрации python src/vetcare/main.py --demo "
        "и весь тестовый набор python -m pytest -q (70 passed in 20.38s, включая проверку наличия "
        "документации Дня 11 в test_structure.py). Изменения зафиксированы в ветке refactor/code-quality "
        "и объединены с веткой main (https://github.com/sp44rtacus/vetcare-clinic).",
        first_line_indent=0.75,
    )
    add_embedded_image(
        doc,
        "day11_05_ruff_and_pytest_after.png",
        "Рисунок 5 — Повторная проверка ПОСЛЕ рефакторинга: Ruff (0 ошибок), --demo и 70 passed",
    )

    # 10. Контрольные вопросы
    add_section_heading(doc, "10. Ответы на контрольные вопросы")
    qa_list = [
        (
            "1. Что такое инспекция программного кода?",
            "Это формализованная проверка исходного текста программы на наличие логических изъянов, "
            "нарушений стандартов кодирования, дублирования и уязвимостей без выполнения кода (ручная "
            "или с помощью статического анализа).",
        ),
        (
            "2. Чем Code Review отличается от тестирования?",
            "Тестирование проверяет внешнее поведение программы на наборе входов, а Code Review оценивает "
            "внутреннее качество, читаемость, архитектуру и соответствие стандартам самого исходного кода.",
        ),
        (
            "3. Что такое Code Smell?",
            "Это «запах кода» — не баг сам по себе, но симптом глубокого структурного недостатка "
            "(длинная функция, дублирование, магические числа, тесная связность), усложняющего развитие проекта.",
        ),
        (
            "4. Почему дублирование кода считается проблемой?",
            "При изменении бизнес-правила приходится искать и править все копии вручную; если одну копию "
            "пропустить, в приложении возникают трудноуловимые расхождения и регрессии.",
        ),
        (
            "5. Что такое принцип единственной ответственности (SRP)?",
            "Принцип SOLID, согласно которому каждый модуль, класс или функция должны иметь только одну "
            "чёткую область ответственности и единственную причину для изменения.",
        ),
        (
            "6. Для чего используется статический анализ?",
            "Для автоматического поиска синтаксических аномалий, мёртвого кода, нарушений PEP 8, "
            "устаревших идиом языка и высокой цикломатической сложности без запуска приложения.",
        ),
        (
            "7. Чем рефакторинг отличается от исправления функциональной ошибки?",
            "Исправление ошибки (bugfix) меняет внешнее поведение программы на правильное, а рефакторинг "
            "изменяет только внутреннюю структуру кода при полном сохранении его внешнего поведения.",
        ),
        (
            "8. Что такое Magic Number?",
            "Это встроенное в логику безымянное число (например, 365, 14, 200.0) или строка, назначение "
            "которых неочевидно без контекста; их следует заменять именованными константами.",
        ),
        (
            "9. Почему после рефакторинга необходимо повторно запускать тесты?",
            "Чтобы гарантировать, что перестройка внутренней структуры (разделение функций, перенос "
            "импортов, замена миксинов) не нарушила существующую работоспособность системы.",
        ),
        (
            "10. Может ли программа работать правильно, но иметь низкое качество исходного кода?",
            "Да. Неструктурированный код с дублями, глобальным состоянием и длинными функциями может "
            "временно проходить тесты, но каждое следующее изменение в нём будет крайне дорогим и хрупким.",
        ),
    ]
    for q, a in qa_list:
        add_body_paragraph(doc, "", bold_prefix=q, space_after=2)
        add_body_paragraph(doc, a, bold_prefix="Ответ: ", first_line_indent=0.5, space_after=6)

    # 11. Выводы
    add_section_heading(doc, "11. Выводы по выполненной работе")
    add_body_paragraph(
        doc,
        "В ходе одиннадцатого дня практики проведена комплексная инспекция проекта «VetCare»: "
        "подготовлен чек-лист CODE_REVIEW_CHECKLIST.md на 30 пунктов, проанализированы 7 ключевых "
        "модулей (выявлены проблемы CR-01..CR-12) и выполнен статический анализ Ruff (63 замечания до "
        "рефакторинга). Применены приёмы Extract Method + Dispatch Table в CLI, Remove Duplicate Code "
        "в сервисах ЭМКП и расписания, Replace Magic Number with Constant, а также приведены в порядок "
        "импорты, аннотации, длины строк и конструкции Python 3.12. В результате число предупреждений "
        "Ruff снижено с 63 до 0, а прогон --demo и все 70 автотестов pytest подтверждают полное "
        "сохранение работоспособности приложения.",
        first_line_indent=0.75,
    )

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUTPUT_PATH))
    print(f"Saved Day 11 report to: {OUTPUT_PATH}")


if __name__ == "__main__":
    build_report_day11()
