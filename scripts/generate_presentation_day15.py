"""Генератор итоговой презентации проекта VetCare (День 15, 15 слайдов 16:9)."""

from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

ROOT_DIR = Path(__file__).resolve().parent.parent
DIAGRAMS_DIR = ROOT_DIR / "docs" / "diagrams"
OUTPUT_PPTX = ROOT_DIR / "presentation" / "Project_Presentation.pptx"

NAVY = RGBColor(15, 23, 42)       # #0F172A
SLATE_BG = RGBColor(248, 250, 252)  # #F8FAFC
WHITE = RGBColor(255, 255, 255)
TEAL = RGBColor(13, 148, 136)     # #0D9488
TEAL_LIGHT = RGBColor(20, 184, 166)
TEXT_DARK = RGBColor(30, 41, 59)  # #1E293B
TEXT_MUTED = RGBColor(71, 85, 105)
BORDER = RGBColor(203, 213, 225)
AMBER = RGBColor(217, 119, 6)
FONT_MAIN = "Segoe UI"


def _set_bg(slide, color: RGBColor) -> None:
    """Устанавливает сплошной цвет фона слайда."""
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def _add_card(slide, left: float, top: float, width: float, height: float, accent: RGBColor = TEAL):
    """Добавляет белую карточку с рамкой и верхней акцентной полосой."""
    box = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    box.adjustments[0] = 0.03
    box.fill.solid()
    box.fill.fore_color.rgb = WHITE
    box.line.color.rgb = BORDER
    box.line.width = Pt(1)

    bar = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(0.08)
    )
    bar.fill.solid()
    bar.fill.fore_color.rgb = accent
    bar.line.fill.background()
    return box


def _add_bullets(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    items: list[tuple[str, str] | str],
    font_size: int = 15,
    color: RGBColor = TEXT_DARK,
) -> None:
    """Добавляет список пунктов с опциональным жирным заголовком строки."""
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    for idx, item in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(8)
        p.line_spacing = 1.15
        if isinstance(item, tuple):
            r1 = p.add_run()
            r1.text = f"▪ {item[0]} "
            r1.font.name = FONT_MAIN
            r1.font.size = Pt(font_size)
            r1.font.bold = True
            r1.font.color.rgb = TEAL if color == TEXT_DARK else TEAL_LIGHT

            r2 = p.add_run()
            r2.text = item[1]
            r2.font.name = FONT_MAIN
            r2.font.size = Pt(font_size)
            r2.font.color.rgb = color
        else:
            r = p.add_run()
            r.text = f"▪ {item}"
            r.font.name = FONT_MAIN
            r.font.size = Pt(font_size)
            r.font.color.rgb = color


def _add_title(slide, title: str, subtitle: str = "", slide_num: int = 0) -> None:
    """Рисует шапку слайда и нижний колонтитул."""
    _set_bg(slide, SLATE_BG)
    header = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.1)
    )
    header.fill.solid()
    header.fill.fore_color.rgb = NAVY
    header.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.6), Inches(0.16), Inches(11.8), Inches(0.8))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = title
    r.font.name = FONT_MAIN
    r.font.size = Pt(24)
    r.font.bold = True
    r.font.color.rgb = WHITE

    if subtitle:
        p2 = tf.add_paragraph()
        r2 = p2.add_run()
        r2.text = subtitle
        r2.font.name = FONT_MAIN
        r2.font.size = Pt(12)
        r2.font.color.rgb = RGBColor(148, 163, 184)

    footer = slide.shapes.add_textbox(Inches(0.6), Inches(7.05), Inches(12.1), Inches(0.35))
    fp = footer.text_frame.paragraphs[0]
    fr = fp.add_run()
    fr.text = f"VetCare v1.0.0  |  ИСП 431, Ундун С. А.  |  Слайд {slide_num} / 15"
    fr.font.name = FONT_MAIN
    fr.font.size = Pt(10)
    fr.font.color.rgb = TEXT_MUTED
    fp.alignment = PP_ALIGN.RIGHT


def _add_card_heading(slide, left: float, top: float, width: float, text: str, size: int = 16) -> None:
    """Добавляет заголовок внутри карточки."""
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(0.45))
    p = tb.text_frame.paragraphs[0]
    r = p.add_run()
    r.text = text
    r.font.name = FONT_MAIN
    r.font.size = Pt(size)
    r.font.bold = True
    r.font.color.rgb = NAVY


def _add_fitted_image(slide, filename: str, left: float, top: float, max_w: float, max_h: float) -> None:
    """Вставляет изображение в прямоугольник с сохранением пропорций."""
    img_path = DIAGRAMS_DIR / filename
    with Image.open(img_path) as im:
        iw, ih = im.size
    box_w = Inches(max_w)
    box_h = Inches(max_h)
    ratio = min(box_w / iw, box_h / ih)
    w = int(iw * ratio)
    h = int(ih * ratio)
    x = int(Inches(left) + (box_w - w) / 2)
    y = int(Inches(top) + (box_h - h) / 2)
    slide.shapes.add_picture(str(img_path), x, y, width=w, height=h)


def build_presentation() -> None:
    """Создаёт презентацию из 15 слайдов и сохраняет в presentation/Project_Presentation.pptx."""
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # 1. Титульный слайд
    s1 = prs.slides.add_slide(blank)
    _set_bg(s1, NAVY)
    accent_bar = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(0.85), Inches(0.14), Inches(5.7))
    accent_bar.fill.solid()
    accent_bar.fill.fore_color.rgb = TEAL_LIGHT
    accent_bar.line.fill.background()

    tb = s1.shapes.add_textbox(Inches(1.25), Inches(0.85), Inches(11.3), Inches(5.7))
    tf = tb.text_frame
    tf.word_wrap = True
    p_org = tf.paragraphs[0]
    r_org = p_org.add_run()
    r_org.text = (
        "МИНИСТЕРСТВО ОБРАЗОВАНИЯ НОВОСИБИРСКОЙ ОБЛАСТИ\n"
        "ГОСУДАРСТВЕННОЕ БЮДЖЕТНОЕ ПРОФЕССИОНАЛЬНОЕ ОБРАЗОВАТЕЛЬНОЕ УЧРЕЖДЕНИЕ\n"
        "НОВОСИБИРСКОЙ ОБЛАСТИ «НОВОСИБИРСКИЙ ЭЛЕКТРОМЕХАНИЧЕСКИЙ КОЛЛЕДЖ»"
    )
    r_org.font.name = FONT_MAIN
    r_org.font.size = Pt(12)
    r_org.font.bold = True
    r_org.font.color.rgb = RGBColor(203, 213, 225)

    p0 = tf.add_paragraph()
    p0.space_before = Pt(22)
    r0 = p0.add_run()
    r0.text = "ПРОИЗВОДСТВЕННАЯ ПРАКТИКА  |  ЗАЩИТА ПРОЕКТА"
    r0.font.name = FONT_MAIN
    r0.font.size = Pt(14)
    r0.font.bold = True
    r0.font.color.rgb = TEAL_LIGHT

    p1 = tf.add_paragraph()
    p1.space_before = Pt(14)
    r1 = p1.add_run()
    r1.text = "VetCare v1.0.0"
    r1.font.name = FONT_MAIN
    r1.font.size = Pt(46)
    r1.font.bold = True
    r1.font.color.rgb = WHITE

    p2 = tf.add_paragraph()
    p2.space_before = Pt(10)
    r2 = p2.add_run()
    r2.text = "Информационная система ветеринарной клиники:\nзапись на приём, электронная карта питомца, график прививок и назначений"
    r2.font.name = FONT_MAIN
    r2.font.size = Pt(22)
    r2.font.color.rgb = RGBColor(203, 213, 225)

    p3 = tf.add_paragraph()
    p3.space_before = Pt(34)
    r3 = p3.add_run()
    r3.text = (
        "Выполнил: студент группы ИСП 431 Ундун С. А. (09.02.07)\n"
        "Руководитель практики: Роман Владимирович  |  г. Новосибирск, 2026 г."
    )
    r3.font.name = FONT_MAIN
    r3.font.size = Pt(15)
    r3.font.color.rgb = RGBColor(148, 163, 184)

    # 2. Актуальность проекта
    s2 = prs.slides.add_slide(blank)
    _add_title(s2, "Актуальность проекта", "Почему автоматизация необходима малым и средним ветклиникам", 2)
    _add_card(s2, 0.7, 1.5, 5.8, 5.1)
    _add_card_heading(s2, 0.95, 1.75, 5.3, "Ситуация на рынке сегодня")
    _add_bullets(s2, 0.95, 2.3, 5.3, 4.0, [
        ("Бумажные журналы и Excel:", "разрозненный учёт записей и амбулаторных карт."),
        ("Высокая стоимость МИС:", "корпоративные системы избыточны для локальных клиник."),
        ("Потеря истории болезней:", "сложно отследить прошлые диагнозы и аллергии питомца."),
        ("Пропуск ревакцинаций:", "отсутствие автоматического расчёта сроков прививок."),
    ], font_size=15)
    _add_card(s2, 6.8, 1.5, 5.8, 5.1, accent=AMBER)
    _add_card_heading(s2, 7.05, 1.75, 5.3, "Последствия для клиники и клиентов")
    _add_bullets(s2, 7.05, 2.3, 5.3, 4.0, [
        ("Двойное бронирование:", "накладки двух пациентов на один слот врача."),
        ("Задержки в регистратуре:", "долгий поиск карты питомца по фамилии владельца."),
        ("Риск для здоровья питомцев:", "повторное назначение аллергенов или пропуск прививки."),
        ("Потеря лояльности:", "отсутствие прозрачной истории визитов у владельца."),
    ], font_size=15)

    # 3. Проблема и её решение
    s3 = prs.slides.add_slide(blank)
    _add_title(s3, "Проблема и предлагаемое решение", "От ручного учёта к централизованному ядру VetCare", 3)
    _add_card(s3, 0.7, 1.5, 5.8, 5.1, accent=AMBER)
    _add_card_heading(s3, 0.95, 1.75, 5.3, "Ключевые проблемы")
    _add_bullets(s3, 0.95, 2.35, 5.3, 4.0, [
        "Запись ведётся без проверки пересечений расписания врача.",
        "Нет единой электронной медицинской карты питомца (ЭМКП).",
        "Отсутствует контроль прав доступа (RBAC) к данным пациентов.",
        "Сроки следующей вакцинации рассчитываются вручную.",
    ], font_size=16)
    _add_card(s3, 6.8, 1.5, 5.8, 5.1, accent=TEAL)
    _add_card_heading(s3, 7.05, 1.75, 5.3, "Решение в VetCare v1.0.0")
    _add_bullets(s3, 7.05, 2.35, 5.3, 4.0, [
        ("Жёсткий контроль слотов:", "генерация 30-мин сетки 09:00–20:00 + SlotConflictError."),
        ("Цифровая ЭМКП:", "анкета, вес, аллергии, история осмотров и поиск по базе."),
        ("Безопасность и RBAC:", "4 роли, PBKDF2-HMAC-SHA256 и фильтрация логов."),
        ("Календарь прививок:", "авторасчёт next_due_date (+365 дней) и статусы soon/overdue."),
    ], font_size=15)

    # 4. Цель и задачи
    s4 = prs.slides.add_slide(blank)
    _add_title(s4, "Цель и задачи разработки", "Этапы инженерного цикла от концепции до релиза v1.0.0", 4)
    _add_card(s4, 0.7, 1.45, 11.9, 1.35)
    _add_card_heading(s4, 0.95, 1.62, 11.4, "Цель проекта")
    _add_bullets(s4, 0.95, 2.08, 11.4, 0.65, [
        "Разработать надёжную модульную информационную систему ветеринарной клиники на Python 3.12+, объединяющую запись на приём, ЭМКП и календарь вакцинации с автоматическим контролем качества.",
    ], font_size=15)
    _add_card(s4, 0.7, 3.05, 5.8, 3.65)
    _add_card_heading(s4, 0.95, 3.25, 5.3, "Проектирование и реализация")
    _add_bullets(s4, 0.95, 3.75, 5.3, 2.8, [
        "Формализовать 12 FR и 10 NFR, Use Case, UML, IDEF0 и DFD.",
        "Соблюсти модульную архитектуру: Auth, EMKP, Schedule + VetCareApp.",
        "Внедрить доменные исключения VetCareError и валидаторы.",
    ], font_size=14)
    _add_card(s4, 6.8, 3.05, 5.8, 3.65)
    _add_card_heading(s4, 7.05, 3.25, 5.3, "Верификация, качество и релиз")
    _add_bullets(s4, 7.05, 3.75, 5.3, 2.8, [
        "Провести ручное и модульное тестирование (77 автотестов, 89% покрытие).",
        "Настроить линтер Ruff (0 ошибок) и CI в GitHub Actions.",
        "Выпустить релиз v1.0.0 с руководством пользователя и установки.",
    ], font_size=14)

    # 5. Целевая аудитория
    s5 = prs.slides.add_slide(blank)
    _add_title(s5, "Целевая аудитория и ролевая модель (RBAC)", "Разграничение прав для 4 категорий пользователей", 5)
    cards = [
        ("Владелец (OWNER)", TEAL, [
            "Регистрация и безопасный вход.",
            "Создание и обновление ЭМКП своих питомцев.",
            "Выбор свободного слота и отмена записи.",
            "Просмотр истории и графика прививок.",
        ]),
        ("Ветеринар (VET)", NAVY, [
            "Просмотр назначенного расписания.",
            "Ведение приёма (IN_PROGRESS -> COMPLETED).",
            "Фиксация жалоб, диагноза и назначений.",
            "Оформление вакцинации (+365 дней).",
        ]),
        ("Администратор (ADMIN)", TEAL, [
            "Регистрация персонала клиники.",
            "Подтверждение, перенос и отмена записей.",
            "Отметка неявки (NO_SHOW).",
            "Просмотр сводной статистики клиники.",
        ]),
        ("Гость (GUEST)", AMBER, [
            "Просмотр каталога услуг и цен.",
            "Просмотр списка врачей клиники.",
            "Публичная регистрация владельца.",
            "Ограничен от доступа к ЭМКП и записям.",
        ]),
    ]
    for i, (heading, col, bullets) in enumerate(cards):
        col_x = 0.7 + (i % 2) * 6.1
        row_y = 1.45 + (i // 2) * 2.75
        _add_card(s5, col_x, row_y, 5.8, 2.5, accent=col)
        _add_card_heading(s5, col_x + 0.25, row_y + 0.18, 5.3, heading)
        _add_bullets(s5, col_x + 0.25, row_y + 0.65, 5.3, 1.75, bullets, font_size=13)

    # 6. Функциональные возможности
    s6 = prs.slides.add_slide(blank)
    _add_title(s6, "Функциональные возможности VetCare v1.0.0", "Реализованный функционал ядра и консольного интерфейса", 6)
    _add_card(s6, 0.7, 1.45, 5.8, 5.2)
    _add_card_heading(s6, 0.95, 1.7, 5.3, "Учёт пациентов и клинические процессы")
    _add_bullets(s6, 0.95, 2.2, 5.3, 4.3, [
        ("Электронная карта питомца:", "кличка, вид, порода, дата рождения, вес (0.01..200 кг), аллергии."),
        ("Изоляция данных:", "владелец видит и редактирует только своих питомцев."),
        ("Поиск ЭМКП:", "поиск по кличке, виду и породе для врачей и админов."),
        ("Протокол осмотра:", "создание MedicalRecord с привязкой к завершённому визиту."),
        ("Вакцинация:", "авторасчёт ревакцинации и индикация ok / soon / overdue."),
    ], font_size=14)
    _add_card(s6, 6.8, 1.45, 5.8, 5.2)
    _add_card_heading(s6, 7.05, 1.7, 5.3, "Расписание, безопасность и CLI")
    _add_bullets(s6, 7.05, 2.2, 5.3, 4.3, [
        ("Свободные слоты:", "30-минутная сетка 09:00–20:00 (22 слота/день)."),
        ("Анти-дубль слотов:", "исключение двойного бронирования (SlotConflictError)."),
        ("State Machine визита:", "PENDING -> CONFIRMED -> IN_PROGRESS -> COMPLETED / CANCELLED / NO_SHOW."),
        ("Маскировка логов:", "SensitiveDataFilter скрывает пароли и токены в application.log."),
        ("Режимы запуска:", "--demo, --interactive (с вводом веса 4,5 и выбором слотов), --version."),
    ], font_size=14)

    # 7. Используемые технологии
    s7 = prs.slides.add_slide(blank)
    _add_title(s7, "Используемые технологии и стек инструментов", "Осознанный выбор стека под задачи надёжности и скорости разработки", 7)
    _add_card(s7, 0.7, 1.45, 5.8, 5.2)
    _add_card_heading(s7, 0.95, 1.7, 5.3, "Технологический стек v1.0.0")
    _add_bullets(s7, 0.95, 2.2, 5.3, 4.3, [
        ("Python 3.12+:", "типизация, dataclasses(frozen=True), StrEnum, datetime.UTC."),
        ("Криптография:", "hashlib.pbkdf2_hmac (SHA-256, 100k итераций) + secrets.compare_digest."),
        ("Логирование:", "стандартный logging + кастомный SensitiveDataFilter."),
        ("Задел под веб-слой:", "FastAPI, Uvicorn, SQLAlchemy, Jinja2 в requirements.txt и каркасах."),
    ], font_size=14)
    _add_card(s7, 6.8, 1.45, 5.8, 5.2)
    _add_card_heading(s7, 7.05, 1.7, 5.3, "Инженерная инфраструктура качества")
    _add_bullets(s7, 7.05, 2.2, 5.3, 4.3, [
        ("pytest 9.2 + pytest-cov 7.1:", "77 автотестов, измерение Statements и Branches."),
        ("Ruff 0.17.7:", "статический анализ стиля, импортов и сложности (0 ошибок)."),
        ("Git Flow + GitHub Actions:", "автопрогон тестов и порога покрытия >= 60% на каждый push/PR."),
        ("python-docx / python-pptx:", "воспроизводимая генерация отчётов и презентации."),
    ], font_size=14)

    # 8. Архитектура приложения (реальная диаграмма компонентов!)
    s8 = prs.slides.add_slide(blank)
    _add_title(s8, "Архитектура приложения (UML Component Diagram)", "Слоистая модульная организация и Dependency Injection", 8)
    _add_card(s8, 0.6, 1.35, 8.2, 5.5)
    _add_fitted_image(s8, "component.png", 0.72, 1.5, 7.96, 5.2)
    _add_card(s8, 9.0, 1.35, 3.7, 5.5)
    _add_card_heading(s8, 9.2, 1.58, 3.3, "Ключевые принципы")
    _add_bullets(s8, 9.2, 2.1, 3.3, 4.6, [
        ("Фасад VetCareApp:", "единая точка оркестрации (DI + Session Context)."),
        ("Изоляция модулей:", "AuthService, EmkpService, ScheduleService не зависят от CLI."),
        ("Domain SSOT:", "сущности, валидаторы и иерархия VetCareError."),
        ("Infrastructure:", "AppConfig и потокобезопасный логгер."),
    ], font_size=13)

    # 9. Структура программного продукта
    s9 = prs.slides.add_slide(blank)
    _add_title(s9, "Структура программного продукта", "Реальная организация каталогов репозитория vetcare-clinic", 9)
    _add_card(s9, 0.7, 1.45, 6.2, 5.2)
    _add_card_heading(s9, 0.95, 1.7, 5.7, "Исходный код и тесты")
    _add_bullets(s9, 0.95, 2.2, 5.7, 4.3, [
        ("config/:", "settings.py (AppConfig) и шаблон .env.example."),
        ("src/vetcare/domain/:", "entities.py, exceptions.py, validators.py."),
        ("src/vetcare/modules/:", "пакеты auth/, emkp/, schedule/ (сервис + утилиты)."),
        ("src/vetcare/infrastructure/:", "logger.py (SensitiveDataFilter, close_logging)."),
        ("src/vetcare/app.py & main.py:", "фасад VetCareApp и CLI-точка входа."),
        ("tests/:", "7 модулей тестов + проверка структуры (77 passed)."),
    ], font_size=14)
    _add_card(s9, 7.2, 1.45, 5.4, 5.2)
    _add_card_heading(s9, 7.45, 1.7, 4.9, "Документация, CI и релиз")
    _add_bullets(s9, 7.45, 2.2, 4.9, 4.3, [
        (".github/workflows/tests.yml:", "CI-проверка pytest и покрытия."),
        ("docs/:", "USER_GUIDE.md, INSTALLATION_GUIDE.md, TROUBLESHOOTING.md, GIT_WORKFLOW.md."),
        ("docs/testing/ & metrics/:", "стратегия, 18 кейсов, баг-репорты, 12 метрик качества."),
        ("presentation/:", "Project_Presentation.pptx, Speech.docx, Defense_Questions.docx."),
        ("CHANGELOG.md & README.md:", "история релиза v1.0.0 и точка входа."),
    ], font_size=14)

    # 10. Реализация основных функций (State Machine + ключевые решения)
    s10 = prs.slides.add_slide(blank)
    _add_title(s10, "Реализация ключевых бизнес-механизмов", "Жизненный цикл записи на приём, валидация и безопасность", 10)
    _add_card(s10, 0.6, 1.35, 7.2, 5.5)
    _add_fitted_image(s10, "state-machine.png", 0.72, 1.5, 6.96, 5.2)
    _add_card(s10, 8.0, 1.35, 4.7, 5.5)
    _add_card_heading(s10, 8.2, 1.58, 4.3, "Защитные механизмы в коде")
    _add_bullets(s10, 8.2, 2.1, 4.3, 4.6, [
        ("State Machine:", "матрица VALID_APPOINTMENT_TRANSITIONS запрещает откат COMPLETED -> CANCELLED."),
        ("Строгая валидация дат:", "_ensure_pure_date() отсеивает datetime как подкласс date и прививки до рождения."),
        ("Иерархия VetCareError:", "error_code и безопасный user_message без утечки внутренних путей."),
        ("Рефакторинг (День 11):", "CLI_COMMANDS снизил сложность C901 с 14 до <= 6."),
    ], font_size=13)

    # 11. Тестирование и результаты
    s11 = prs.slides.add_slide(blank)
    _add_title(s11, "Тестирование, метрики качества и CI", "Подтверждение надёжности количественными измерениями", 11)
    _add_card(s11, 0.6, 1.35, 7.6, 5.5)
    _add_fitted_image(s11, "day12_04_coverage_after.png", 0.72, 1.5, 7.36, 5.2)
    _add_card(s11, 8.4, 1.35, 4.3, 5.5)
    _add_card_heading(s11, 8.6, 1.58, 3.9, "Итоговые показатели")
    _add_bullets(s11, 8.6, 2.1, 3.9, 4.6, [
        ("77 / 77 автотестов (100%):", "модульные, интеграционные, отладка, исключения, фиксы."),
        ("Покрытие кода 89%:", "auth/service.py, validators.py, security.py и slots.py — 100%."),
        ("Ручной прогон (День 9):", "18/18 тест-кейсов, 5 реальных багов найдены и закрыты (DRE = 100%)."),
        ("Производительность:", "93–348 мс в ядре (< 3 с по NFR-01), 0 ошибок Ruff, CI green."),
    ], font_size=13)

    # 12. Демонстрация приложения
    s12 = prs.slides.add_slide(blank)
    _add_title(s12, "Сценарий демонстрации приложения", "Живой прогон CLI + резервный комплект скриншотов", 12)
    _add_card(s12, 0.6, 1.35, 6.2, 5.5)
    _add_fitted_image(s12, "day14_ui_05_demo_e2e.png", 0.72, 1.5, 5.96, 5.2)
    _add_card(s12, 7.0, 1.35, 5.7, 5.5)
    _add_card_heading(s12, 7.2, 1.58, 5.3, "План демонстрации (4 шага)")
    _add_bullets(s12, 7.2, 2.08, 5.3, 2.7, [
        ("Шаг 1:", "python src/vetcare/main.py --version -> VetCare 1.0.0."),
        ("Шаг 2:", "прогон --demo (5 сквозных сценариев всех 3 ролей)."),
        ("Шаг 3:", "в --interactive — регистрация, вход, карта Барсика (вес 4,5), запись на свободный слот."),
        ("Шаг 4:", "демонстрация перехвата ошибок (abc, pet_999) и выход."),
    ], font_size=13)
    _add_fitted_image(s12, "day14_ui_03_add_pet_and_book.png", 7.15, 4.85, 5.4, 1.85)

    # 13. Достигнутые результаты
    s13 = prs.slides.add_slide(blank)
    _add_title(s13, "Достигнутые результаты и релиз v1.0.0", "Итоги полного 14-дневного цикла разработки", 13)
    _add_card(s13, 0.6, 1.35, 6.3, 5.5)
    _add_fitted_image(s13, "day13_05_github_release.png", 0.72, 1.5, 6.06, 5.2)
    _add_card(s13, 7.1, 1.35, 5.6, 5.5)
    _add_card_heading(s13, 7.3, 1.58, 5.2, "Готовый продукт и артефакты")
    _add_bullets(s13, 7.3, 2.1, 5.2, 4.6, [
        ("Релиз v1.0.0 на GitHub:", "тег v1.0.0, CHANGELOG.md, RELEASE_NOTES.md, Assets."),
        ("Метрики кода:", "24 файла, 2045 LOC, L_avg = 13.47 строк, CC <= 8, 0 дублей."),
        ("Качество и CI:", "77/77 тестов, 89% покрытие, Ruff = 0, GitHub Actions green."),
        ("Документация:", "USER_GUIDE.md, INSTALLATION_GUIDE.md (проверено в чистом .venv), TROUBLESHOOTING.md."),
    ], font_size=14)

    # 14. Перспективы развития
    s14 = prs.slides.add_slide(blank)
    _add_title(s14, "Ограничения v1.0.0 и перспективы развития", "Дорожная карта версии v1.1.0+", 14)
    _add_card(s14, 0.7, 1.45, 5.8, 5.2, accent=AMBER)
    _add_card_heading(s14, 0.95, 1.7, 5.3, "Текущие ограничения v1.0.0")
    _add_bullets(s14, 0.95, 2.25, 5.3, 4.1, [
        "Данные в текущей сборке хранятся в оперативной памяти (in-memory).",
        "Пользовательский интерфейс реализован в виде CLI; HTML/Jinja2-шаблоны подготовлены как каркас.",
        "Слоты рассчитываются по общему расписанию клиники без индивидуальных выходных смен врачей (FR-05).",
    ], font_size=15)
    _add_card(s14, 6.8, 1.45, 5.8, 5.2, accent=TEAL)
    _add_card_heading(s14, 7.05, 1.7, 5.3, "План развития (v1.1.0 – v2.0.0)")
    _add_bullets(s14, 7.05, 2.25, 5.3, 4.1, [
        ("Подключение SQLAlchemy + SQLite:", "постоянное хранение и Alembic-миграции без правки бизнес-сервисов."),
        ("Запуск веб-слоя FastAPI + Jinja2:", "адаптивные страницы для владельцев и врачей + HTTP-тесты."),
        ("Гибкие графики смен и уведомления:", "индивидуальные смены врачей (FR-05) и напоминания о прививках."),
    ], font_size=14)

    # 15. Заключение
    s15 = prs.slides.add_slide(blank)
    _set_bg(s15, NAVY)
    bar15 = s15.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.5), Inches(0.14), Inches(4.4))
    bar15.fill.solid()
    bar15.fill.fore_color.rgb = TEAL_LIGHT
    bar15.line.fill.background()

    tb15 = s15.shapes.add_textbox(Inches(1.25), Inches(1.5), Inches(11.0), Inches(4.6))
    tf15 = tb15.text_frame
    tf15.word_wrap = True
    h15 = tf15.paragraphs[0]
    rh15 = h15.add_run()
    rh15.text = "Спасибо за внимание!"
    rh15.font.name = FONT_MAIN
    rh15.font.size = Pt(40)
    rh15.font.bold = True
    rh15.font.color.rgb = WHITE

    sub15 = tf15.add_paragraph()
    sub15.space_before = Pt(16)
    rsub = sub15.add_run()
    rsub.text = (
        "Проект VetCare v1.0.0 полностью реализован, протестирован и готов к вопросам комиссии.\n\n"
        "Репозиторий и релиз: https://github.com/sp44rtacus/vetcare-clinic\n"
        "Исполнитель: Ундун С. А., группа ИСП 431 (09.02.07)"
    )
    rsub.font.name = FONT_MAIN
    rsub.font.size = Pt(18)
    rsub.font.color.rgb = RGBColor(203, 213, 225)

    OUTPUT_PPTX.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUTPUT_PPTX))
    print(f"Saved presentation ({len(prs.slides)} slides) to: {OUTPUT_PPTX}")


if __name__ == "__main__":
    build_presentation()
