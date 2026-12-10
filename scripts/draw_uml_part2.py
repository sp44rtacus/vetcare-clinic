"""Генератор поведенческих UML-диаграмм: Деятельность, Состояния и Кооперация (VetCare)."""

from pathlib import Path
import sys
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from draw_uml_part1 import init_canvas, save_canvas  # noqa: E402


def draw_action(ax, cx: float, cy: float, w: float, h: float, text: str, edge: str = "#1565C0", fill: str = "#EFF6FF") -> dict:
    """Рисует блок действия на диаграмме деятельности."""
    box = FancyBboxPatch(
        (cx - w / 2, cy - h / 2),
        w,
        h,
        boxstyle="round,pad=0.1,rounding_size=0.8",
        facecolor=fill,
        edgecolor=edge,
        linewidth=1.4,
        zorder=4,
    )
    ax.add_patch(box)
    ax.text(cx, cy, text, ha="center", va="center", fontsize=8.0, color="#111827", zorder=5)
    return {"top": (cx, cy + h / 2), "bottom": (cx, cy - h / 2), "left": (cx - w / 2, cy), "right": (cx + w / 2, cy), "cx": cx, "cy": cy}


def draw_decision(ax, cx: float, cy: float, r: float = 2.1, color: str = "#D97706") -> dict:
    """Рисует ромб ветвления."""
    pts = [(cx, cy + r), (cx + r * 1.25, cy), (cx, cy - r), (cx - r * 1.25, cy)]
    ax.add_patch(Polygon(pts, closed=True, facecolor="#FFFBEB", edgecolor=color, linewidth=1.6, zorder=4))
    return {"top": (cx, cy + r), "bottom": (cx, cy - r), "left": (cx - r * 1.25, cy), "right": (cx + r * 1.25, cy), "cx": cx, "cy": cy}


def draw_arrow(ax, p1: tuple[float, float], p2: tuple[float, float], color: str = "#1F2937") -> None:
    """Рисует прямую стрелку перехода."""
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle="-|>", mutation_scale=12, linewidth=1.35, color=color, zorder=3))


def build_activity_diagram() -> None:
    """Строит обновлённую UML-диаграмму деятельности (День 7): запись с валидацией и обработкой VetCareError."""
    fig, ax = init_canvas(
        "UML Диаграмма деятельности (Activity Diagram) — Версия Дня 7",
        "Бизнес-процесс онлайн-записи с валидацией (validators.py), генерацией VetCareError и логированием",
        w=104,
        h=74,
    )

    # Свимлейны
    ax.add_patch(Rectangle((5, 3.5), 45, 62.5, facecolor="#FFFFFF", edgecolor="#CBD5E1", linewidth=1.4, zorder=1))
    ax.add_patch(Rectangle((50, 3.5), 49, 62.5, facecolor="#F8FAFC", edgecolor="#CBD5E1", linewidth=1.4, zorder=1))
    ax.add_patch(Rectangle((5, 62.0), 45, 4.0, facecolor="#E2E8F0", edgecolor="#CBD5E1", linewidth=1.4, zorder=2))
    ax.add_patch(Rectangle((50, 62.0), 49, 4.0, facecolor="#E2E8F0", edgecolor="#CBD5E1", linewidth=1.4, zorder=2))
    ax.text(27.5, 64.0, "Свимлейн: Владелец / CLI", ha="center", va="center", fontsize=9.2, fontweight="bold", color="#1E293B", zorder=3)
    ax.text(74.5, 64.0, "Свимлейн: Фасад VetCareApp, Валидаторы & Логгер", ha="center", va="center", fontsize=9.2, fontweight="bold", color="#1E293B", zorder=3)

    ax.add_patch(Circle((27.5, 59.5), 1.0, facecolor="#111827", edgecolor="#111827", zorder=5))

    a1 = draw_action(ax, 27.5, 54.5, 27, 3.6, "1. Отправить запрос на запись\n(питомец, врач, услуга, слот)")
    a2 = draw_action(ax, 74.5, 54.5, 32, 3.8, "2. Проверка типов, диапазонов и\nсетки слотов (validators.py, slots.py)")

    d1 = draw_decision(ax, 74.5, 47.0, 2.0)
    ax.text(68.2, 49.6, "Данные и права валидны?", ha="right", fontsize=8.0, fontweight="bold", color="#B45309")

    # Ветка ошибки Дня 7
    a_err1 = draw_action(ax, 87.2, 39.2, 21, 3.6, "2а. raise VetCareError\n(Validation / SlotConflict)", edge="#DC2626", fill="#FEF2F2")
    a_err2 = draw_action(ax, 87.2, 31.8, 21, 3.6, "2б. Записать ERROR в лог\n(application.log + Masking)", edge="#DC2626", fill="#FEF2F2")
    a_err3 = draw_action(ax, 27.5, 25.8, 28, 3.6, "2в. Показать безопасное user_message\nбез раскрытия технических деталей", edge="#DC2626", fill="#FEF2F2")

    ax.add_patch(Circle((27.5, 19.2), 1.3, facecolor="#FFFFFF", edgecolor="#DC2626", linewidth=1.6, zorder=5))
    ax.add_patch(Circle((27.5, 19.2), 0.72, facecolor="#DC2626", edgecolor="#DC2626", zorder=6))

    # Основная успешная ветка
    a3 = draw_action(ax, 61.5, 39.2, 21, 3.6, "3. Проверить занятость слота\nи принадлежность карты")
    a4 = draw_action(ax, 61.5, 31.8, 21, 3.6, "4. Создать запись (PENDING)\nи заблокировать слот")
    a5 = draw_action(ax, 61.5, 20.0, 24, 3.6, "5. Записать INFO в application.log\n(без паролей и токенов)", edge="#2E7D32", fill="#F0FDF4")
    a6 = draw_action(ax, 61.5, 11.5, 25, 3.6, "6. Освободить ресурсы в finally\n(close_logging() при завершении)")
    a7 = draw_action(ax, 27.5, 11.5, 27, 3.6, "7. Отобразить подтверждение\nзаявки владельцу", edge="#2E7D32", fill="#F0FDF4")

    ax.add_patch(Circle((27.5, 5.6), 1.35, facecolor="#FFFFFF", edgecolor="#111827", linewidth=1.6, zorder=5))
    ax.add_patch(Circle((27.5, 5.6), 0.78, facecolor="#111827", edgecolor="#111827", zorder=6))

    draw_arrow(ax, (27.5, 58.5), a1["top"])
    draw_arrow(ax, a1["right"], a2["left"])
    draw_arrow(ax, a2["bottom"], d1["top"])

    # Переходы ветки ошибки
    ax.plot([d1["right"][0], 87.2, 87.2], [d1["cy"], d1["cy"], a_err1["top"][1]], color="#DC2626", linewidth=1.35, zorder=3)
    draw_arrow(ax, (87.2, a_err1["top"][1] + 0.3), a_err1["top"], color="#DC2626")
    ax.text(87.2, 48.3, "[Ошибка / Конфликт]", ha="center", fontsize=7.6, color="#B91C1C", fontweight="bold")
    draw_arrow(ax, a_err1["bottom"], a_err2["top"], color="#DC2626")
    # Обход снизу под блоком 4 к 2в
    ax.plot([87.2, 87.2, 41.5], [a_err2["bottom"][1], 25.8, 25.8], color="#DC2626", linewidth=1.35, zorder=3)
    draw_arrow(ax, (42.5, 25.8), a_err3["right"], color="#DC2626")
    draw_arrow(ax, a_err3["bottom"], (27.5, 20.5), color="#DC2626")

    # Успешные переходы
    ax.plot([d1["left"][0], 61.5, 61.5], [d1["cy"], d1["cy"], a3["top"][1]], color="#15803D", linewidth=1.35, zorder=3)
    draw_arrow(ax, (61.5, a3["top"][1] + 0.3), a3["top"], color="#15803D")
    ax.text(63.2, 48.3, "[Корректно]", ha="center", fontsize=7.6, color="#15803D", fontweight="bold")
    draw_arrow(ax, a3["bottom"], a4["top"])
    draw_arrow(ax, a4["bottom"], a5["top"])
    draw_arrow(ax, a5["bottom"], a6["top"])
    draw_arrow(ax, a6["left"], a7["right"])
    draw_arrow(ax, a7["bottom"], (27.5, 6.95))

    save_canvas(fig, "activity.png")


def draw_state(ax, cx: float, cy: float, w: float, h: float, title: str, sub: str, color: str) -> dict:
    """Рисует состояние в State Machine."""
    box = FancyBboxPatch((cx - w / 2, cy - h / 2), w, h, boxstyle="round,pad=0.1,rounding_size=0.9", facecolor="#FFFFFF", edgecolor=color, linewidth=1.8, zorder=4)
    ax.add_patch(box)
    ax.text(cx, cy + 0.9, title, ha="center", va="center", fontsize=9.0, fontweight="bold", color=color, zorder=5)
    ax.text(cx, cy - 1.1, sub, ha="center", va="center", fontsize=8.0, color="#374151", zorder=5)
    return {"left": (cx - w / 2, cy), "right": (cx + w / 2, cy), "top": (cx, cy + h / 2), "bottom": (cx, cy - h / 2), "cx": cx, "cy": cy}


def build_state_machine_diagram() -> None:
    """Строит UML-диаграмму состояний объекта Appointment."""
    fig, ax = init_canvas(
        "UML Диаграмма состояний (State Machine Diagram)",
        "Жизненный цикл сущности «Appointment» (Запись на приём) в системе «VetCare»",
        w=100,
        h=62,
    )

    # Начальный узел
    ax.add_patch(Circle((5.5, 36.0), 1.15, facecolor="#111827", edgecolor="#111827", zorder=5))

    s_pend = draw_state(ax, 20.5, 36.0, 14.5, 6.2, "PENDING", "(Ожидает подтверждения)", "#D97706")
    s_conf = draw_state(ax, 44.5, 36.0, 15.0, 6.2, "CONFIRMED", "(Подтверждён)", "#1565C0")
    s_prog = draw_state(ax, 69.0, 36.0, 14.5, 6.2, "IN_PROGRESS", "(Идёт приём)", "#6A1B9A")
    s_comp = draw_state(ax, 90.0, 36.0, 13.5, 6.2, "COMPLETED", "(Завершён)", "#2E7D32")

    s_canc = draw_state(ax, 32.5, 14.5, 15.0, 6.2, "CANCELLED", "(Отменён)", "#DC2626")
    s_nosh = draw_state(ax, 62.5, 14.5, 15.0, 6.2, "NO_SHOW", "(Неявка клиента)", "#475569")

    # Конечные узлы
    for fx, fy in ((90.0, 23.0), (32.5, 5.5), (62.5, 5.5)):
        ax.add_patch(Circle((fx, fy), 1.35, facecolor="#FFFFFF", edgecolor="#111827", linewidth=1.6, zorder=5))
        ax.add_patch(Circle((fx, fy), 0.78, facecolor="#111827", edgecolor="#111827", zorder=6))

    # Основные прямые переходы
    draw_arrow(ax, (6.65, 36.0), s_pend["left"])
    ax.text(10.2, 37.8, "bookSlot()\n[slot_free]", ha="center", fontsize=7.6, color="#1F2937")

    draw_arrow(ax, s_pend["right"], s_conf["left"])
    ax.text(32.5, 38.0, "confirmByAdmin()", ha="center", fontsize=7.8, color="#1565C0")

    draw_arrow(ax, s_conf["right"], s_prog["left"])
    ax.text(56.7, 38.0, "startVisit()\n[patient_arrived]", ha="center", fontsize=7.6, color="#6A1B9A")

    draw_arrow(ax, s_prog["right"], s_comp["left"])
    ax.text(79.8, 38.0, "finishVisit()\n[protocol_saved]", ha="center", fontsize=7.6, color="#2E7D32")

    # Петля переноса записи на CONFIRMED
    loop = FancyArrowPatch(
        (s_conf["cx"] - 3.5, s_conf["top"][1]),
        (s_conf["cx"] + 3.5, s_conf["top"][1]),
        connectionstyle="arc3,rad=-0.7",
        arrowstyle="-|>",
        mutation_scale=12,
        linewidth=1.4,
        color="#0277BD",
        zorder=3,
    )
    ax.add_patch(loop)
    ax.text(s_conf["cx"], 45.8, "reschedule(new_dt) [new_slot_free]", ha="center", fontsize=8.0, color="#0277BD", fontweight="bold")

    # Альтернативные переходы в CANCELLED и NO_SHOW
    draw_arrow(ax, (s_pend["cx"] + 2.0, s_pend["bottom"][1]), (s_canc["cx"] - 3.0, s_canc["top"][1]), color="#DC2626")
    ax.text(22.5, 25.0, "cancel()", ha="center", fontsize=7.8, color="#DC2626")

    draw_arrow(ax, (s_conf["cx"] - 2.0, s_conf["bottom"][1]), (s_canc["cx"] + 3.0, s_canc["top"][1]), color="#DC2626")
    ax.text(43.2, 25.0, "cancel()\n[before_visit]", ha="center", fontsize=7.6, color="#DC2626")

    draw_arrow(ax, (s_conf["cx"] + 3.5, s_conf["bottom"][1]), (s_nosh["cx"] - 2.5, s_nosh["top"][1]), color="#475569")
    ax.text(56.8, 25.0, "markNoShow()\n[timeout]", ha="center", fontsize=7.6, color="#475569")

    # Выходы к конечным узлам
    draw_arrow(ax, s_comp["bottom"], (90.0, 24.35))
    draw_arrow(ax, s_canc["bottom"], (32.5, 6.85))
    draw_arrow(ax, s_nosh["bottom"], (62.5, 6.85))

    save_canvas(fig, "state-machine.png")


def draw_comm_obj(ax, cx: float, cy: float, w: float, h: float, name: str, role: str, color: str) -> dict:
    """Рисует объект на диаграмме кооперации."""
    ax.add_patch(Rectangle((cx - w / 2, cy - h / 2), w, h, facecolor="#FFFFFF", edgecolor=color, linewidth=1.7, zorder=4))
    ax.add_patch(Rectangle((cx - w / 2, cy + h / 2 - 2.6), w, 2.6, facecolor=color, edgecolor=color, linewidth=1.2, zorder=5))
    ax.text(cx, cy + h / 2 - 1.3, name, ha="center", va="center", fontsize=9.0, fontweight="bold", color="#FFFFFF", zorder=6)
    ax.text(cx, cy - 1.2, role, ha="center", va="center", fontsize=8.0, color="#374151", zorder=6)
    return {"left": (cx - w / 2, cy), "right": (cx + w / 2, cy), "top": (cx, cy + h / 2), "bottom": (cx, cy - h / 2), "cx": cx, "cy": cy}


def build_communication_diagram() -> None:
    """Строит обновлённую UML-диаграмму кооперации (День 7): обработка и логирование исключений."""
    fig, ax = init_canvas(
        "UML Диаграмма кооперации (Communication Diagram) — Версия Дня 7",
        "Взаимодействие CLI, Фасада, Валидаторов, Сервисов и Логгера при возникновении исключений",
        w=104,
        h=64,
    )

    o_cli = draw_comm_obj(ax, 11.0, 32.0, 16.5, 7.5, ":CLIEntryPoint", "(main.py / _execute_cli_action)", "#0277BD")
    o_app = draw_comm_obj(ax, 40.0, 46.0, 20.0, 7.5, ":VetCareApp", "(Facade & Auth RBAC)", "#C62828")
    o_sched = draw_comm_obj(ax, 81.0, 46.0, 20.5, 7.5, ":ScheduleService", "(Slots & Validators)", "#1565C0")
    o_emkp = draw_comm_obj(ax, 81.0, 14.0, 20.5, 7.5, ":EmkpService", "(ЭМКП & Вакцинация)", "#2E7D32")
    o_log = draw_comm_obj(ax, 40.0, 14.0, 20.0, 7.5, ":Logger & MaskFilter", "(application.log)", "#0F766E")

    ax.plot([o_cli["right"][0], o_app["left"][0]], [o_cli["cy"] + 1.2, o_app["cy"]], color="#334155", linewidth=1.6, zorder=2)
    ax.plot([o_app["right"][0], o_sched["left"][0]], [o_app["cy"], o_sched["cy"]], color="#334155", linewidth=1.6, zorder=2)
    ax.plot([o_sched["cx"], o_emkp["cx"]], [o_sched["bottom"][1], o_emkp["top"][1]], color="#334155", linewidth=1.6, zorder=2)
    ax.plot([o_app["cx"], o_log["cx"]], [o_app["bottom"][1], o_log["top"][1]], color="#0F766E", linewidth=1.6, zorder=2)
    ax.plot([o_cli["cx"], o_cli["cx"], o_log["left"][0]], [o_cli["bottom"][1], o_log["cy"], o_log["cy"]], color="#DC2626", linewidth=1.4, zorder=2)

    lbl_bg = {"boxstyle": "round,pad=0.18", "facecolor": "white", "edgecolor": "none", "alpha": 0.92}

    ax.text(22.0, 43.0, "1: book_appointment / add_pet ↗", ha="center", fontsize=7.8, color="#0277BD", fontweight="bold", bbox=lbl_bg)
    ax.text(60.5, 48.5, "2: validate & book_slot() →", ha="center", fontsize=7.8, color="#1565C0", fontweight="bold", bbox=lbl_bg)
    ax.text(60.5, 43.2, "← 2.1: raise ValidationError / SlotConflictError", ha="center", fontsize=7.8, color="#DC2626", fontweight="bold", bbox=lbl_bg)
    ax.text(82.5, 30.0, "3: get_pet(pet_id) ↓\n← 3.1: raise NotFoundError", ha="left", fontsize=7.8, color="#2E7D32", fontweight="bold", bbox=lbl_bg)
    ax.text(41.5, 30.0, "4: logger.error(err.message) ↓\n4.1: sanitize_log_text() ↓\n5: close_logging() [finally] ↓", ha="left", fontsize=7.6, color="#0F766E", fontweight="bold", bbox=lbl_bg)
    ax.text(20.0, 11.4, "← 6: вернуть безопасное err.user_message", ha="center", fontsize=7.6, color="#DC2626", fontweight="bold", bbox=lbl_bg)

    save_canvas(fig, "communication.png")


if __name__ == "__main__":
    build_activity_diagram()
    build_state_machine_diagram()
    build_communication_diagram()
