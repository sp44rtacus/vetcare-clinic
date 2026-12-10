"""Генератор функциональных диаграмм IDEF0 (A-0, A0) и потоков данных DFD (Level 0, Level 1)."""

from pathlib import Path
import sys
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from draw_uml_part1 import init_canvas, save_canvas  # noqa: E402


def arrow(ax, p1: tuple[float, float], p2: tuple[float, float], color: str = "#1F2937", lw: float = 1.4) -> None:
    """Рисует стрелку между точками."""
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle="-|>", mutation_scale=12, linewidth=lw, color=color, zorder=3))


def draw_idef_block(ax, cx: float, cy: float, w: float, h: float, code: str, title: str, fontsize: float = 9.0) -> dict:
    """Рисует функциональный блок стандарта IDEF0 с меткой кода в правом нижнем углу."""
    x, y = cx - w / 2, cy - h / 2
    ax.add_patch(Rectangle((x, y), w, h, facecolor="#FFFFFF", edgecolor="#0277BD", linewidth=1.8, zorder=4))
    ax.add_patch(Rectangle((x + w - 4.0, y), 4.0, 2.5, facecolor="#0277BD", edgecolor="#0277BD", zorder=5))
    ax.text(x + w - 2.0, y + 1.25, code, ha="center", va="center", fontsize=8.0, fontweight="bold", color="#FFFFFF", zorder=6)
    ax.text(cx, cy + 0.5, title, ha="center", va="center", fontsize=fontsize, fontweight="bold", color="#111827", zorder=5)
    return {"x": x, "y": y, "w": w, "h": h, "cx": cx, "cy": cy}


def build_idef0_a_minus_0() -> None:
    """Строит контекстную диаграмму IDEF0 A-0."""
    fig, ax = init_canvas(
        "Функциональное моделирование IDEF0 — Диаграмма A-0",
        "Контекстная диаграмма функционирования информационной системы «VetCare»",
        w=100,
        h=64,
    )

    blk = draw_idef_block(
        ax,
        50.0,
        32.0,
        30.0,
        16.0,
        "A-0",
        "Автоматизация записи на приём,\nведения ЭМКП и контроля вакцинации\nв ветеринарной клинике «VetCare»",
        fontsize=9.8,
    )

    # Входы (слева)
    c_in = "#1565C0"
    inputs = [
        (37.5, "Данные владельцев и анкеты питомцев"),
        (32.0, "Запросы на запись и перенос визита"),
        (26.5, "Протоколы осмотра и данные прививок"),
    ]
    for y, label in inputs:
        arrow(ax, (6.0, y), (blk["x"], y), color=c_in)
        ax.text(20.5, y + 1.2, label, ha="center", va="center", fontsize=8.1, color=c_in, fontweight="bold")

    # Управление (сверху)
    c_ctrl = "#B45309"
    ctrls = [
        (42.5, "Правила расписания и\nдлительности слотов"),
        (57.5, "Регламент вакцинации,\nRBAC и ТЗ клиники"),
    ]
    for x, label in ctrls:
        arrow(ax, (x, 54.0), (x, blk["y"] + blk["h"]), color=c_ctrl)
        ax.text(x, 47.0, label, ha="center", va="center", fontsize=8.0, color=c_ctrl, fontweight="bold",
                bbox={"boxstyle": "round,pad=0.18", "facecolor": "white", "edgecolor": "none", "alpha": 0.9})

    # Механизмы (снизу)
    c_mech = "#15803D"
    mechs = [
        (42.5, "Владелец, Ветврач,\nАдминистратор"),
        (57.5, "Python (FastAPI),\nСУБД SQLite и браузер"),
    ]
    for x, label in mechs:
        arrow(ax, (x, 8.0), (x, blk["y"]), color=c_mech)
        ax.text(x, 15.8, label, ha="center", va="center", fontsize=8.0, color=c_mech, fontweight="bold",
                bbox={"boxstyle": "round,pad=0.18", "facecolor": "white", "edgecolor": "none", "alpha": 0.9})

    # Выходы (справа)
    c_out = "#6A1B9A"
    outputs = [
        (37.5, "Подтверждённое расписание приёмов"),
        (32.0, "Электронная карта питомца и назначения"),
        (26.5, "Актуальный график прививок и сроков"),
    ]
    for y, label in outputs:
        arrow(ax, (blk["x"] + blk["w"], y), (94.0, y), color=c_out)
        ax.text(79.5, y + 1.2, label, ha="center", va="center", fontsize=8.1, color=c_out, fontweight="bold")

    save_canvas(fig, "idef0-a-0.png")


def build_idef0_a0() -> None:
    """Строит диаграмму декомпозиции IDEF0 A0 (4 подфункции)."""
    fig, ax = init_canvas(
        "Функциональное моделирование IDEF0 — Диаграмма декомпозиции A0",
        "Декомпозиция системы «VetCare» на четыре взаимосвязанных подпроцесса",
        w=104,
        h=68,
    )

    a1 = draw_idef_block(ax, 21.5, 50.0, 17.5, 8.5, "A1", "Регистрация и\nведение ЭМКП", 8.8)
    a2 = draw_idef_block(ax, 43.0, 37.5, 18.5, 8.5, "A2", "Планирование расписания\nи запись на приём", 8.6)
    a3 = draw_idef_block(ax, 65.0, 25.0, 18.5, 8.5, "A3", "Проведение приёма и\nоформление назначений", 8.6)
    a4 = draw_idef_block(ax, 86.5, 12.5, 18.0, 8.5, "A4", "Учёт вакцинации и\nрасчёт ревакцинации", 8.6)

    c_in, c_ctrl, c_mech, c_out = "#1565C0", "#B45309", "#15803D", "#6A1B9A"

    # Внешние входы слева
    arrow(ax, (1.5, 50.0), (a1["x"], 50.0), color=c_in)
    ax.text(6.8, 52.3, "Анкеты владельцев\nи питомцев", ha="center", fontsize=7.5, color=c_in, fontweight="bold")

    arrow(ax, (15.0, 35.5), (a2["x"], 35.5), color=c_in)
    ax.text(24.0, 33.8, "Запросы на запись / перенос", ha="center", fontsize=7.5, color=c_in, fontweight="bold")

    arrow(ax, (39.0, 23.0), (a3["x"], 23.0), color=c_in)
    ax.text(47.2, 21.3, "Жалобы и данные осмотра", ha="center", fontsize=7.5, color=c_in, fontweight="bold")

    arrow(ax, (61.5, 10.5), (a4["x"], 10.5), color=c_in)
    ax.text(69.5, 8.8, "Данные введённой вакцины", ha="center", fontsize=7.5, color=c_in, fontweight="bold")

    # Управление сверху
    arrow(ax, (21.5, 60.5), (21.5, a1["y"] + a1["h"]), color=c_ctrl)
    ax.text(21.5, 57.5, "Требования RBAC", ha="center", fontsize=7.5, color=c_ctrl, fontweight="bold", bbox={"facecolor": "white", "edgecolor": "none", "pad": 1})

    arrow(ax, (43.0, 60.5), (43.0, a2["y"] + a2["h"]), color=c_ctrl)
    ax.text(43.0, 51.5, "Графики врачей\nи слоты", ha="center", fontsize=7.5, color=c_ctrl, fontweight="bold", bbox={"facecolor": "white", "edgecolor": "none", "pad": 1})

    arrow(ax, (65.0, 60.5), (65.0, a3["y"] + a3["h"]), color=c_ctrl)
    ax.text(65.0, 45.0, "Клинические\nстандарты", ha="center", fontsize=7.5, color=c_ctrl, fontweight="bold", bbox={"facecolor": "white", "edgecolor": "none", "pad": 1})

    arrow(ax, (86.5, 60.5), (86.5, a4["y"] + a4["h"]), color=c_ctrl)
    ax.text(86.5, 36.0, "Регламент\nревакцинации", ha="center", fontsize=7.5, color=c_ctrl, fontweight="bold", bbox={"facecolor": "white", "edgecolor": "none", "pad": 1})

    # Механизмы снизу
    arrow(ax, (21.5, 4.0), (21.5, a1["y"]), color=c_mech)
    ax.text(21.5, 22.0, "Владелец /\nАдминистратор", ha="center", fontsize=7.4, color=c_mech, fontweight="bold", bbox={"facecolor": "white", "edgecolor": "none", "pad": 1})

    arrow(ax, (43.0, 4.0), (43.0, a2["y"]), color=c_mech)
    ax.text(43.0, 14.0, "FastAPI + SQLite", ha="center", fontsize=7.4, color=c_mech, fontweight="bold", bbox={"facecolor": "white", "edgecolor": "none", "pad": 1})

    arrow(ax, (65.0, 4.0), (65.0, a3["y"]), color=c_mech)
    ax.text(65.0, 11.5, "Ветеринарный\nврач", ha="center", fontsize=7.4, color=c_mech, fontweight="bold", bbox={"facecolor": "white", "edgecolor": "none", "pad": 1})

    # Связи между блоками (выход -> вход следующего)
    ax.plot([a1["x"] + a1["w"], 31.8, 31.8], [50.0, 50.0, 39.5], color=c_in, linewidth=1.4, zorder=3)
    arrow(ax, (31.8, 39.5), (a2["x"], 39.5), color=c_in)
    ax.text(32.5, 45.2, "ID ЭМКП\nи профиль", ha="left", fontsize=7.4, color=c_in, fontweight="bold")

    ax.plot([a2["x"] + a2["w"], 53.8, 53.8], [37.5, 37.5, 27.0], color=c_in, linewidth=1.4, zorder=3)
    arrow(ax, (53.8, 27.0), (a3["x"], 27.0), color=c_in)
    ax.text(54.8, 32.8, "Подтверждённый\nвизит", ha="left", fontsize=7.4, color=c_in, fontweight="bold")

    ax.plot([a3["x"] + a3["w"], 75.8, 75.8], [25.0, 25.0, 14.5], color=c_in, linewidth=1.4, zorder=3)
    arrow(ax, (75.8, 14.5), (a4["x"], 14.5), color=c_in)
    ax.text(76.6, 20.3, "Допуск к\nвакцинации", ha="left", fontsize=7.4, color=c_in, fontweight="bold")

    # Внешние выходы справа
    arrow(ax, (a2["x"] + a2["w"], 39.8), (102.0, 39.8), color=c_out)
    ax.text(85.0, 41.3, "Расписание приёмов", ha="center", fontsize=7.5, color=c_out, fontweight="bold")

    arrow(ax, (a3["x"] + a3["w"], 27.3), (102.0, 27.3), color=c_out)
    ax.text(88.5, 28.8, "ЭМКП и лист назначений", ha="center", fontsize=7.5, color=c_out, fontweight="bold")

    arrow(ax, (a4["x"] + a4["w"], 12.5), (102.0, 12.5), color=c_out)
    ax.text(98.8, 15.6, "График\nпрививок", ha="center", fontsize=7.5, color=c_out, fontweight="bold")

    save_canvas(fig, "idef0-a0.png")


def draw_ext_entity(ax, cx: float, cy: float, w: float, h: float, title: str, color: str = "#1E293B") -> dict:
    """Рисует внешнюю сущность DFD (двойной прямоугольник)."""
    x, y = cx - w / 2, cy - h / 2
    ax.add_patch(Rectangle((x, y), w, h, facecolor="#F8FAFC", edgecolor=color, linewidth=1.8, zorder=4))
    ax.add_patch(Rectangle((x + 0.55, y + 0.55), w - 1.1, h - 1.1, facecolor="#F8FAFC", edgecolor=color, linewidth=0.9, zorder=4))
    ax.text(cx, cy, title, ha="center", va="center", fontsize=8.8, fontweight="bold", color="#111827", zorder=5)
    return {"left": (x, cy), "right": (x + w, cy), "top": (cx, y + h), "bottom": (cx, y), "cx": cx, "cy": cy}


def draw_dfd_process(ax, cx: float, cy: float, w: float, h: float, code: str, title: str, color: str = "#0277BD") -> dict:
    """Рисует процесс DFD с шапкой номера процесса."""
    x, y = cx - w / 2, cy - h / 2
    box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.1,rounding_size=1.0", facecolor="#FFFFFF", edgecolor=color, linewidth=1.7, zorder=4)
    ax.add_patch(box)
    ax.plot([x, x + w], [y + h - 2.3, y + h - 2.3], color=color, linewidth=1.1, zorder=5)
    ax.text(cx, y + h - 1.15, code, ha="center", va="center", fontsize=8.0, fontweight="bold", color=color, zorder=6)
    ax.text(cx, cy - 1.0, title, ha="center", va="center", fontsize=8.3, color="#111827", zorder=6)
    return {"left": (x, cy), "right": (x + w, cy), "top": (cx, y + h), "bottom": (cx, y), "cx": cx, "cy": cy}


def draw_datastore(ax, cx: float, cy: float, w: float, h: float, code: str, title: str, color: str = "#334155") -> dict:
    """Рисует хранилище данных DFD (открытый справа блок с ячейкой кода)."""
    x, y = cx - w / 2, cy - h / 2
    ax.add_patch(Rectangle((x, y), w, h, facecolor="#FFFFFF", edgecolor="none", zorder=3))
    # Верхняя, нижняя и левая линии (правая открыта по нотации Gane-Sarson)
    ax.plot([x, x + w], [y + h, y + h], color=color, linewidth=1.6, zorder=4)
    ax.plot([x, x + w], [y, y], color=color, linewidth=1.6, zorder=4)
    ax.plot([x, x], [y, y + h], color=color, linewidth=1.6, zorder=4)
    ax.plot([x + 3.6, x + 3.6], [y, y + h], color=color, linewidth=1.2, zorder=4)
    ax.text(x + 1.8, cy, code, ha="center", va="center", fontsize=8.4, fontweight="bold", color=color, zorder=5)
    ax.text(x + 3.6 + (w - 3.6) / 2, cy, title, ha="center", va="center", fontsize=8.2, fontweight="bold", color="#111827", zorder=5)
    return {"left": (x, cy), "right": (x + w, cy), "top": (cx, y + h), "bottom": (cx, y), "cx": cx, "cy": cy}


def build_dfd_level_0() -> None:
    """Строит диаграмму потоков данных DFD уровня 0."""
    fig, ax = init_canvas(
        "Диаграмма потоков данных DFD — Уровень 0 (Общая схема)",
        "Движение информационных потоков и накопителей данных в системе «VetCare»",
        w=104,
        h=68,
    )

    e_owner = draw_ext_entity(ax, 10.5, 44.0, 15.5, 7.0, "Владелец\nпитомца", "#1565C0")
    e_admin = draw_ext_entity(ax, 10.5, 19.0, 15.5, 7.0, "Администратор", "#C62828")
    e_vet = draw_ext_entity(ax, 92.5, 22.0, 16.0, 7.0, "Ветеринарный\nврач", "#2E7D32")

    p1 = draw_dfd_process(ax, 40.0, 52.0, 20.0, 7.5, "Процесс 1.0", "Аутентификация\nи ведение ЭМКП", "#1565C0")
    p2 = draw_dfd_process(ax, 40.0, 35.0, 20.0, 7.5, "Процесс 2.0", "Онлайн-запись\nи расписание", "#0277BD")
    p3 = draw_dfd_process(ax, 69.0, 22.0, 19.0, 7.5, "Процесс 3.0", "Проведение приёма\nи назначений", "#2E7D32")
    p4 = draw_dfd_process(ax, 69.0, 8.5, 19.0, 7.5, "Процесс 4.0", "Учёт вакцинации\nи графика прививок", "#00838F")

    d1 = draw_datastore(ax, 76.0, 55.0, 23.0, 5.2, "D1", "Пользователи и роли")
    d2 = draw_datastore(ax, 76.0, 44.0, 23.0, 5.2, "D2", "Карты питомцев (ЭМКП)")
    d3 = draw_datastore(ax, 38.0, 18.5, 21.5, 5.2, "D3", "Записи и графики врачей")
    d4 = draw_datastore(ax, 38.0, 7.5, 21.5, 5.2, "D4", "Протоколы и прививки")

    # Потоки данных
    arrow(ax, e_owner["top"], (p1["left"][0], p1["cy"] + 0.5), color="#1565C0")
    ax.text(21.0, 52.0, "Регистрация / анкета питомца", ha="center", fontsize=7.4, color="#1565C0", fontweight="bold")

    arrow(ax, e_owner["right"], (p2["left"][0], p2["cy"] + 1.0), color="#0277BD")
    ax.text(24.0, 40.8, "Выбор врача и слота", ha="center", fontsize=7.4, color="#0277BD", fontweight="bold")

    arrow(ax, e_admin["right"], (p2["left"][0], p2["cy"] - 1.2), color="#C62828")
    ax.text(26.5, 26.8, "График / подтверждение", ha="center", fontsize=7.3, color="#C62828", fontweight="bold",
            bbox={"facecolor": "white", "edgecolor": "none", "pad": 1})

    # Потоки к хранилищам
    arrow(ax, (p1["right"][0], p1["cy"] + 1.5), d1["left"], color="#334155")
    ax.text(57.5, 55.5, "Учётные данные", ha="center", fontsize=7.2, color="#334155")

    arrow(ax, (p1["right"][0], p1["cy"] - 1.5), d2["left"], color="#334155")
    ax.text(57.5, 45.8, "Карта питомца", ha="center", fontsize=7.2, color="#334155")

    arrow(ax, p2["bottom"], d3["top"], color="#334155")
    ax.text(46.0, 26.8, "Бронь / статус слота", ha="center", fontsize=7.2, color="#334155")

    arrow(ax, d3["right"], (p3["left"][0], p3["cy"] - 0.5), color="#334155")
    ax.text(53.5, 17.5, "Визит", ha="center", fontsize=7.2, color="#334155")

    arrow(ax, e_vet["left"], p3["right"], color="#2E7D32")
    ax.text(81.5, 23.6, "Осмотр и\nназначения", ha="center", fontsize=7.3, color="#2E7D32", fontweight="bold")

    arrow(ax, (e_vet["left"][0], e_vet["cy"] - 1.5), p4["right"], color="#00838F")
    ax.text(81.5, 13.0, "Вакцина и\nсерия", ha="center", fontsize=7.3, color="#00838F", fontweight="bold")

    arrow(ax, (p3["left"][0], p3["cy"] - 2.2), (d4["right"][0], d4["cy"] + 1.2), color="#334155")
    arrow(ax, p4["left"], d4["right"], color="#334155")
    ax.text(54.2, 6.2, "Запись о прививке", ha="center", fontsize=7.2, color="#334155")

    # Обратная выдача истории владельцу по левому краю (без пересечения красной стрелки)
    ax.plot([d4["left"][0], 21.5, 21.5, 13.5, e_owner["bottom"][0]], [d4["cy"], d4["cy"], 29.0, 34.0, e_owner["bottom"][1]], color="#6A1B9A", linewidth=1.25, linestyle=(0, (4, 3)), zorder=2)
    arrow(ax, (13.5, 34.0), (e_owner["bottom"][0], e_owner["bottom"][1]), color="#6A1B9A")
    ax.text(10.5, 33.8, "Назначения и\nграфик прививок", ha="center", fontsize=7.3, color="#6A1B9A", fontweight="bold")

    save_canvas(fig, "dfd-level-0.png")


def build_dfd_level_1() -> None:
    """Строит диаграмму потоков данных DFD уровня 1 (декомпозиция процесса 2.0)."""
    fig, ax = init_canvas(
        "Диаграмма потоков данных DFD — Уровень 1 (Декомпозиция процесса 2.0)",
        "Детализация процесса «2.0 Онлайн-запись и управление расписанием»",
        w=104,
        h=68,
    )

    e_owner = draw_ext_entity(ax, 10.5, 42.0, 15.5, 7.0, "Владелец\nпитомца", "#1565C0")
    e_admin = draw_ext_entity(ax, 10.5, 16.0, 15.5, 7.0, "Администратор", "#C62828")

    p21 = draw_dfd_process(ax, 38.0, 52.0, 21.0, 7.5, "Процесс 2.1", "Выбор питомца,\nуслуги и врача", "#0277BD")
    p22 = draw_dfd_process(ax, 38.0, 36.0, 21.0, 7.5, "Процесс 2.2", "Расчёт свободных\nслотов врача", "#0277BD")
    p23 = draw_dfd_process(ax, 70.0, 36.0, 21.0, 7.5, "Процесс 2.3", "Проверка пересечений\nи бронь слота", "#1565C0")
    p24 = draw_dfd_process(ax, 42.0, 16.0, 22.0, 7.5, "Процесс 2.4", "Подтверждение,\nперенос и отмена", "#C62828")

    d1 = draw_datastore(ax, 76.0, 55.0, 23.0, 5.2, "D1", "Справочник услуг и врачей")
    d2 = draw_datastore(ax, 76.0, 46.0, 23.0, 5.2, "D2", "Карты питомцев (ЭМКП)")
    d3 = draw_datastore(ax, 76.0, 16.0, 23.0, 5.2, "D3", "Записи и графики врачей")

    # Потоки
    arrow(ax, e_owner["top"], p21["left"], color="#1565C0")
    ax.text(21.5, 50.0, "Параметры визита", ha="center", fontsize=7.5, color="#1565C0", fontweight="bold")

    arrow(ax, (d1["left"][0], d1["cy"] - 0.5), (p21["right"][0], p21["cy"] + 1.0), color="#334155")
    arrow(ax, d2["left"], (p21["right"][0], p21["cy"] - 1.5), color="#334155")
    ax.text(56.5, 51.0, "Услуги и питомцы", ha="center", fontsize=7.3, color="#334155")

    arrow(ax, p21["bottom"], p22["top"], color="#0277BD")
    ax.text(44.0, 44.2, "ID врача и дата", ha="center", fontsize=7.4, color="#0277BD")

    arrow(ax, (d3["left"][0], d3["cy"] + 1.5), (p22["right"][0], p22["cy"] - 1.5), color="#334155")
    ax.text(52.0, 29.0, "График и занятые слоты", ha="center", fontsize=7.3, color="#334155")

    arrow(ax, p22["right"], p23["left"], color="#1565C0")
    ax.text(54.0, 37.6, "Свободный слот", ha="center", fontsize=7.5, color="#1565C0", fontweight="bold")

    arrow(ax, p23["bottom"], (d3["cx"] - 6.0, d3["top"][1]), color="#1565C0")
    ax.text(76.5, 26.2, "Новая запись\n(PENDING)", ha="center", fontsize=7.4, color="#1565C0", fontweight="bold")

    arrow(ax, e_admin["right"], p24["left"], color="#C62828")
    ax.text(24.5, 17.6, "Команда статуса", ha="center", fontsize=7.4, color="#C62828", fontweight="bold")

    arrow(ax, (e_owner["bottom"][0] + 3.0, e_owner["bottom"][1]), (p24["left"][0] + 3.0, p24["top"][1]), color="#1565C0")
    ax.text(20.5, 29.0, "Отмена\nвладельцем", ha="center", fontsize=7.3, color="#1565C0")

    arrow(ax, p24["right"], d3["left"], color="#C62828")
    ax.text(58.8, 17.6, "Обновлённый статус", ha="center", fontsize=7.3, color="#C62828", fontweight="bold")

    save_canvas(fig, "dfd-level-1.png")


if __name__ == "__main__":
    build_idef0_a_minus_0()
    build_idef0_a0()
    build_dfd_level_0()
    build_dfd_level_1()
