"""Генератор отчёта по практической работе (День 10) в формате .docx."""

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
from generate_report_day9 import add_screenshot  # noqa: E402


OUTPUT_PATH = ROOT_DIR / "docs" / "Отчет_День10_Ундун.docx"


def build_title_page_day10(doc: Document) -> None:
    """Формирует титульный лист отчёта по десятому дню практики."""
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
        "День 10. Автоматизированное тестирование и настройка CI",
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


def build_report_day10() -> None:
    """Создаёт полный .docx-отчёт по десятому дню практики."""
    doc = Document()

    for section in doc.sections:
        section.top_margin = Cm(2.0)
        section.bottom_margin = Cm(2.0)
        section.left_margin = Cm(2.5)
        section.right_margin = Cm(1.5)

    build_title_page_day10(doc)

    # 1. Цель и задачи
    add_section_heading(doc, "1. Цель и задачи работы")
    add_body_paragraph(
        doc,
        "Изучение автоматизированного тестирования. Настройка Vitest (и аналога pytest для Python), "
        "разработка модульных тестов, проверка покрытия кода и настройка непрерывной интеграции (CI).",
        bold_prefix="Тема дня: ",
    )
    add_body_paragraph(
        doc,
        "освоить принципы модульного автоматизированного тестирования, настроить тестовую среду и "
        "инструмент измерения покрытия кода для проекта «VetCare» на Python 3.12 (pytest + pytest-cov), "
        "разработать набор параметризованных модульных тестов, достичь целевого покрытия (>= 60%), "
        "настроить автоматический запуск тестов в GitHub Actions (.github/workflows/tests.yml) и "
        "проверить реакцию CI как на успешный прогон, так и на намеренное падение теста.",
        bold_prefix="Цель работы: ",
    )

    # 2. Теоретическая часть
    add_section_heading(doc, "2. Теоретическая часть")

    add_subsection_heading(doc, "2.1. Автоматизированное тестирование")
    add_body_paragraph(
        doc,
        "Автоматизированное тестирование — это выполнение проверок программного продукта с помощью "
        "специализированного кода и тестовых раннеров без ручного ввода действий человеком. В отличие "
        "от ручного тестирования (где инженер оценивает UX, исследовательские сценарии и визуальную "
        "вёрстку), автотесты детерминированы, запускаются за секунды при каждом изменении и исключают "
        "человеческий фактор в регрессии. Ограничение автоматизации — необходимость поддерживать код "
        "тестов и невозможность автоматически оценить субъективное удобство интерфейса.",
        first_line_indent=0.75,
    )

    add_subsection_heading(doc, "2.2. Модульное тестирование (Unit Testing)")
    add_body_paragraph(
        doc,
        "Unit Testing проверяет минимальные изолированные единицы логики (отдельные функции и методы). "
        "Для надёжности модульного теста подготавливаются изолированные входные данные, вызывается "
        "тестируемая функция без внешних сервисов (или с mock/stub) и сравнивается фактический "
        "результат с эталонным (Arrange — Act — Assert).",
        first_line_indent=0.75,
    )

    add_subsection_heading(doc, "2.3. Vitest и выбор тестового стека для VetCare (Python)")
    add_body_paragraph(
        doc,
        "В экосистеме JavaScript/TypeScript для модульного тестирования применяется быстрый тестовый "
        "фреймворк Vitest: тесты организуются в файлах *.test.js, группируются блоками describe(), "
        "описываются кейсами test() / it(), а проверки выполняются функцией expect() с матчерами "
        "toBe(), toEqual(), toThrow(). Согласно ТЗ, проект VetCare написан на Python 3.12+, поэтому "
        "переписывать его на JS не требуется — выбран прямой индустриальный аналог для Python: "
        "pytest + pytest-cov (coverage.py). В pytest вместо describe/it используются функции test_*(), "
        "параметризация @pytest.mark.parametrize(...) заменяет it.each(), а утверждения assert и "
        "контекстный менеджер pytest.raises(...) выполняют роль expect().toBe() и expect().toThrow().",
        first_line_indent=0.75,
    )

    add_subsection_heading(doc, "2.4. Покрытие кода тестами (Code Coverage)")
    add_bullet(doc, "доля выполненных инструкций (statements) программы.", bold_prefix="Statement Coverage — ")
    add_bullet(doc, "доля пройденных веток всех условных переходов (if/else).", bold_prefix="Branch Coverage — ")
    add_bullet(doc, "доля функций и методов, вызванных хотя бы один раз.", bold_prefix="Function Coverage — ")
    add_bullet(doc, "доля исполняемых строк кода, выполненных при прогоне.", bold_prefix="Line Coverage — ")
    add_body_paragraph(
        doc,
        "В отличие от покрытия требований (День 8, 83.3% — связь FR с тест-кейсами), покрытие кода "
        "показывает техническую долю выполненных строк, функций и ветвей исходного кода.",
        first_line_indent=0.75,
    )

    add_subsection_heading(doc, "2.5. Непрерывная интеграция (CI) и GitHub Actions")
    add_body_paragraph(
        doc,
        "Непрерывная интеграция (CI) — практика автоматической сборки и тестирования кода при каждом "
        "push или Pull Request. В GitHub Actions сценарий описывается YAML-файлом (.github/workflows/tests.yml), "
        "который поднимает виртуальную машину ubuntu-latest, устанавливает зависимости и запускает pytest. "
        "При провале хотя бы одного теста CI блокирует слияние кода со статусом Failure.",
        first_line_indent=0.75,
    )

    # 3. Анализ проекта и выбор функций
    add_section_heading(doc, "3. Анализ проекта и выбор функций для автоматизации")
    add_body_paragraph(
        doc,
        "Для изолированного модульного тестирования отобраны 7 реальных функций/групп из ключевых "
        "модулей VetCare, имеющих чёткие входы, детерминированный выход и высокую бизнес-значимость:",
        first_line_indent=0.75,
    )
    add_styled_table(
        doc,
        ["ID", "Функция и файл модуля", "Назначение", "Причина автоматизации"],
        [
            ["UT-F1", "validate_email_address() (validators.py)", "Нормализация и проверка e-mail", "Входной фильтр регистрации, регулярные выражения"],
            ["UT-F2", "validate_phone_number() (validators.py)", "Проверка формата и 7..15 цифр", "Граничные длины и допустимые разделители"],
            ["UT-F3", "validate_number_range() (validators.py)", "Контроль границ, NaN, Inf, bool", "Много краевых случаев при вводе веса животных"],
            ["UT-F4", "hash_password() / verify_password() (security.py)", "PBKDF2-хэширование и сверка", "Критичная функция безопасности (NFR-02)"],
            ["UT-F5", "generate_daily_slots() / is_valid_slot() (slots.py)", "Сетка слотов 09:00..20:00 (30 мин)", "Алгоритм расписания и граничные часы смены"],
            ["UT-F6", "calculate_next_due_date() / get_vaccination_status() (emkp/validation.py)", "Расчёт ревакцинации и статуса", "Календарная логика порогов ok / soon / overdue"],
            ["UT-F7", "sanitize_log_text() (logger.py)", "Маскировка паролей, токенов и хэшей", "Предотвращение утечек секретов в логах"],
        ],
        [1.5, 5.2, 4.7, 5.6],
    )

    # 4. Тестовая среда и настройка
    add_section_heading(doc, "4. Описание тестовой среды и настройка pytest + pytest-cov")
    add_body_paragraph(
        doc,
        "Тестирование настроено в ветке feature/automated-testing на Windows 11 с Python 3.12.10, "
        "pytest 9.2.0 и установленным плагином pytest-cov 7.1.0 (coverage 7.18.0). Зависимость "
        "pytest-cov>=6.0.0 добавлена в requirements.txt, а в pyproject.toml сконфигурированы "
        "параметры покрытия ветвей ([tool.coverage.run] source=['src/vetcare'], branch=true):",
        first_line_indent=0.75,
    )
    add_code_block(
        doc,
        "[tool.pytest.ini_options]\n"
        'pythonpath = [".", "src"]\n'
        'testpaths = ["tests"]\n'
        'addopts = "-ra"\n\n'
        "[tool.coverage.run]\n"
        'source = ["src/vetcare"]\n'
        "branch = true\n\n"
        "[tool.coverage.report]\n"
        "show_missing = true\n"
        "skip_empty = true",
    )
    add_screenshot(
        doc,
        "day10_01_tests_tree.png",
        "Рисунок 1 — Структура тестов, документации Дня 10 и конфигурации CI (.github/workflows/tests.yml)",
    )

    # 5. Разработанные модульные тесты
    add_section_heading(doc, "5. Разработанные автоматические тесты (tests/test_unit_day10.py)")
    add_body_paragraph(
        doc,
        "В файле tests/test_unit_day10.py реализовано 13 тестовых функций (30 параметризованных "
        "запусков UT-01..UT-13), покрывающих штатные сценарии, некорректные входные данные, "
        "граничные значения (0.01/200.0 кг, 7/15 цифр телефона, слоты 09:00/19:30 и 08:30/20:00) и исключения ValidationError.",
        first_line_indent=0.75,
    )
    add_screenshot(
        doc,
        "day10_02_source_functions.png",
        "Рисунок 2 — Исходный код тестируемых функций проекта (slots.py и security.py)",
    )
    add_screenshot(
        doc,
        "day10_03_unit_tests_code.png",
        "Рисунок 3 — Фрагмент разработанных модульных тестов в tests/test_unit_day10.py",
    )

    # 6. Результаты выполнения тестов
    add_section_heading(doc, "6. Результаты выполнения тестов")
    add_styled_table(
        doc,
        ["ID теста", "Проверяемая функция", "Ожидаемый результат", "Фактический результат", "Статус"],
        [
            ["UT-01", "validate_email_address (2 кейса)", "Нормализованный e-mail", "Совпадает", "Passed"],
            ["UT-02", "validate_email_address (5 невалидных)", "ValidationError", "ValidationError", "Passed"],
            ["UT-03", "validate_phone_number (7 и 15 цифр)", "Валидный номер", "Принят", "Passed"],
            ["UT-04", "validate_phone_number (6/16 цифр, буквы)", "ValidationError", "ValidationError", "Passed"],
            ["UT-05", "validate_number_range (границы/NaN/bool)", "0.01 и 200.0; ошибки на прочем", "Совпадает", "Passed"],
            ["UT-06", "hash_password + verify_password", "Уникальные соли; True / False", "True / False", "Passed"],
            ["UT-07", "hash_password (<6 символов / пробелы)", "ValidationError", "ValidationError", "Passed"],
            ["UT-08", "generate_daily_slots (09:00–20:00)", "22 слота (09:00..19:30)", "22 слота", "Passed"],
            ["UT-09", "generate_daily_slots (неверные часы)", "ValidationError", "ValidationError", "Passed"],
            ["UT-10", "is_valid_slot (6 границ и шаг)", "True (2) / False (4)", "True / False", "Passed"],
            ["UT-11", "calculate_next_due_date (+365, шаг 0)", "2027-12-01 / ValidationError", "Совпадает", "Passed"],
            ["UT-12", "get_vaccination_status (4 порога)", "ok, soon, soon, overdue", "Совпадает", "Passed"],
            ["UT-13", "sanitize_log_text (пароль/токен/hex)", "3 замены ***REDACTED***", "3 замены", "Passed"],
        ],
        [1.7, 5.2, 4.3, 3.6, 2.2],
    )
    add_screenshot(
        doc,
        "day10_04_pytest_output.png",
        "Рисунок 4 — Успешное выполнение всех 30 модульных тестов Дня 10 в консоли pytest",
    )

    # 7. Анализ покрытия кода
    add_section_heading(doc, "7. Анализ покрытия кода тестами (COVERAGE_REPORT.md)")
    add_body_paragraph(
        doc,
        "Полный прогон всего тестового набора проекта (69 тестов) с опциями --cov=src/vetcare "
        "--cov-branch показал высокий уровень покрытия, существенно превышающий учебный порог 60%:",
        first_line_indent=0.75,
    )
    add_styled_table(
        doc,
        ["Метрика покрытия", "Покрыто / Всего", "Значение", "Оценка относительно цели (>= 60%)"],
        [
            ["Statements (Операторы)", "789 / 898", "87.9%", "Цель превышена (+27.9%)"],
            ["Branches (Ветвления)", "155 / 218", "71.1%", "Цель превышена (+11.1%)"],
            ["Functions (Функции и методы)", "83 / 92", "90.2%", "Цель превышена (+30.2%)"],
            ["Lines (Исполняемые строки)", "789 / 898", "87.9%", "Цель превышена (+27.9%)"],
        ],
        [4.8, 3.6, 2.6, 6.0],
    )
    add_body_paragraph(
        doc,
        "Ключевые модули security.py, slots.py, entities.py и exceptions.py покрыты на 100%, "
        "logger.py — на 96%, emkp/validation.py — на 92%, validators.py — на 90%, app.py — на 89%. "
        "Непокрытые строки относятся к заготовкам веб-API (AuthService.require_role, get_session) и "
        "редкому аварийному обработчику except OSError при закрытии файлового лога (для них целесообразно "
        "добавить mock-тесты и тесты FastAPI TestClient на следующем этапе).",
        first_line_indent=0.75,
    )
    add_screenshot(
        doc,
        "day10_05_coverage_report.png",
        "Рисунок 5 — Отчёт о покрытии исходного кода (pytest --cov=src/vetcare --cov-branch)",
    )

    # 8. Настройка CI
    add_section_heading(doc, "8. Настройка непрерывной интеграции в GitHub Actions")
    add_body_paragraph(
        doc,
        "Создан файл конфигурации .github/workflows/tests.yml. При каждом push в ветки main, dev и "
        "feature/** или pull_request в main на раннере ubuntu-latest автоматически разворачивается "
        "Python 3.12, устанавливаются зависимости из requirements.txt и выполняется команда:\n"
        "python -m pytest -v --cov=src/vetcare --cov-branch --cov-report=term-missing --cov-fail-under=60.",
        first_line_indent=0.75,
    )

    # 9. Успешный и неуспешный запуск CI
    add_section_heading(doc, "9. Проверка успешного и намеренно неуспешного выполнения CI")
    add_styled_table(
        doc,
        ["Запуск CI", "Коммит и ветка", "Условие проверки", "Статус GitHub Actions"],
        [
            ["Run #1 (48652431834)", "2d88064 (feature/automated-testing)", "Все тесты корректны, покрытие 85% >= 60%", "Success (20s)"],
            ["Run #2 (48652851764)", "e803a68 (feature/automated-testing)", "Намеренно изменено ожидание len(slots) == 999", "Failure (31s, exit code 1)"],
            ["Финальный запуск (после восстановления)", "feature/automated-testing -> main", "Восстановлен assert len(slots) == 22, добавлена документация", "Success"],
        ],
        [4.2, 4.7, 4.9, 3.2],
    )
    add_screenshot(
        doc,
        "day10_06_ci_success.png",
        "Рисунок 6 — Успешное выполнение workflow «Automated Tests» в GitHub Actions (Run #1, Success)",
    )
    add_screenshot(
        doc,
        "day10_07_ci_failure.png",
        "Рисунок 7 — Намеренно неуспешное выполнение CI при поломке одного утверждения теста (Run #2, Failure)",
    )

    # 10. Контрольные вопросы
    add_section_heading(doc, "10. Ответы на контрольные вопросы")
    qa_list = [
        (
            "1. Что такое автоматизированное тестирование?",
            "Это проверка корректности программного обеспечения при помощи тестовых скриптов и инструментов (pytest, Vitest), которые запускаются автоматически, сравнивают фактический результат с ожидаемым и формируют отчёт без участия человека.",
        ),
        (
            "2. Чем Unit Testing отличается от Integration Testing?",
            "Unit Testing проверяет одну изолированную функцию или метод с заданными параметрами (например, is_valid_slot), а Integration Testing проверяет совместную работу нескольких модулей и их контракты (например, связку Auth + EMKP + Schedule в VetCareApp).",
        ),
        (
            "3. Для чего используется Vitest?",
            "Vitest — современный быстрый тестовый раннер и фреймворк модульного/интеграционного тестирования для проектов на JavaScript и TypeScript (с поддержкой Vite, ES-модулей и встроенного покрытия V8). Для Python в VetCare используется его прямой аналог pytest.",
        ),
        (
            "4. Что делают функции describe(), it() и expect()?",
            "describe() группирует связанные тесты в логический набор, it() (или test()) задаёт отдельный тест-кейс, а expect() оборачивает проверяемое значение и сравнивает его с эталоном через матчеры (toBe, toEqual, toThrow).",
        ),
        (
            "5. Что такое тестовый набор?",
            "Тестовый набор (Test Suite) — это организованная коллекция тест-кейсов или тестовых файлов (например, весь каталог tests/ или отдельный модуль test_unit_day10.py), объединённая общей целью проверки.",
        ),
        (
            "6. Что показывает Statement Coverage?",
            "Метрика показывает процент исполняемых программных инструкций (statements) в исходном коде, которые были выполнены хотя бы один раз во время прогона автотестов (в VetCare — 87.9%).",
        ),
        (
            "7. Почему 100% покрытия кода не гарантирует отсутствие ошибок?",
            "Даже если каждая строка и ветка кода выполнились в тесте, могут остаться неучтённые комбинации данных, неверные бизнес-формулы (логические ошибки), гонки потоков или неуказанные требования.",
        ),
        (
            "8. Что такое непрерывная интеграция?",
            "Continuous Integration (CI) — инженерная практика постоянного слияния изменений в общую ветку с автоматическим запуском сборки, тестов и проверок качества при каждом коммите.",
        ),
        (
            "9. Для чего используется GitHub Actions?",
            "Это встроенная в GitHub платформа автоматизации CI/CD, которая по событиям (push, pull_request) запускает сценарии проверки кода, прогона тестов и контроля покрытия в облачных контейнерах.",
        ),
        (
            "10. Почему важно проверять CI не только на успешном, но и на неуспешном выполнении?",
            "Чтобы убедиться, что CI-конфигурация действительно прерывает пайплайн с ненулевым кодом возврата при падении теста и не маскирует ошибки из-за неверной команды или ключей вроде '|| true'.",
        ),
    ]
    for q, a in qa_list:
        add_body_paragraph(doc, "", bold_prefix=q, space_after=2)
        add_body_paragraph(doc, a, bold_prefix="Ответ: ", first_line_indent=0.5, space_after=6)

    # 11. Выводы
    add_section_heading(doc, "11. Выводы по выполненной работе")
    add_body_paragraph(
        doc,
        "В ходе десятого дня практики в проекте «VetCare» внедрена автоматизированная система контроля "
        "качества кода на базе pytest 9.2.0 и pytest-cov 7.1.0 (аналог Vitest для стека Python). "
        "Разработаны 30 параметризованных модульных тестов (13 функций UT-01..UT-13) по 7 ключевым "
        "функциям приложения, а общее количество автотестов доведено до 69 (69/69 passed). Достигнуто "
        "покрытие 87.9% Statements/Lines, 71.1% Branches и 90.2% Functions при пороге 60%. Настроен "
        "pipeline GitHub Actions (.github/workflows/tests.yml), подтверждена автоматическая работа CI "
        "при успешном коммите (Run #1, Success) и корректный останов пайплайна при падении теста (Run #2, Failure).",
        first_line_indent=0.75,
    )

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUTPUT_PATH))
    print(f"Saved Day 10 report to: {OUTPUT_PATH}")


if __name__ == "__main__":
    build_report_day10()
