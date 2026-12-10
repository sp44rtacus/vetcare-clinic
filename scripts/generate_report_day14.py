"""Генератор отчёта по практической работе (День 14) в формате .docx."""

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
from generate_report_day5 import add_embedded_image  # noqa: E402


OUTPUT_PATH = ROOT_DIR / "docs" / "Отчет_День14_Ундун.docx"


def build_title_page_day14(doc: Document) -> None:
    """Формирует титульный лист отчёта по четырнадцатому дню практики."""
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
        "День 14. Разработка пользовательской документации и инструкции по установке программного продукта",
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


def build_report_day14() -> None:
    """Создаёт полный .docx-отчёт по четырнадцатому дню практики."""
    doc = Document()

    for section in doc.sections:
        section.top_margin = Cm(2.0)
        section.bottom_margin = Cm(2.0)
        section.left_margin = Cm(2.5)
        section.right_margin = Cm(1.5)

    build_title_page_day14(doc)

    # 1. Цель и задачи + теория
    add_section_heading(doc, "1. Цель, задачи и теоретические основы документации")
    add_body_paragraph(
        doc,
        "Подготовка пользовательской документации, руководства по установке и запуску программного продукта.",
        bold_prefix="Тема дня: ",
    )
    add_body_paragraph(
        doc,
        "разработать полный комплект актуальной пользовательской и эксплуатационной документации "
        "для информационной системы «VetCare» v1.0.0 (docs/USER_GUIDE.md, docs/INSTALLATION_GUIDE.md, "
        "docs/TROUBLESHOOTING.md и обновлённый README.md), позволяющий постороннему пользователю или "
        "администратору самостоятельно установить, настроить и использовать продукт без устных пояснений, "
        "а также практически проверить инструкции в чистом виртуальном окружении.",
        bold_prefix="Цель работы: ",
    )
    add_body_paragraph(
        doc,
        "Пользовательская документация (USER_GUIDE.md, TROUBLESHOOTING.md) отвечает на вопрос «как "
        "пользоваться приложением и решать типовые проблемы», тогда как техническая и установочная "
        "документация (INSTALLATION_GUIDE.md, ARCHITECTURE, CODING_STANDARDS) описывает стек, "
        "системные требования, развёртывание, настройку конфигурации и внутреннее устройство. При "
        "каждом релизе документация должна синхронизироваться с фактической сборкой.",
        first_line_indent=0.75,
    )

    # 2. Краткое описание проекта и целевая аудитория
    add_section_heading(doc, "2. Краткое описание проекта и анализ целевой аудитории")
    add_body_paragraph(
        doc,
        "«VetCare» v1.0.0 — информационная система ветеринарной клиники на Python 3.12+, "
        "реализующая регистрацию и аутентификацию с ролевым доступом (RBAC), ведение электронной "
        "карты питомца (ЭМКП), запись на свободные 30-минутные слоты (09:00–20:00), протоколы приёма "
        "и график прививок с расчётом ревакцинации (+365 дней). На текущем этапе интерфейс представлен "
        "интерактивным и демонстрационным CLI (--interactive / --demo / --version) и фасадом VetCareApp.",
        first_line_indent=0.75,
    )
    add_styled_table(
        doc,
        ["Категория (роль)", "Уровень подготовки", "Задачи пользователя в VetCare", "Необходимые знания"],
        [
            ["Гость (GUEST)", "Базовый пользователь ПК", "Просмотр услуг, цен и списка врачей, регистрация профиля", "Запуск терминала, ввод текста"],
            ["Владелец (OWNER)", "Базовый пользователь", "Вход, создание ЭМКП питомцев, запись на свободные слоты", "Формат e-mail, телефона +7..., команды CLI"],
            ["Ветеринар (VET)", "Специалист / врач", "Работа с расписанием, оформление диагноза и вакцинации", "Клинические термины, серия вакцины"],
            ["Администратор (ADMIN)", "Продвинутый пользователь", "Регистрация врачей, подтверждение/перенос записей, сводка, логи", "Python/venv, переменные .env, просмотр логов"],
        ],
        [3.3, 3.2, 5.8, 4.7],
    )
    add_embedded_image(
        doc,
        "day14_01_docs_tree.png",
        "Рисунок 1 — Итоговая структура каталога документации docs/ проекта VetCare",
    )

    # 3. Руководство пользователя
    add_section_heading(doc, "3. Руководство пользователя (docs/USER_GUIDE.md)")
    add_body_paragraph(
        doc,
        "Документ docs/USER_GUIDE.md описывает назначение системы, целевую аудиторию, 6 ключевых "
        "функций, устройство меню CLI (--interactive), порядок регистрации/авторизации, 4 пошаговых "
        "сценария с входными данными и результатами, ограничения версии v1.0.0 (in-memory хранение, "
        "веб-слой в стадии каркаса) и 5 реальных скриншотов интерфейса с пояснениями:",
        first_line_indent=0.75,
    )
    add_embedded_image(
        doc,
        "day14_02_user_guide_preview.png",
        "Рисунок 2 — Фрагмент руководства пользователя docs/USER_GUIDE.md",
    )
    add_embedded_image(
        doc,
        "day14_ui_01_menu_and_catalog.png",
        "Рисунок 3 — Работающее приложение CLI: главное меню и просмотр каталога услуг и врачей",
    )
    add_embedded_image(
        doc,
        "day14_ui_02_register_and_login.png",
        "Рисунок 4 — Пользовательский сценарий 1: регистрация владельца и вход в систему",
    )
    add_embedded_image(
        doc,
        "day14_ui_03_add_pet_and_book.png",
        "Рисунок 5 — Пользовательские сценарии 2–3: создание ЭМКП (вес 4,5 кг) и запись на свободный слот",
    )
    add_embedded_image(
        doc,
        "day14_ui_04_errors_handling.png",
        "Рисунок 6 — Проверка обработки пользовательских ошибок и устойчивости CLI",
    )
    add_embedded_image(
        doc,
        "day14_ui_05_demo_e2e.png",
        "Рисунок 7 — Сценарий 4: проверка версии (--version) и автоматический сквозной режим (--demo)",
    )

    # 4. Инструкция по установке
    add_section_heading(doc, "4. Инструкция по установке и настройке (docs/INSTALLATION_GUIDE.md)")
    add_body_paragraph(
        doc,
        "В docs/INSTALLATION_GUIDE.md зафиксированы точные системные требования (Windows 10/11, "
        "Ubuntu 22.04+, macOS 13+; Python >= 3.12; Git >= 2.30; 512 МБ ОЗУ), реальные зависимости "
        "из requirements.txt (fastapi>=0.115.0, uvicorn>=0.32.0, sqlalchemy>=2.0.35, jinja2>=3.1.4, "
        "pytest>=8.3.0, pytest-cov>=6.0.0, ruff>=0.9.0, python-docx>=1.1.2), команды клонирования "
        "тега v1.0.0, создания .venv, настройки переменных из config/.env.example, пояснение по "
        "отсутствию необходимости отдельной СУБД для v1.0.0, команды запуска/проверки, обновления и удаления.",
        first_line_indent=0.75,
    )
    add_embedded_image(
        doc,
        "day14_03_install_guide_preview.png",
        "Рисунок 8 — Фрагмент инструкции по установке и настройке docs/INSTALLATION_GUIDE.md",
    )

    # 5. Диагностика ошибок
    add_section_heading(doc, "5. Типичные ошибки и способы устранения (docs/TROUBLESHOOTING.md)")
    add_styled_table(
        doc,
        ["Проблема", "Причина", "Диагностика и решение"],
        [
            ["ImportError (StrEnum / UTC)", "Запуск на Python < 3.12", "Проверить python --version; пересоздать .venv на Python 3.12+"],
            ["ModuleNotFoundError: vetcare", "Запуск не из корня или без .venv", "Перейти в vetcare-clinic, активировать .venv, запускать python -m pytest"],
            ["Ошибка STORAGE_ERROR", "VETCARE_LOG_FILE указывает на каталог / нет прав", "Указать имя файла application.log и переместить проект в каталог с правами записи"],
            ["AUTH_ERROR / PERMISSION_DENIED", "Неверный пароль, роль Гость или истёк TTL (120 мин)", "Войти через пункт 3 (или зарегистрироваться заново после перезапуска CLI)"],
            ["VALIDATION_ERROR / Ошибка ввода", "Вес вне 0.01..200.0, плохой телефон/пароль, кривой слот", "Сверять формат телефона (7..15 цифр), слоты 09:00–20:00 (шаг 30 мин)"],
            ["SLOT_CONFLICT / NOT_FOUND", "Слот занят или опечатка в ID питомца pet_...", "Копировать точный ID из пункта 4 и нажать Enter для первого свободного слота"],
        ],
        [4.2, 5.0, 7.8],
    )

    # 6. Обновление README.md
    add_section_heading(doc, "6. Актуализация корневого README.md")
    add_body_paragraph(
        doc,
        "Файл README.md в корне репозитория приведён к статусу единой точки входа: указаны версия "
        "v1.0.0, описание и возможности, технологический стек, системные требования, актуальное "
        "дерево каталогов (включая USER_GUIDE.md, INSTALLATION_GUIDE.md, TROUBLESHOOTING.md), прямые "
        "ссылки на все руководства и команды быстрого запуска.",
        first_line_indent=0.75,
    )
    add_embedded_image(
        doc,
        "day14_04_readme_preview.png",
        "Рисунок 9 — Фрагмент обновлённого README.md в корне репозитория",
    )

    # 7. Проверка документации на практике
    add_section_heading(doc, "7. Результаты практической проверки документации")
    add_body_paragraph(
        doc,
        "Для независимой проверки инструкции по установке проект скопирован в отдельную чистую "
        "директорию vetcare_clean_verify, где последовательно выполнены все шаги INSTALLATION_GUIDE.md: "
        "создано новое виртуальное окружение .venv, скопирован config/.env.example в .env, проверены "
        "команды python src/vetcare/main.py --version (вывод: VetCare 1.0.0), --demo (5/5 сценариев "
        "ПРОЙДЕН), прогон пользовательских сценариев в --interactive и полный набор тестов "
        "python -m pytest -q (76 passed in 11.03s). Все 5 скриншотов в USER_GUIDE.md сверены с "
        "актуальным выводом программы, неточностей в командах и путях не выявлено.",
        first_line_indent=0.75,
    )
    add_embedded_image(
        doc,
        "day14_06_clean_install_verify.png",
        "Рисунок 10 — Результат проверки установки и запуска VetCare в чистом виртуальном окружении .venv",
    )

    # 8. Контрольные вопросы
    add_section_heading(doc, "8. Ответы на контрольные вопросы")
    qa_list = [
        ("1. Для чего необходима пользовательская документация?", "Чтобы любой пользователь (клиент, врач, администратор) мог самостоятельно освоить функции, сценарии работы и ограничения программы без помощи разработчика."),
        ("2. Чем руководство пользователя отличается от инструкции по установке?", "Руководство пользователя описывает сценарии работы уже запущенной программы и её интерфейс, а инструкция по установке — системные требования, зависимости, настройку конфигурации и развёртывание."),
        ("3. Какие сведения должны содержаться в системных требованиях?", "Поддерживаемые ОС, версия интерпретатора (Python 3.12+), процессор, объём ОЗУ, место на диске, требуемое ПО (Git) и права доступа к файлам."),
        ("4. Почему документация должна соответствовать фактической версии программы?", "Расхождение с реальным кодом (несуществующие команды, устаревшие пункты меню или имена файлов) делает инструкции нерабочими и вызывает ошибки у пользователей."),
        ("5. Для чего используется файл README.md?", "Это визитная карточка и отправная точка репозитория, дающая быстрый обзор возможностей, стека, системных требований, запуска и ссылок на подробную документацию."),
        ("6. Какие сведения необходимо включать в описание ошибки?", "Название проблемы, возможную причину, внешние признаки возникновения, способ диагностики (проверка версии/логов) и пошаговый способ устранения."),
        ("7. Почему важно проверять инструкцию на другом компьютере?", "На машине разработчика часто уже установлены глобальные пакеты, переменные среды или кэш, что скрывает пропущенные шаги установки на чистой системе."),
        ("8. Какие последствия могут возникнуть из-за устаревшей документации?", "Невозможность развернуть продукт новыми специалистами, рост нагрузки на поддержку, ошибочные действия пользователей и потеря доверия к качеству ПО."),
    ]
    for q, a in qa_list:
        add_body_paragraph(doc, "", bold_prefix=q, space_after=2)
        add_body_paragraph(doc, a, bold_prefix="Ответ: ", first_line_indent=0.5, space_after=6)

    # 9. Выводы
    add_section_heading(doc, "9. Выводы по выполненной работе")
    add_body_paragraph(
        doc,
        "В ходе четырнадцатого дня производственной практики сформирован полный комплект актуальной "
        "документации для релиза VetCare v1.0.0: проанализированы 4 роли целевой аудитории, созданы "
        "руководство пользователя (docs/USER_GUIDE.md с 4 сценариями и 5 реальными скриншотами CLI), "
        "инструкция по установке (docs/INSTALLATION_GUIDE.md с версиями зависимостей и настройкой .env) "
        "и справочник устранения 6 типичных ошибок (docs/TROUBLESHOOTING.md). Обновлён README.md и "
        "добавлена автопроверка документов в test_structure.py. Практическая проверка в чистом .venv "
        "подтвердила воспроизводимость всех команд установки и прохождение всех 76 автотестов.",
        first_line_indent=0.75,
    )

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUTPUT_PATH))
    print(f"Saved Day 14 report to: {OUTPUT_PATH}")


if __name__ == "__main__":
    build_report_day14()
