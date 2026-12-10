"""Генератор отчёта по практической работе (День 7) в формате .docx."""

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
from generate_report_day5 import add_embedded_image  # noqa: E402


OUTPUT_PATH = ROOT_DIR / "docs" / "Отчет_День7_Ундун.docx"


def build_title_page_day7(doc: Document) -> None:
    """Формирует титульный лист отчёта по седьмому дню практики."""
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
        "День 7. Обработка исключительных ситуаций, создание собственных исключений и валидация данных",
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


def build_report_day7() -> None:
    """Создаёт полный .docx-отчёт по седьмому дню практики."""
    doc = Document()

    for section in doc.sections:
        section.top_margin = Cm(2.0)
        section.bottom_margin = Cm(2.0)
        section.left_margin = Cm(2.5)
        section.right_margin = Cm(1.5)

    build_title_page_day7(doc)

    # 1. Тема и цель
    add_section_heading(doc, "1. Тема и цель работы")
    add_body_paragraph(
        doc,
        "Разработка механизмов обработки ошибок и исключительных ситуаций в программном "
        "обеспечении «VetCare».",
        bold_prefix="Тема дня: ",
    )
    add_body_paragraph(
        doc,
        "спроектировать и внедрить логичную иерархию пользовательских классов исключений "
        "(VetCareError) с разделением технического и безопасного пользовательского сообщений, "
        "реализовать централизованный модуль валидации входных данных (validators.py), обеспечить "
        "обработку ошибок и освобождение файловых ресурсов в блоке finally, протестировать 8 "
        "сценариев исключений и актуализировать UML-диаграммы проекта.",
        bold_prefix="Цель работы: ",
    )

    # 2. Исключительные ситуации
    add_section_heading(doc, "2. Анализ и таблица возможных исключительных ситуаций")
    add_body_paragraph(
        doc,
        "На основе предметной области ветеринарной клиники проанализированы 8 категорий возможных "
        "сбоев и определены 9 характерных исключительных ситуаций системы «VetCare»:",
    )
    ex_headers = ["ID", "Исключительная ситуация", "Причина возникновения", "Ожидаемая реакция системы"]
    ex_rows = [
        [
            "EX-01",
            "Пустое поле ввода или None",
            "Не заполнены кличка питомца, ФИО, диагноз или передана строка из пробелов.",
            "ValidationError (VALIDATION_ERROR): отказ в операции, запись ERROR в лог, вывод user_message.",
        ],
        [
            "EX-02",
            "Некорректный тип или формат",
            "Передан int вместо строки, bool вместо веса, невалидный email/телефон или NaN/Inf.",
            "ValidationError на границе validators.py до обращения к бизнес-логике.",
        ],
        [
            "EX-03",
            "Выход значения за диапазон",
            "Вес питомца > 200 кг, ФИО > 100 символов, пароль > 128 или диагноз > 500 символов.",
            "ValidationError с указанием допустимых границ поля.",
        ],
        [
            "EX-04",
            "Отсутствие запрашиваемого объекта",
            "Обращение к несуществующей карте питомца (pet_999), записи или пользователю.",
            "NotFoundError (NOT_FOUND): безопасное сообщение без падения приложения.",
        ],
        [
            "EX-05",
            "Ошибка аутентификации и сессии",
            "Ввод неверного пароля или обращение по токену с истёкшим сроком жизни (TTL).",
            "AuthenticationError / PermissionDeniedError и запись WARNING в application.log без секретов.",
        ],
        [
            "EX-06",
            "Нарушение ролевого доступа (RBAC)",
            "Попытка владельца подтвердить запись или посмотреть чужую электронную карту.",
            "PermissionDeniedError (PERMISSION_DENIED) с блокировкой операции.",
        ],
        [
            "EX-07",
            "Нарушение бизнес-правил клиники",
            "Двойная бронь одного слота, дубль email, недопустимый переход статуса визита.",
            "BusinessRuleError (SlotConflictError / DuplicateError / InvalidStatusTransitionError).",
        ],
        [
            "EX-08",
            "Ошибка доступа к файлу / хранилищу",
            "Невозможно открыть файл журнала application.log или БД (указан каталог/нет прав).",
            "StorageError (STORAGE_ERROR): технический путь пишется в details, пользователю — нейтральное уведомление.",
        ],
        [
            "EX-09",
            "Непредвиденный системный сбой",
            "Неперехваченное внутреннее исключение среды выполнения (RuntimeError) в сценарии.",
            "Глобальный перехват в main(), запись stacktrace (CRITICAL) в лог, очистка в finally, код выхода 1.",
        ],
    ]
    add_styled_table(doc, ex_headers, ex_rows, [1.5, 4.0, 5.7, 5.8])

    # 3. Механизмы обработки в Python
    add_section_heading(doc, "3. Механизмы обработки исключений в Python (в контексте проекта)")
    mechanisms = [
        ("try: ", "оборачивает опасные участки кода — открытие файла лога в setup_logging(), разбор ввода и вызов фасада в _execute_cli_action(), а также запуск режимов в main()."),
        ("except (аналог catch): ", "реализует дифференцированный перехват — отдельно контролируемые VetCareError (показываем user_message и пишем код ошибки в лог), отдельно ошибки парсинга (ValueError/OverflowError/TypeError) и отдельно общий Exception."),
        ("finally: ", "гарантирует освобождение файловых ресурсов при любом исходе: в main() блок finally вызывает close_logging(), сбрасывая буферы и закрывая дескрипторы application.log."),
        ("raise (аналог throw): ", "используется в валидаторах и сервисах для генерации доменных исключений, а в setup_logging() — для проброса причины (raise StorageError(...) from err)."),
        ("Глобальная обработка исключений: ", "сосредоточена в точке входа main(), где перехватывается любой сбой верхнего уровня, пишется CRITICAL traceback в журнал и возвращается код 1 без показа секретов в консоли."),
    ]
    for pref, desc in mechanisms:
        add_bullet(doc, desc, bold_prefix=pref)

    # 4. Пользовательские классы исключений
    add_section_heading(doc, "4. Реализованные пользовательские классы исключений")
    add_body_paragraph(
        doc,
        "В модуле src/vetcare/domain/exceptions.py построена трёхуровневая иерархия из базового "
        "класса VetCareError и 9 специализированных классов-наследников:",
    )
    cls_headers = ["Класс исключения", "Родитель", "Код (error_code)", "Назначение в системе VetCare"]
    cls_rows = [
        ["VetCareError", "Exception", "VETCARE_ERROR", "Базовый класс с разделением message (лог) и безопасного user_message (UI/CLI)."],
        ["ValidationError", "VetCareError", "VALIDATION_ERROR", "Ошибки входных данных: пустые поля, неверный тип, формат, выход за границы."],
        ["AuthenticationError", "VetCareError", "AUTHENTICATION_ERROR", "Неверный пароль, неизвестный email или просроченная сессия."],
        ["PermissionDeniedError", "VetCareError", "PERMISSION_DENIED", "Отказ по ролевой модели RBAC или попытка доступа к чужому питомцу."],
        ["NotFoundError", "VetCareError", "NOT_FOUND", "Отсутствие карты питомца, записи на приём, услуги или пользователя."],
        ["BusinessRuleError", "VetCareError", "BUSINESS_RULE_VIOLATION", "Промежуточный базовый класс нарушений бизнес-логики клиники."],
        ["DuplicateError", "BusinessRuleError", "DUPLICATE_CONFLICT", "Попытка повторной регистрации с уже занятым email."],
        ["SlotConflictError", "BusinessRuleError", "SLOT_CONFLICT", "Попытка забронировать или перенести визит на уже занятый слот врача."],
        ["InvalidStatusTransitionError", "BusinessRuleError", "INVALID_STATUS_TRANSITION", "Недопустимый переход жизненного цикла приёма (State Machine)."],
        ["StorageError", "VetCareError", "STORAGE_ERROR", "Сбой доступа к файлу журнала/хранилища (OSError) без раскрытия пути."],
    ]
    add_styled_table(doc, cls_headers, cls_rows, [4.2, 3.0, 3.8, 6.0])

    # 5. Фрагменты исходного кода
    add_section_heading(doc, "5. Фрагменты исходного кода")
    add_figure_caption(doc, "Листинг 1 — Иерархия пользовательских исключений (src/vetcare/domain/exceptions.py):")
    code1 = (
        "class VetCareError(Exception):\n"
        "    default_code: str = \"VETCARE_ERROR\"\n"
        "    default_user_message: str | None = None\n"
        "    def __init__(self, message: str, *, error_code=None, user_message=None, details=None) -> None:\n"
        "        super().__init__(message)\n"
        "        self.message = message\n"
        "        self.error_code = error_code or self.default_code\n"
        "        self.user_message = user_message or self.default_user_message or message\n"
        "        self.details = dict(details) if details else {}\n\n"
        "class BusinessRuleError(VetCareError): default_code = \"BUSINESS_RULE_VIOLATION\"\n"
        "class SlotConflictError(BusinessRuleError): default_code = \"SLOT_CONFLICT\"\n"
        "class StorageError(VetCareError):\n"
        "    default_code = \"STORAGE_ERROR\"\n"
        "    default_user_message = \"Временная ошибка доступа к хранилищу данных. Подробности записаны в журнал.\""
    )
    add_code_block(doc, code1, font_size=7.9)

    add_figure_caption(doc, "Листинг 2 — Изолированный перехват ошибок в CLI и блок finally (src/vetcare/main.py):")
    code2 = (
        "def _execute_cli_action(choice: str, app: VetCareApp) -> bool:\n"
        "    try:\n"
        "        logger.debug(\"Executing CLI command '%s'\", choice)\n"
        "        return _handle_cli_command(choice, app)\n"
        "    except VetCareError as err:\n"
        "        logger.error(\"CLI domain error [%s]: %s\", err.error_code, err.message)\n"
        "        print(f\"[ОШИБКА {err.error_code}]: {err.user_message}\")\n"
        "    except (ValueError, OverflowError, TypeError) as err:\n"
        "        logger.warning(\"CLI input parsing error on command '%s': %s\", choice, err)\n"
        "        print(\"[ОШИБКА ВВОДА]: Некорректный числовой или текстовый формат данных.\")\n"
        "    except Exception:\n"
        "        logger.critical(\"Unexpected failure on CLI command '%s'\", choice, exc_info=True)\n"
        "        print(\"[ОШИБКА]: Произошёл внутренний сбой операции. Подробности записаны в журнал.\")\n"
        "    return True\n\n"
        "def main(argv=None) -> int:\n"
        "    try:\n"
        "        run_interactive_cli() if args.interactive else run_e2e_integration_demo()\n"
        "        return 0\n"
        "    except Exception:\n"
        "        logger.critical(\"Unhandled fatal application error in main()\", exc_info=True)\n"
        "        print(\"[КРИТИЧЕСКАЯ ОШИБКА]: Произошёл сбой приложения. Подробности записаны в журнал.\")\n"
        "        return 1\n"
        "    finally:\n"
        "        close_logging()"
    )
    add_code_block(doc, code2, font_size=7.9)

    # 6. Механизм валидации
    add_section_heading(doc, "6. Описание механизма валидации данных (validators.py)")
    add_body_paragraph(
        doc,
        "Входные проверки унифицированы в модуле src/vetcare/domain/validators.py (функции "
        "require_non_empty_string, validate_optional_text, validate_number_range, "
        "validate_email_address, validate_phone_number, validate_password_strength) и применяются "
        "во всех трёх модулях клиники:",
    )
    val_headers = ["Поле / Сущность", "Правила проверки", "Реакция при нарушении"]
    val_rows = [
        ["ФИО пользователя", "Строка, не пустая после .strip(), длина от 2 до 100 символов.", "ValidationError ('ФИО' должно содержать от 2 до 100 символов)."],
        ["Электронная почта (email)", "Строка 5..120 симв., regex-проверка, lower-case, уникальность.", "ValidationError или DuplicateError при повторе."],
        ["Номер телефона", "Строка 7..25 симв., только цифры, +, -, (), пробелы; 7..15 цифр.", "ValidationError с описанием неверного формата."],
        ["Пароль (password)", "Строка 6..128 символов, запрет паролей из одних пробелов.", "ValidationError без раскрытия пароля в логе."],
        ["Кличка и вид питомца", "Обязательные строки: кличка 1..60 симв., вид 2..40 симв.", "ValidationError при пустом поле или неверном типе."],
        ["Вес питомца и интервал", "Конечное число (не bool, не NaN/Inf): вес 0.01..200 кг; интервал int 1..3650.", "ValidationError (отклонение до сохранения в ЭМКП)."],
        ["Диагноз / Примечания", "Диагноз: 2..500 симв.; жалобы/назначения <= 1000 симв., порода <= 80.", "ValidationError с указанием лимита длины."],
        ["Слот приёма", "Время в рабочем окне 09:00–20:00, кратность 30 мин, отсутствие пересечений.", "ValidationError (вне графика) или SlotConflictError."],
    ]
    add_styled_table(doc, val_headers, val_rows, [3.8, 7.6, 5.6])

    # 7. Тестирование 8 сценариев + скрины
    add_section_heading(doc, "7. Результаты тестирования 8 сценариев исключений и логирование")
    test_headers = ["№", "Сценарий", "Ожидаемый результат", "Фактический результат", "Статус"]
    test_rows = [
        ["1", "Передача пустых данных", "ValidationError при пустом ФИО или кличке питомца.", "Выброшено ValidationError (VALIDATION_ERROR), приложение продолжило работу.", "Пройден"],
        ["2", "Неправильный тип данных", "Отклонение int вместо клички и bool вместо веса.", "Выброшено ValidationError с проверкой типа поля.", "Пройден"],
        ["3", "Выход за пределы диапазона", "Блокировка ФИО >100 симв., пароля >128 симв., веса 250 кг.", "Все граничные превышения заблокированы ValidationError.", "Пройден"],
        ["4", "Некорректный формат данных", "Отклонение невалидного email и телефона ('abc', '123').", "Валидаторы отклонили все неверные форматы.", "Пройден"],
        ["5", "Отсутствующий объект", "NotFoundError при запросе карты pet_999 или записи apt_nonexistent.", "Выброшено NotFoundError (NOT_FOUND), в лог записан ERROR.", "Пройден"],
        ["6", "Отказ RBAC и бизнес-конфликт", "PermissionDeniedError для OWNER при подтверждении, DuplicateError при повторе email.", "Операции заблокированы; в обоих случаях сработала иерархия VetCareError.", "Пройден"],
        ["7", "Ошибка доступа к файлу лога", "Перехват OSError (путь на каталог) и проброс StorageError без раскрытия пути.", "Выброшено StorageError; системный путь скрыт из user_message.", "Пройден"],
        ["8", "Искусственный сбой в main()", "Перехват в main(), CRITICAL traceback в лог, очистка в finally, код 1 без секрета в консоли.", "Возвращён код 1; секретный DSN не выведен в stdout, но сохранён в логе.", "Пройден"],
    ]
    add_styled_table(doc, test_headers, test_rows, [0.8, 3.4, 4.7, 5.9, 2.2])

    add_embedded_image(
        doc,
        "day7_console_errors.png",
        "Рисунок 1 — Работа интерактивного CLI при возникновении VALIDATION_ERROR, ошибки ввода и NOT_FOUND без падения",
    )
    add_embedded_image(
        doc,
        "day7_application_log.png",
        "Рисунок 2 — Реальные записи исключительных ситуаций в журнале application.log",
    )
    add_embedded_image(
        doc,
        "day7_pytest.png",
        "Рисунок 3 — Результаты тестирования всех 31 автотестов в pytest (100% PASS)",
    )

    # 8. Обновленные UML-диаграммы
    add_section_heading(doc, "8. Обновлённые архитектурные UML-диаграммы")
    add_body_paragraph(
        doc,
        "На основании внедрённых механизмов обработки исключений, централизованной валидации и "
        "освобождения ресурсов обновлены четыре UML-диаграммы комплекта Дня 3:",
        first_line_indent=0.75,
    )
    add_embedded_image(
        doc,
        "class.png",
        "Рисунок 4 — Обновлённая UML Диаграмма классов (доменные сущности + иерархия VetCareError)",
    )
    add_embedded_image(
        doc,
        "component.png",
        "Рисунок 5 — Обновлённая UML Диаграмма компонентов (добавлены Validation & Exception Core и Logging Engine)",
    )
    add_embedded_image(
        doc,
        "activity.png",
        "Рисунок 6 — Обновлённая UML Диаграмма деятельности (ветвь обработки VetCareError и блок finally)",
    )
    add_embedded_image(
        doc,
        "communication.png",
        "Рисунок 7 — Обновлённая UML Диаграмма кооперации (перехват, логирование и безопасный возврат ошибки)",
    )

    # 9. GitHub и коммит
    add_section_heading(doc, "9. Ссылка на GitHub-репозиторий и скриншот коммита")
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
        "day7_git_log.png",
        "Рисунок 8 — История последних коммитов Git (git log -n 2 --stat)",
    )

    # 10. Контрольные вопросы
    add_section_heading(doc, "10. Ответы на контрольные вопросы к Дню 7")
    qa_list = [
        (
            "1. Что такое исключительная ситуация?",
            "Исключительная ситуация — это нештатное событие или условие, возникающее во время "
            "выполнения программы и нарушающее стандартный поток вычислений (не найден объект, "
            "отсутствует доступ к файлу, неверный формат данных).",
        ),
        (
            "2. Чем исключение отличается от обычной ошибки?",
            "Синтаксическая ошибка не даёт программе запуститься, а логическая приводит к тихому "
            "неверному результату. Исключение — это объект времени выполнения, который можно "
            "перехватить, записать в лог и корректно обработать без остановки всего приложения.",
        ),
        (
            "3. Для чего используется конструкция try-catch?",
            "Конструкция try-except (try-catch) позволяет изолировать потенциально опасный код в "
            "блоке try и задать безопасную обработку возможных сбоев в блоке except.",
        ),
        (
            "4. Какую задачу выполняет блок finally?",
            "Блок finally выполняется гарантированно при любом завершении блока try — независимо от "
            "наличия исключения. В VetCare в блоке finally вызывается close_logging() для закрытия файлов логов.",
        ),
        (
            "5. Для чего создаются пользовательские классы исключений?",
            "Пользовательские исключения привязывают ошибки к предметной области, позволяют "
            "разделять бизнес-конфликты, ошибки прав и валидации, а также передавать error_code и безопасный user_message.",
        ),
        (
            "6. Что такое иерархия исключений?",
            "Это дерево наследования от базового корня (VetCareError) к специализированным веткам "
            "(BusinessRuleError -> SlotConflictError). Она даёт возможность ловить как конкретную "
            "ошибку, так и всю категорию доменных исключений одним блоком except VetCareError.",
        ),
        (
            "7. Что такое валидация данных?",
            "Валидация — это проверка входящих данных на соответствие заданным правилам корректности "
            "(обязательность, длина строк, формат, диапазон значений) до выполнения бизнес-логики.",
        ),
        (
            "8. Чем валидация отличается от проверки типов данных?",
            "Проверка типов лишь подтверждает базовый тип (например, float вместо str), а валидация "
            "проверяет смысл и границы: что число не является NaN/Inf/bool, вес кота от 0.01 до 200 кг, а email корректен.",
        ),
        (
            "9. Почему нельзя показывать пользователю полное техническое описание исключения?",
            "Полный traceback и технические детали могут раскрыть пути на диске, структуру БД, "
            "конфигурацию и секреты (Information Disclosure). Технические сведения уходят в защищённый лог, а пользователю выводится безопасное user_message.",
        ),
        (
            "10. Как логирование помогает анализировать исключительные ситуации?",
            "Журнал фиксирует точное время, уровень (ERROR/CRITICAL), код ошибки, контекст и стек "
            "вызовов, позволяя точно восстановить причину сбоя в эксплуатации без отладчика.",
        ),
        (
            "11. Что такое бизнес-валидация?",
            "Это проверка ограничений предметной области, зависящих от состояния системы: запрет "
            "двойного бронирования слота (SlotConflictError), проверка роли врача и прав доступа RBAC.",
        ),
        (
            "12. Почему обработка исключений должна учитывать архитектуру приложения?",
            "Каждый слой отвечает за свой уровень: инфраструктура оборачивает OSError в StorageError, "
            "валидаторы и модули генерируют VetCareError, а верхний уровень (main.py) логирует и формирует безопасный ответ пользователю.",
        ),
    ]
    for q, a in qa_list:
        add_body_paragraph(doc, "", bold_prefix=q, space_after=2)
        add_body_paragraph(doc, a, bold_prefix="Ответ: ", first_line_indent=0.5, space_after=6)

    # 11. Вывод
    add_section_heading(doc, "11. Вывод по выполненной работе")
    add_body_paragraph(
        doc,
        "В ходе седьмого дня практики в проект «VetCare» внедрена полноценная система обработки "
        "исключительных ситуаций и валидации данных. Создана трёхуровневая иерархия исключений "
        "во главе с VetCareError (с кодами ошибок и безопасным user_message), реализован единый "
        "модуль валидации validators.py, настроено освобождение ресурсов журнала в finally "
        "(close_logging()) и обёрнуты системные ошибки ввода-вывода в StorageError. Все 8 "
        "сценариев исключений и 31 автотест pytest пройдены успешно, а UML-диаграммы (классы, "
        "компоненты, деятельность, кооперация) актуализированы и зафиксированы в Git.",
        first_line_indent=0.75,
    )

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUTPUT_PATH))
    print(f"Saved Day 7 report to: {OUTPUT_PATH}")


if __name__ == "__main__":
    build_report_day7()
