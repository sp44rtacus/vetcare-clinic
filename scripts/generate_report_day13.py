"""Генератор отчёта по практической работе (День 13) в формате .docx."""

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


OUTPUT_PATH = ROOT_DIR / "docs" / "Отчет_День13_Ундун.docx"


def build_title_page_day13(doc: Document) -> None:
    """Формирует титульный лист отчёта по тринадцатому дню практики."""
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
        "День 13. Управление версиями, стратегии ветвления и подготовка релиза v1.0",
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


def build_report_day13() -> None:
    """Создаёт полный .docx-отчёт по тринадцатому дню практики."""
    doc = Document()

    for section in doc.sections:
        section.top_margin = Cm(2.0)
        section.bottom_margin = Cm(2.0)
        section.left_margin = Cm(2.5)
        section.right_margin = Cm(1.5)

    build_title_page_day13(doc)

    # 1. Цель и задачи
    add_section_heading(doc, "1. Цель и задачи работы")
    add_body_paragraph(
        doc,
        "Изучение стратегий ветвления Git, командная работа с репозиторием, разрешение конфликтов "
        "слияния, подготовка релизной версии программного продукта и публикация приложения.",
        bold_prefix="Тема дня: ",
    )
    add_body_paragraph(
        doc,
        "освоить управление версиями и стратегии ветвления, организовать в проекте «VetCare» "
        "модель Git Flow (main, develop, feature/*, release/1.0.0), выполнить слияние через Pull Request "
        "с Code Review, смоделировать и вручную разрешить конфликт слияния, оформить CHANGELOG.md "
        "и RELEASE_NOTES.md, создать аннотированный тег v1.0.0 и опубликовать GitHub Release.",
        bold_prefix="Цель работы: ",
    )

    # 2. Теоретическая часть
    add_section_heading(doc, "2. Теоретическая часть")
    add_subsection_heading(doc, "2.1. Системы контроля версий")
    add_body_paragraph(
        doc,
        "Системы контроля версий (VCS) отслеживают историю изменений файлов и позволяют возвращаться "
        "к прошлым состояниям. В отличие от централизованных VCS (SVN), распределённый Git хранит "
        "полную копию репозитория и истории коммитов локально у каждого разработчика. Основные сущности: "
        "Repository (хранилище истории), Commit (снимок изменений), Branch (изолированная линия разработки), "
        "Merge (слияние веток), Tag (именованная метка версии). Платформы GitHub и GitLab добавляют "
        "удалённый хостинг, Pull/Merge Request, Code Review, CI/CD и управление релизами.",
        first_line_indent=0.75,
    )

    add_subsection_heading(doc, "2.2. Сравнение стратегий ветвления")
    add_styled_table(
        doc,
        ["Стратегия", "Ключевые ветки и принцип", "Плюсы и область применения"],
        [
            ["Git Flow", "main (релизы), develop (разработка), feature/*, release/*, hotfix/*", "Чёткое разделение релизов и разработки; подходит для версионируемых продуктов и проектной практики"],
            ["GitHub Flow", "Только main + короткие ветки задач + Pull Request + автодеплой", "Максимально проста; оптимальна для веб-сервисов с непрерывной поставкой без релизных веток"],
            ["Trunk-Based Development", "Общий ствол main + очень короткие ветки (1–2 дня) + feature flags", "Высокая скорость интеграции в зрелых командах с развитым автоматическим покрытием и CI"],
        ],
        [3.6, 6.2, 7.2],
    )

    add_subsection_heading(doc, "2.3. Конфликты слияния и синхронизация")
    add_body_paragraph(
        doc,
        "Конфликт возникает, если две ветки изменили одну и ту же строку файла по-разному и Git не "
        "может выбрать вариант автоматически. Команда git fetch скачивает изменения с удалённого "
        "репозитория без изменения рабочих файлов, а git pull = fetch + merge. При слиянии git merge "
        "сохраняет реальную историю ветвления через merge-коммит, тогда как git rebase переносит "
        "коммиты поверх целевой ветки линейно.",
        first_line_indent=0.75,
    )

    add_subsection_heading(doc, "2.4. Управление релизами и SemVer")
    add_body_paragraph(
        doc,
        "Семантическое версионирование задаёт формат MAJOR.MINOR.PATCH: 1.0.0 — первый стабильный "
        "публичный релиз; MINOR (1.1.0) — новая обратно совместимая функциональность; PATCH (1.1.1) — "
        "исправление ошибок. Для фиксации версий применяются аннотированные Git Tags (git tag -a), "
        "история изменений CHANGELOG.md и примечания GitHub Release Notes.",
        first_line_indent=0.75,
    )

    # 3. Анализ исходного репозитория
    add_section_heading(doc, "3. Анализ исходного состояния репозитория")
    add_body_paragraph(
        doc,
        "На момент старта работ (после Дня 12, коммит 9e2df8c) проверено состояние через git status, "
        "git branch -a, git log --oneline --graph --all, git remote -v и git tag:\n"
        "• Основная ветка: main (активна, рабочее дерево чистое, незакоммиченных изменений нет).\n"
        "• Существующие ветки: main и завершённые исторические ветки fix/manual-testing, "
        "feature/automated-testing, refactor/code-quality, analysis/quality-metrics.\n"
        "• Количество коммитов в HEAD: 27 (прозрачная история в стиле Conventional Commits).\n"
        "• Удалённый репозиторий: origin -> https://github.com/sp44rtacus/vetcare-clinic.git.\n"
        "• Теги и релизы: ранее не создавались (git tag пуст).",
        first_line_indent=0.75,
    )

    # 4. Выбранная стратегия
    add_section_heading(doc, "4. Выбранная стратегия ветвления (docs/GIT_WORKFLOW.md)")
    add_body_paragraph(
        doc,
        "Для проекта «VetCare» выбрана адаптированная стратегия Git Flow: ветка main хранит строго "
        "протестированные релизные сборки с тегами (v1.0.0), develop служит основной интеграционной "
        "веткой, новые задачи изолируются в ветках feature/*, а финальная стабилизация релиза и "
        "оформление CHANGELOG.md вынесены в release/1.0.0. Все правила описаны в docs/GIT_WORKFLOW.md.",
        first_line_indent=0.75,
    )

    # 5. Организация веток и команды Git
    add_section_heading(doc, "5. Создание веток, организация Git Flow и использованные команды")
    add_body_paragraph(
        doc,
        "В рамках Дня 13 созданы ветка разработки develop, две функциональные ветки "
        "(feature/cli-version — добавление флага --version 1.0.0 и теста test_release_day13.py; "
        "feature/release-notes — создание docs/RELEASE_NOTES.md и повышение версии в pyproject.toml), "
        "две ветки моделирования конфликта (feature/conflict-a, feature/conflict-b) и ветка релиза release/1.0.0.",
        first_line_indent=0.75,
    )
    add_styled_table(
        doc,
        ["Команда Git", "Применение в Дне 13"],
        [
            ["git branch", "Создание ветки develop и веток моделирования конфликта; просмотр git branch -a"],
            ["git checkout", "Создание feature/release-notes (git checkout -b) и переключение на main перед релизом"],
            ["git switch", "Создание и переключение на feature/cli-version и release/1.0.0 (git switch -c)"],
            ["git merge", "Слияние feature/release-notes, конфликтных веток и release/1.0.0 (--no-ff)"],
            ["git fetch / git pull", "Получение обновлений с origin (git fetch origin) и синхронизация develop после PR #1"],
            ["git push", "Отправка всех веток и аннотированного тега v1.0.0 на GitHub"],
            ["git log / git tag", "Проверка графа истории (--oneline --graph --all) и создание тега git tag -a v1.0.0"],
            ["git rebase (теория)", "В проекте для сохранения явной истории PR/слияний использован merge --no-ff (в отчёте сопоставлен с rebase)"],
        ],
        [4.0, 13.0],
    )
    add_embedded_image(
        doc,
        "day13_01_branches_and_history.png",
        "Рисунок 1 — Список веток Git Flow, аннотированный тег v1.0.0 и граф истории разработки",
    )

    # 6. Pull Request
    add_section_heading(doc, "6. Работа с Pull Request #1 и Code Review")
    add_body_paragraph(
        doc,
        "Для слияния ветки feature/cli-version (коммит 462a8be) в develop открыт Pull Request #1 "
        "(https://github.com/sp44rtacus/vetcare-clinic/pull/1). В описании указаны цель изменений, "
        "список затронутых файлов (docs/GIT_WORKFLOW.md, src/vetcare/main.py, tests/test_release_day13.py), "
        "результаты прогона Ruff и pytest и оценка рисков. Далее выполнен самостоятельный Code Review "
        "с комментарием проверки и слияние в develop (0d9cdde).",
        first_line_indent=0.75,
    )
    add_embedded_image(
        doc,
        "day13_02_pull_request.png",
        "Рисунок 2 — Скриншот Pull Request #1 на GitHub с описанием, комментарием Code Review и статусом Merged",
    )

    # 7. Учебный конфликт
    add_section_heading(doc, "7. Моделирование и ручное разрешение конфликта слияния")
    add_body_paragraph(
        doc,
        "Причина конфликта: ветки feature/conflict-a (коммит 25b3b19) и feature/conflict-b "
        "(коммит 7da1cf4) от одного общего предка изменили одну и ту же 3-ю строку файла "
        "docs/RELEASE_NOTES.md ('Stable Core v1.0.0' vs 'Production VetCare v1.0.0'). После вливания "
        "ветки A команда git merge feature/conflict-b завершилась конфликтом (CONFLICT (content)). "
        "Решение: объединить обе формулировки в единую итоговую строку 'Production Stable v1.0.0 "
        "(VetCare Core & CLI)', удалить маркеры <<<<<<< / ======= / >>>>>>> и завершить слияние (9a8e52f).",
        first_line_indent=0.75,
    )
    add_embedded_image(
        doc,
        "day13_03_merge_conflict.png",
        "Рисунок 3 — Возникновение конфликта слияния и маркеры конфликта в docs/RELEASE_NOTES.md",
    )
    add_embedded_image(
        doc,
        "day13_04_conflict_resolved.png",
        "Рисунок 4 — Разрешённый файл docs/RELEASE_NOTES.md (без маркеров) и граф коммита слияния",
    )

    # 8. CHANGELOG и подготовка релиза
    add_section_heading(doc, "8. Подготовка релиза v1.0.0 и файл CHANGELOG.md")
    add_body_paragraph(
        doc,
        "В ветке release/1.0.0 проведена предрелизная проверка: все функции ядра и CLI работают (--version, "
        "--demo, --interactive), критические баги устранены, 75/75 тестов pytest и анализатор Ruff (0 ошибок) "
        "проходят, секреты исключены через .gitignore. Создан файл CHANGELOG.md по стандарту Keep a Changelog "
        "с разделами Added, Changed и Fixed для версии [1.0.0] - 2026-12-07:",
        first_line_indent=0.75,
    )
    add_code_block(
        doc,
        "## [1.0.0] - 2026-12-07\n"
        "### Added\n"
        "- Модульная архитектура VetCareApp, CLI (--demo / --interactive / --version), RBAC, ЭМКП, слоты, логирование, CI.\n"
        "### Changed\n"
        "- Рефакторинг CLI_COMMANDS, устранение дублей в сервисах, константы, StrEnum.\n"
        "### Fixed\n"
        "- Исправлены datetime TypeError, RBAC в add_pet(), хронология прививок, ввод веса 4,5 и слотов CLI.",
    )

    # 9. Tag и GitHub Release
    add_section_heading(doc, "9. Создание Git Tag v1.0.0 и публикация GitHub Release")
    add_body_paragraph(
        doc,
        "Ветка release/1.0.0 влита в main (коммит dc82b94) и синхронизирована с develop (8e2e0ed). "
        "На ветке main создан аннотированный тег git tag -a v1.0.0 -m 'Release version 1.0.0', "
        "отправленный на GitHub. Далее опубликован релиз «VetCare v1.0.0» (https://github.com/sp44rtacus/vetcare-clinic/releases/tag/v1.0.0) "
        "с примечаниями из docs/RELEASE_NOTES.md и архивами исходного кода (zip / tar.gz).",
        first_line_indent=0.75,
    )
    add_embedded_image(
        doc,
        "day13_05_github_release.png",
        "Рисунок 5 — Опубликованный GitHub Release «VetCare v1.0.0» (бейдж Latest и Assets)",
    )

    # 10. GitHub Pages
    add_section_heading(doc, "10. Оценка публикации через GitHub Pages и инструкция запуска")
    add_body_paragraph(
        doc,
        "Сервис GitHub Pages обслуживает исключительно статические HTML/CSS/JS-файлы на стороне "
        "браузера и не поддерживает запуск серверного кода на Python. Поскольку «VetCare» построен "
        "на Python 3.12+ (модульное ядро, криптография PBKDF2, интерактивный CLI, файловое логирование "
        "и будущий backend FastAPI + SQLite), публикация на GitHub Pages невозможна без выделенного "
        "серверного хостинга. Вместо этого в docs/RELEASE_NOTES.md и README.md приведена точная "
        "инструкция локального запуска версии v1.0.0 через git checkout v1.0.0 и python src/vetcare/main.py.",
        first_line_indent=0.75,
    )

    # 11. Контрольные вопросы
    add_section_heading(doc, "11. Ответы на контрольные вопросы")
    qa_list = [
        ("1. Для чего необходима система контроля версий?", "Для отслеживания всех изменений исходного кода, безопасной параллельной работы команды и возможности отката к любой рабочей версии."),
        ("2. Чем Git отличается от GitHub?", "Git — это локальная распределённая утилита/система контроля версий в терминале, а GitHub — облачный веб-сервис для хранения Git-репозиториев, Pull Request, CI и релизов."),
        ("3. Что такое ветка в Git?", "Изолированный указатель (линия разработки) на последовательность коммитов, позволяющий вести новую задачу без влияния на стабильный код."),
        ("4. В чём разница между Git Flow и GitHub Flow?", "Git Flow использует разделение main + develop + feature/* + release/* + hotfix/* для плановых релизов, а GitHub Flow работает проще: только main и ветки задач через PR."),
        ("5. Что такое Pull Request?", "Запрос на слияние изменений из одной ветки в другую на платформе (GitHub), сопровождаемый описанием, проверкой CI и процедурой Code Review."),
        ("6. Почему возникают конфликты слияния?", "Когда в двух сливаемых ветках независимо изменены одни и те же строки одного файла (или файл удалён в одной и изменён в другой) от общего предка."),
        ("7. Чем Merge отличается от Rebase?", "Merge соединяет две ветки новым merge-коммитом, сохраняя историю как есть; Rebase переписывает коммиты одной ветки поверх другой в одну прямую линию."),
        ("8. Что такое семантическое версионирование (SemVer)?", "Стандарт нумерации версий MAJOR.MINOR.PATCH: несовместимые изменения (MAJOR), новая совместимая функциональность (MINOR), исправления багов (PATCH)."),
        ("9. Для чего используется Git Tag?", "Чтобы поставить постоянную именованную метку (например, v1.0.0) на конкретный релизный коммит."),
        ("10. Что должно содержаться в CHANGELOG?", "Структурированный по версиям и датам перечень значимых изменений для пользователей и команды (Added, Changed, Fixed)."),
        ("11. Чем GitHub Release отличается от обычного коммита?", "GitHub Release привязан к версионному тегу, содержит оформленные Release Notes для пользователей и готовые архивы/артефакты сборки."),
        ("12. Почему GitHub Pages не подходит для размещения серверных приложений?", "GitHub Pages отдаёт только статические клиентские файлы (HTML/CSS/JS) и не предоставляет серверную среду выполнения для Python, FastAPI или баз данных."),
    ]
    for q, a in qa_list:
        add_body_paragraph(doc, "", bold_prefix=q, space_after=2)
        add_body_paragraph(doc, a, bold_prefix="Ответ: ", first_line_indent=0.5, space_after=6)

    # 12. Выводы
    add_section_heading(doc, "12. Итоговые выводы")
    add_body_paragraph(
        doc,
        "В ходе тринадцатого дня практики проект «VetCare» доведён до первого стабильного релиза v1.0.0. "
        "Внедрена стратегия Git Flow (docs/GIT_WORKFLOW.md), организованы ветки develop, feature/cli-version, "
        "feature/release-notes и release/1.0.0, проведён Pull Request #1 с Code Review, смоделирован и "
        "вручную разрешён конфликт слияния без потери изменений, оформлены CHANGELOG.md и RELEASE_NOTES.md "
        "(с обоснованием невозможности публикации Python-сервера на GitHub Pages). Создан тег v1.0.0 и "
        "опубликован официальный GitHub Release, а все 75 тестов и Ruff подтверждают стабильность сборки.",
        first_line_indent=0.75,
    )

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUTPUT_PATH))
    print(f"Saved Day 13 report to: {OUTPUT_PATH}")


if __name__ == "__main__":
    build_report_day13()
