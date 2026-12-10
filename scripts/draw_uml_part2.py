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
    """Строит UML-диаграмму деятельности: Онлайн-запись на приём."""
    fig, ax = init_canvas(
        "UML Диаграмма деятельности (Activity Diagram)",
        "Бизнес-процесс: Онлайн-запись питомца на приём с проверкой свободных слотов",
        w=100,
        h=74,
    )

    # Свимлейны
    ax.add_patch(Rectangle((6, 3.5), 44, 62.5, facecolor="#FFFFFF", edgecolor="#CBD5E1", linewidth=1.4, zorder=1))
    ax.add_patch(Rectangle((50, 3.5), 44, 62.5, facecolor="#F8FAFC", edgecolor="#CBD5E1", linewidth=1.4, zorder=1))
    ax.add_patch(Rectangle((6, 62.0), 44, 4.0, facecolor="#E2E8F0", edgecolor="#CBD5E1", linewidth=1.4, zorder=2))
    ax.add_patch(Rectangle((50, 62.0), 44, 4.0, facecolor="#E2E8F0", edgecolor="#CBD5E1", linewidth=1.4, zorder=2))
    ax.text(28, 64.0, "Свимлейн: Владелец питомца", ha="center", va="center", fontsize=9.2, fontweight="bold", color="#1E293B", zorder=3)
    ax.text(72, 64.0, "Свимлейн: Система VetCare (Валидаторы и БД)", ha="center", va="center", fontsize=9.2, fontweight="bold", color="#1E293B", zorder=3)

    # Начальный узел
    ax.add_patch(Circle((28, 59.5), 1.0, facecolor="#111827", edgecolor="#111827", zorder=5))

    a1 = draw_action(ax, 28, 54.5, 25, 3.6, "1. Открыть форму онлайн-записи")
    a2 = draw_action(ax, 28, 48.0, 25, 3.8, "2. Выбрать питомца, услугу,\nврача и дату визита")
    a3 = draw_action(ax, 72, 48.0, 26, 3.8, "3. Получить график врача\nи исключить занятые слоты")

    d1 = draw_decision(ax, 72, 41.0, 2.0)
    ax.text(77.5, 42.3, "Есть свободные окна?", ha="left", fontsize=8.0, fontweight="bold", color="#B45309")

    a3_alt = draw_action(ax, 28, 41.0, 24, 3.6, "3а. Вывести сообщение\n«Свободного времени нет»", edge="#D97706", fill="#FFFBEB")
    a4 = draw_action(ax, 72, 34.0, 26, 3.6, "4. Отобразить свободные слоты")
    a5 = draw_action(ax, 28, 34.0, 25, 3.6, "5. Выбрать удобное время\nи указать комментарий")
    a6 = draw_action(ax, 28, 27.5, 25, 3.6, "6. Нажать «Подтвердить запись»")
    a7 = draw_action(ax, 72, 27.5, 26, 3.6, "7. Проверить слот в транзакции БД")

    d2 = draw_decision(ax, 72, 20.5, 2.0)
    ax.text(77.5, 21.8, "Слот свободен?", ha="left", fontsize=8.0, fontweight="bold", color="#B45309")

    a7_alt = draw_action(ax, 40, 20.5, 23, 3.6, "7а. Отклонить дубль и\nобновить список слотов", edge="#DC2626", fill="#FEF2F2")

    a8 = draw_action(ax, 72, 13.5, 26, 3.6, "8. Создать запись (PENDING)\nи заблокировать слот в БД", edge="#2E7D32", fill="#F0FDF4")
    a9 = draw_action(ax, 28, 13.5, 25, 3.6, "9. Отобразить заявку\nв разделе «Мои записи»", edge="#2E7D32", fill="#F0FDF4")
    a10 = draw_action(ax, 28, 7.2, 25, 3.4, "10. Обновить расписание\nрегистратуры и врача", edge="#2E7D32", fill="#F0FDF4")

    # Конечный узел
    ax.add_patch(Circle((62, 7.2), 1.35, facecolor="#FFFFFF", edgecolor="#111827", linewidth=1.6, zorder=5))
    ax.add_patch(Circle((62, 7.2), 0.78, facecolor="#111827", edgecolor="#111827", zorder=6))

    # Переходы
    draw_arrow(ax, (28, 58.5), a1["top"])
    draw_arrow(ax, a1["bottom"], a2["top"])
    draw_arrow(ax, a2["right"], a3["left"])
    draw_arrow(ax, a3["bottom"], d1["top"])

    # Ветвление 1
    draw_arrow(ax, d1["left"], a3_alt["right"], color="#D97706")
    ax.text(53.0, 42.1, "[Нет окон]", ha="center", fontsize=7.8, color="#B45309", fontweight="bold")
    # Возврат от 3а к шагу 2
    ax.plot([a3_alt["left"][0], 11.5, 11.5], [a3_alt["cy"], a3_alt["cy"], a2["cy"]], color="#D97706", linewidth=1.35, zorder=3)
    draw_arrow(ax, (11.5, a2["cy"]), a2["left"], color="#D97706")

    draw_arrow(ax, d1["bottom"], a4["top"], color="#2E7D32")
    ax.text(76.2, 37.6, "[Есть окна]", ha="center", fontsize=7.8, color="#15803D", fontweight="bold")
    draw_arrow(ax, a4["left"], a5["right"])
    draw_arrow(ax, a5["bottom"], a6["top"])
    draw_arrow(ax, a6["right"], a7["left"])
    draw_arrow(ax, a7["bottom"], d2["top"])

    # Ветвление 2
    draw_arrow(ax, d2["left"], a7_alt["right"], color="#DC2626")
    ax.text(60.5, 21.6, "[Слот занят]", ha="center", fontsize=7.8, color="#B91C1C", fontweight="bold")
    # Возврат от 7а к шагу 5 (выбор другого слота)
    ax.plot([a7_alt["left"][0], 10.0, 10.0], [a7_alt["cy"], a7_alt["cy"], a5["cy"]], color="#DC2626", linewidth=1.35, zorder=3)
    draw_arrow(ax, (10.0, a5["cy"]), a5["left"], color="#DC2626")

    draw_arrow(ax, d2["bottom"], a8["top"], color="#2E7D32")
    ax.text(76.5, 17.1, "[Свободен]", ha="center", fontsize=7.8, color="#15803D", fontweight="bold")
    draw_arrow(ax, a8["left"], a9["right"])
    draw_arrow(ax, a9["bottom"], a10["top"])
    draw_arrow(ax, a10["right"], (60.6, 7.2))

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
    """Строит UML-диаграмму кооперации для сценария онлайн-бронирования слота."""
    fig, ax = init_canvas(
        "UML Диаграмма кооперации (Communication Diagram)",
        "Сценарий: Онлайн-запись на приём, проверка пересечений слота и сохранение в БД",
        w=100,
        h=62,
    )

    o_browser = draw_comm_obj(ax, 10.5, 30.0, 16.5, 7.5, ":OwnerBrowser", "(Клиент / Форма записи)", "#0277BD")
    o_router = draw_comm_obj(ax, 38.0, 44.5, 18.5, 7.5, ":AppointmentRouter", "(FastAPI & RBAC)", "#C62828")
    o_service = draw_comm_obj(ax, 81.0, 44.5, 19.0, 7.5, ":ScheduleService", "(Бизнес-логика слотов)", "#1565C0")
    o_repo = draw_comm_obj(ax, 81.0, 15.5, 19.0, 7.5, ":AppointmentRepo", "(SQLAlchemy ORM)", "#6A1B9A")
    o_db = draw_comm_obj(ax, 38.0, 15.5, 18.5, 7.5, ":SQLiteDatabase", "(vetcare.db / ACID)", "#1E293B")

    # Линии связей (links)
    ax.plot([o_browser["right"][0], o_router["left"][0]], [o_browser["cy"] + 1.2, o_router["cy"]], color="#334155", linewidth=1.6, zorder=2)
    ax.plot([o_router["right"][0], o_service["left"][0]], [o_router["cy"], o_service["cy"]], color="#334155", linewidth=1.6, zorder=2)
    ax.plot([o_service["cx"], o_repo["cx"]], [o_service["bottom"][1], o_repo["top"][1]], color="#334155", linewidth=1.6, zorder=2)
    ax.plot([o_repo["left"][0], o_db["right"][0]], [o_repo["cy"], o_db["cy"]], color="#334155", linewidth=1.6, zorder=2)

    lbl_bg = {"boxstyle": "round,pad=0.18", "facecolor": "white", "edgecolor": "none", "alpha": 0.92}

    # Сообщения между Browser и Router
    ax.text(19.5, 42.2, "1: POST /appointments\n(petId, vetId, slot) ↗", ha="center", fontsize=7.8, color="#0277BD", fontweight="bold", bbox=lbl_bg)
    ax.text(28.5, 33.8, "↙ 8: 303 Redirect\n/my-appointments", ha="center", fontsize=7.8, color="#15803D", fontweight="bold", bbox=lbl_bg)

    # Сообщения между Router и Service
    ax.text(59.4, 47.4, "2: bookSlot(user, petId, vetId, slot) →", ha="center", fontsize=7.8, color="#1565C0", fontweight="bold", bbox=lbl_bg)
    ax.text(59.4, 41.3, "← 7: return AppointmentDTO (PENDING)", ha="center", fontsize=7.8, color="#15803D", fontweight="bold", bbox=lbl_bg)

    # Сообщения между Service и Repo
    ax.text(82.8, 31.8, "3: checkSlotOverlap(vetId, slot) ↓\n5: createAppointment(dto) ↓", ha="left", fontsize=7.8, color="#6A1B9A", fontweight="bold", bbox=lbl_bg)
    ax.text(79.2, 26.8, "↑ 6: AppointmentEntity", ha="right", fontsize=7.8, color="#15803D", fontweight="bold", bbox=lbl_bg)

    # Сообщения между Repo и SQLiteDB
    ax.text(59.4, 19.6, "← 3.1: SELECT COUNT(*) FROM appointments\n← 5.1: INSERT INTO appointments", ha="center", fontsize=7.6, color="#1E293B", fontweight="bold", bbox=lbl_bg)
    ax.text(59.4, 12.0, "4: count == 0 (слот свободен) →", ha="center", fontsize=7.6, color="#15803D", fontweight="bold", bbox=lbl_bg)

    save_canvas(fig, "communication.png")


if __name__ == "__main__":
    build_activity_diagram()
    build_state_machine_diagram()
    build_communication_diagram()
