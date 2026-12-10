"""Генератор UML-диаграмм: Классы, Компоненты и Развертывание для системы VetCare."""

from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle


OUT_DIR = Path(__file__).resolve().parent.parent / "docs" / "diagrams"


def init_canvas(title: str, subtitle: str, w: float = 100, h: float = 68):
    """Создаёт полотно с единым стилем заголовка."""
    fig, ax = plt.subplots(figsize=(16, 10.2), dpi=180)
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.axis("off")
    fig.patch.set_facecolor("#FFFFFF")
    ax.text(w / 2, h - 2.6, title, ha="center", va="center", fontsize=15.5, fontweight="bold", color="#111827")
    ax.text(w / 2, h - 5.2, subtitle, ha="center", va="center", fontsize=10.5, color="#4B5563")
    return fig, ax


def save_canvas(fig, filename: str) -> None:
    """Сохраняет диаграмму в docs/diagrams/."""
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUT_DIR / filename
    plt.tight_layout(pad=0.3)
    plt.savefig(path, dpi=180, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    print(f"Saved: {path}")


def draw_class_box(
    ax,
    x: float,
    y: float,
    w: float,
    stereotype: str,
    name: str,
    attrs: list[str],
    methods: list[str],
    header_color: str = "#1565C0",
) -> dict:
    """Рисует UML-класс с шапкой, секцией атрибутов и секцией методов. (x, y) — левый верхний угол."""
    header_h = 4.6
    attr_h = max(3.0, len(attrs) * 1.55 + 1.1)
    meth_h = max(2.8, len(methods) * 1.55 + 1.1)
    total_h = header_h + attr_h + meth_h

    # Внешняя рамка
    outer = Rectangle((x, y - total_h), w, total_h, facecolor="#FFFFFF", edgecolor=header_color, linewidth=1.6, zorder=3)
    ax.add_patch(outer)
    # Шапка
    hdr = Rectangle((x, y - header_h), w, header_h, facecolor=header_color, edgecolor=header_color, linewidth=1.2, zorder=4)
    ax.add_patch(hdr)
    ax.text(x + w / 2, y - 1.35, stereotype, ha="center", va="center", fontsize=7.8, color="#E3F2FD", zorder=5)
    ax.text(x + w / 2, y - 3.25, name, ha="center", va="center", fontsize=10.2, fontweight="bold", color="#FFFFFF", zorder=5)

    # Разделитель между атрибутами и методами
    sep_y = y - header_h - attr_h
    ax.plot([x, x + w], [sep_y, sep_y], color=header_color, linewidth=1.2, zorder=4)

    for idx, line in enumerate(attrs):
        ax.text(
            x + 0.7,
            y - header_h - 1.15 - idx * 1.55,
            line,
            ha="left",
            va="center",
            fontsize=8.0,
            family="monospace",
            color="#1F2937",
            zorder=5,
        )
    for idx, line in enumerate(methods):
        ax.text(
            x + 0.7,
            sep_y - 1.15 - idx * 1.55,
            line,
            ha="left",
            va="center",
            fontsize=8.0,
            family="monospace",
            color="#0F4C81",
            zorder=5,
        )

    return {
        "x": x,
        "y": y,
        "w": w,
        "h": total_h,
        "top": (x + w / 2, y),
        "bottom": (x + w / 2, y - total_h),
        "left": (x, y - total_h / 2),
        "right": (x + w, y - total_h / 2),
    }


def draw_diamond(ax, tip: tuple[float, float], direction: str, filled: bool, color: str = "#1F2937") -> None:
    """Рисует ромб композиции/агрегации у края класса."""
    dx, dy = 1.2, 0.75
    tx, ty = tip
    if direction == "right":
        pts = [(tx, ty), (tx + dx, ty + dy), (tx + 2 * dx, ty), (tx + dx, ty - dy)]
    elif direction == "left":
        pts = [(tx, ty), (tx - dx, ty + dy), (tx - 2 * dx, ty), (tx - dx, ty - dy)]
    elif direction == "down":
        pts = [(tx, ty), (tx - dy, ty - dx), (tx, ty - 2 * dx), (tx + dy, ty - dx)]
    else:  # up
        pts = [(tx, ty), (tx - dy, ty + dx), (tx, ty + 2 * dx), (tx + dy, ty + dx)]
    poly = Polygon(pts, closed=True, facecolor=(color if filled else "#FFFFFF"), edgecolor=color, linewidth=1.3, zorder=6)
    ax.add_patch(poly)


def build_class_diagram() -> None:
    """Строит обновлённую UML-диаграмму классов системы VetCare с иерархией исключений."""
    fig, ax = plt.subplots(figsize=(16, 13.5), dpi=180)
    ax.set_xlim(0, 104)
    ax.set_ylim(-29, 70)
    ax.axis("off")
    fig.patch.set_facecolor("#FFFFFF")
    ax.text(52, 67.4, "UML Диаграмма классов (Class Diagram) — Версия Дня 7", ha="center", va="center", fontsize=15.5, fontweight="bold", color="#111827")
    ax.text(52, 64.8, "Доменные сущности, сервисы, валидаторы и иерархия исключений VetCareError", ha="center", va="center", fontsize=10.5, color="#4B5563")

    c_user = draw_class_box(
        ax,
        3.0,
        61.0,
        24.0,
        "«entity»",
        "User",
        [
            "- id: int",
            "- fullName: str",
            "- email: str",
            "- phone: str",
            "- passwordHash: str",
            "- role: UserRole",
        ],
        [
            "+ authenticate(pwd): bool",
            "+ updateProfile(data): void",
            "+ hasRole(role): bool",
        ],
        "#1565C0",
    )

    c_pet = draw_class_box(
        ax,
        35.0,
        61.0,
        26.0,
        "«entity»",
        "Pet",
        [
            "- id: int",
            "- ownerId: int",
            "- name: str",
            "- species: str",
            "- breed: str",
            "- birthDate: date",
            "- weightKg: float",
            "- allergies: str",
        ],
        [
            "+ calculateAge(): str",
            "+ updateWeight(kg): void",
            "+ getHistory(): List[Visit]",
        ],
        "#0277BD",
    )

    c_service = draw_class_box(
        ax,
        70.0,
        61.0,
        25.0,
        "«entity»",
        "Service",
        [
            "- id: int",
            "- title: str",
            "- price: Decimal",
            "- durationMin: int",
            "- isActive: bool",
        ],
        [
            "+ getPrice(): Decimal",
            "+ getDuration(): int",
        ],
        "#455A64",
    )

    c_appt = draw_class_box(
        ax,
        35.0,
        31.5,
        26.0,
        "«entity»",
        "Appointment",
        [
            "- id: int",
            "- petId: int",
            "- vetId: int",
            "- serviceId: int",
            "- scheduledAt: datetime",
            "- status: ApptStatus",
        ],
        [
            "+ confirm(): void",
            "+ reschedule(dt): void",
            "+ cancel(reason): void",
            "+ complete(): void",
        ],
        "#C62828",
    )

    c_med = draw_class_box(
        ax,
        3.0,
        29.5,
        25.0,
        "«entity»",
        "MedicalRecord",
        [
            "- id: int",
            "- appointmentId: int",
            "- complaints: str",
            "- diagnosis: str",
            "- prescriptions: str",
            "- createdAt: datetime",
        ],
        [
            "+ addPrescription(item): void",
            "+ getSummary(): str",
        ],
        "#2E7D32",
    )

    c_vac = draw_class_box(
        ax,
        70.0,
        40.0,
        25.0,
        "«entity»",
        "Vaccination",
        [
            "- id: int",
            "- petId: int",
            "- vetId: int",
            "- vaccineName: str",
            "- batchSeries: str",
            "- administeredAt: date",
            "- nextDueDate: date",
        ],
        [
            "+ calcNextDue(days): date",
            "+ isOverdue(today): bool",
        ],
        "#00838F",
    )

    c_sched = draw_class_box(
        ax,
        70.0,
        17.5,
        25.0,
        "«service»",
        "ScheduleService",
        [
            "- slotMinutes: int = 30",
            "- workStartHour: int = 9",
            "- workEndHour: int = 20",
        ],
        [
            "+ getFreeSlots(vetId, dt): List",
            "+ checkOverlap(vetId, dt): bool",
            "+ bookSlot(dto): Appointment",
        ],
        "#6A1B9A",
    )

    # Связь User (1) *---- (0..*) Pet (композиция)
    y_up = 53.0
    ax.plot([c_user["x"] + c_user["w"] + 2.4, c_pet["x"]], [y_up, y_up], color="#1F2937", linewidth=1.4, zorder=2)
    draw_diamond(ax, (c_user["x"] + c_user["w"], y_up), "right", filled=True)
    ax.text(c_user["x"] + c_user["w"] + 2.8, y_up + 1.2, "1", fontsize=8.5, fontweight="bold")
    ax.text(c_pet["x"] - 2.6, y_up + 1.2, "0..*", fontsize=8.5, fontweight="bold")
    ax.text((c_user["x"] + c_user["w"] + c_pet["x"]) / 2, y_up - 1.4, "владеет", ha="center", fontsize=8.2, style="italic", color="#374151")

    # Связь Pet (1) ---- (0..*) Appointment
    x_pa = 48.0
    ax.plot([x_pa, x_pa], [c_pet["y"] - c_pet["h"], c_appt["y"]], color="#1F2937", linewidth=1.4, zorder=2)
    ax.text(x_pa + 0.8, c_pet["y"] - c_pet["h"] - 1.4, "1", fontsize=8.5, fontweight="bold")
    ax.text(x_pa + 0.8, c_appt["y"] + 0.8, "0..*", fontsize=8.5, fontweight="bold")
    ax.text(x_pa - 4.5, (c_pet["y"] - c_pet["h"] + c_appt["y"]) / 2, "записан на", fontsize=8.2, style="italic", color="#374151")

    # Связь User [ветврач] (1) ---- (0..*) Appointment
    ax.plot([18.0, 18.0, 35.0], [c_user["y"] - c_user["h"], 36.0, 27.0], color="#1565C0", linewidth=1.3, zorder=2)
    ax.text(18.7, c_user["y"] - c_user["h"] - 1.5, "1 (врач)", fontsize=8.2, fontweight="bold", color="#1565C0")
    ax.text(31.2, 29.8, "0..*", fontsize=8.5, fontweight="bold", color="#1565C0")

    # Связь Service (1) ---- (0..*) Appointment
    ax.plot([c_service["x"] + 6.0, c_service["x"] + 6.0, c_appt["x"] + c_appt["w"]], [c_service["y"] - c_service["h"], 42.5, 29.0], color="#455A64", linewidth=1.3, zorder=2)
    ax.text(c_service["x"] + 6.7, c_service["y"] - c_service["h"] - 1.4, "1", fontsize=8.5, fontweight="bold")
    ax.text(c_appt["x"] + c_appt["w"] + 0.7, 30.0, "0..*", fontsize=8.5, fontweight="bold")

    # Связь Appointment (1) *---- (0..1) MedicalRecord (композиция)
    y_am = 21.0
    ax.plot([c_appt["x"] - 2.4, c_med["x"] + c_med["w"]], [y_am, y_am], color="#2E7D32", linewidth=1.4, zorder=2)
    draw_diamond(ax, (c_appt["x"], y_am), "left", filled=True, color="#2E7D32")
    ax.text(c_appt["x"] - 3.6, y_am + 1.2, "1", fontsize=8.5, fontweight="bold", color="#2E7D32")
    ax.text(c_med["x"] + c_med["w"] + 0.8, y_am + 1.2, "0..1", fontsize=8.5, fontweight="bold", color="#2E7D32")
    ax.text((c_appt["x"] + c_med["x"] + c_med["w"]) / 2, y_am - 1.5, "фиксирует", ha="center", fontsize=8.2, style="italic", color="#2E7D32")

    # Связь Pet (1) *---- (0..*) Vaccination (композиция по верху между Pet и Vaccination)
    ax.plot([c_pet["x"] + c_pet["w"] + 2.4, 65.5, 65.5, c_vac["x"]], [46.0, 46.0, 35.5, 35.5], color="#00838F", linewidth=1.4, zorder=2)
    draw_diamond(ax, (c_pet["x"] + c_pet["w"], 46.0), "right", filled=True, color="#00838F")
    ax.text(c_pet["x"] + c_pet["w"] + 2.8, 47.2, "1", fontsize=8.5, fontweight="bold", color="#00838F")
    ax.text(c_vac["x"] - 2.6, 36.7, "0..*", fontsize=8.5, fontweight="bold", color="#00838F")

    # Зависимость ScheduleService ..> Appointment
    arr = FancyArrowPatch(
        (c_sched["x"], 13.0),
        (c_appt["x"] + c_appt["w"], 16.0),
        arrowstyle="-|>",
        mutation_scale=13,
        linestyle=(0, (5, 4)),
        linewidth=1.4,
        color="#6A1B9A",
        zorder=3,
    )
    ax.add_patch(arr)
    ax.text(65.5, 16.0, "«manages»", fontsize=8.2, style="italic", color="#6A1B9A", ha="center")

    # Блок иерархии исключений внизу (День 7)
    exc_box = FancyBboxPatch(
        (2.5, -27.5),
        99.0,
        28.5,
        boxstyle="round,pad=0.2,rounding_size=0.6",
        facecolor="#FFF5F5",
        edgecolor="#DC2626",
        linewidth=1.5,
        zorder=1,
    )
    ax.add_patch(exc_box)
    ax.text(
        4.2,
        -0.8,
        "Иерархия пользовательских классов исключений (src/vetcare/domain/exceptions.py — День 7)",
        ha="left",
        va="center",
        fontsize=9.5,
        fontweight="bold",
        color="#991B1B",
        zorder=2,
    )

    # Корень VetCareError
    root_x, root_y, root_w, root_h = 34.0, -3.2, 36.0, 7.6
    ax.add_patch(Rectangle((root_x, root_y - root_h), root_w, root_h, facecolor="#FFFFFF", edgecolor="#991B1B", linewidth=1.6, zorder=3))
    ax.add_patch(Rectangle((root_x, root_y - 2.6), root_w, 2.6, facecolor="#991B1B", edgecolor="#991B1B", zorder=4))
    ax.text(root_x + root_w / 2, root_y - 1.3, "«exception» VetCareError(Exception)", ha="center", va="center", fontsize=8.8, fontweight="bold", color="#FFFFFF", zorder=5)
    ax.text(root_x + 0.8, root_y - 4.0, "+ error_code: str  |  + message: str (в лог)", ha="left", va="center", fontsize=7.6, family="monospace", color="#1F2937", zorder=5)
    ax.text(root_x + 0.8, root_y - 5.9, "+ user_message: str (безопасно)  |  + details: dict", ha="left", va="center", fontsize=7.6, family="monospace", color="#15803D", zorder=5)

    # Шина наследования 1-го уровня
    bus_y = -13.0
    ax.plot([52.0, 52.0], [root_y - root_h, bus_y], color="#991B1B", linewidth=1.4, zorder=2)
    ax.plot([10.5, 93.0], [bus_y, bus_y], color="#991B1B", linewidth=1.4, zorder=2)

    lvl1 = [
        (10.5, "ValidationError", "VALIDATION_ERROR", "#B91C1C"),
        (26.5, "AuthenticationError", "AUTHENTICATION_ERROR", "#B91C1C"),
        (43.5, "PermissionDeniedError", "PERMISSION_DENIED", "#B91C1C"),
        (60.0, "NotFoundError", "NOT_FOUND", "#B91C1C"),
        (75.5, "StorageError", "STORAGE_ERROR", "#B91C1C"),
        (93.0, "BusinessRuleError", "BUSINESS_RULE", "#9A3412"),
    ]
    for cx, cname, code, col in lvl1:
        ax.plot([cx, cx], [bus_y, -15.0], color=col, linewidth=1.3, zorder=2)
        bw = 14.2
        ax.add_patch(Rectangle((cx - bw / 2, -19.2), bw, 4.2, facecolor="#FFFFFF", edgecolor=col, linewidth=1.3, zorder=3))
        ax.add_patch(Rectangle((cx - bw / 2, -16.9), bw, 1.9, facecolor=col, edgecolor=col, zorder=4))
        ax.text(cx, -15.95, cname, ha="center", va="center", fontsize=7.3, fontweight="bold", color="#FFFFFF", zorder=5)
        ax.text(cx, -18.05, code, ha="center", va="center", fontsize=6.5, family="monospace", color="#374151", zorder=5)

    # 2-й уровень под BusinessRuleError
    ax.plot([93.0, 93.0], [-19.2, -21.0], color="#C2410C", linewidth=1.3, zorder=2)
    ax.plot([61.5, 93.0], [-21.0, -21.0], color="#C2410C", linewidth=1.3, zorder=2)
    lvl2 = [
        (61.5, "DuplicateError", "DUPLICATE_CONFLICT"),
        (77.2, "SlotConflictError", "SLOT_CONFLICT"),
        (93.0, "InvalidStatusTransitionError", "INVALID_STATUS"),
    ]
    for cx, cname, code in lvl2:
        ax.plot([cx, cx], [-21.0, -22.2], color="#C2410C", linewidth=1.2, zorder=2)
        bw = 14.6
        ax.add_patch(Rectangle((cx - bw / 2, -26.2), bw, 4.0, facecolor="#FFF7ED", edgecolor="#C2410C", linewidth=1.2, zorder=3))
        ax.add_patch(Rectangle((cx - bw / 2, -24.1), bw, 1.9, facecolor="#EA580C", edgecolor="#C2410C", zorder=4))
        ax.text(cx, -23.15, cname, ha="center", va="center", fontsize=6.6, fontweight="bold", color="#FFFFFF", zorder=5)
        ax.text(cx, -25.15, code, ha="center", va="center", fontsize=6.3, family="monospace", color="#7C2D12", zorder=5)

    # Связь от VetCare сущностей к исключениям
    arr_exc = FancyArrowPatch((48.0, 10.5), (52.0, -3.0), arrowstyle="-|>", mutation_scale=13, linestyle=(0, (5, 4)), linewidth=1.4, color="#991B1B", zorder=3)
    ax.add_patch(arr_exc)
    ax.text(53.0, 4.0, "«throws & handles»", fontsize=8.0, style="italic", color="#991B1B")

    save_canvas(fig, "class.png")


def draw_component_box(ax, cx: float, cy: float, w: float, h: float, stereotype: str, title: str, subtitle: str, color: str) -> dict:
    """Рисует UML-компонент с пиктограммой в правом верхнем углу."""
    x, y = cx - w / 2, cy - h / 2
    box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.1,rounding_size=0.35", facecolor="#FFFFFF", edgecolor=color, linewidth=1.8, zorder=3)
    ax.add_patch(box)

    # UML-значок компонента
    ix, iy = x + w - 2.6, y + h - 2.2
    ax.add_patch(Rectangle((ix, iy), 1.8, 1.5, facecolor="#FFFFFF", edgecolor=color, linewidth=1.1, zorder=4))
    ax.add_patch(Rectangle((ix - 0.45, iy + 0.9), 0.9, 0.35, facecolor="#FFFFFF", edgecolor=color, linewidth=1.0, zorder=5))
    ax.add_patch(Rectangle((ix - 0.45, iy + 0.25), 0.9, 0.35, facecolor="#FFFFFF", edgecolor=color, linewidth=1.0, zorder=5))

    ax.text(cx, cy + 1.5, stereotype, ha="center", va="center", fontsize=8.2, style="italic", color=color, zorder=5)
    ax.text(cx, cy - 0.2, title, ha="center", va="center", fontsize=9.8, fontweight="bold", color="#111827", zorder=5)
    ax.text(cx, cy - 2.1, subtitle, ha="center", va="center", fontsize=8.0, color="#4B5563", zorder=5)
    return {"left": (x, cy), "right": (x + w, cy), "top": (cx, y + h), "bottom": (cx, y)}


def draw_lollipop(ax, p1: tuple[float, float], p2: tuple[float, float], iface_name: str, color: str, label_dy: float = 1.6) -> None:
    """Рисует связь через интерфейс (lollipop) между двумя точками."""
    mx, my = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2
    ax.plot([p1[0], mx], [p1[1], my], color=color, linewidth=1.4, zorder=2)
    ax.plot([mx, p2[0]], [my, p2[1]], color=color, linewidth=1.4, zorder=2)
    circ = Circle((mx, my), 0.85, facecolor="#FFFFFF", edgecolor=color, linewidth=1.7, zorder=4)
    ax.add_patch(circ)
    ax.text(mx, my + label_dy, iface_name, ha="center", va="center", fontsize=8.2, fontweight="bold", color=color, zorder=5)


def build_component_diagram() -> None:
    """Строит обновлённую UML-диаграмму компонентов системы VetCare (День 7)."""
    fig, ax = init_canvas(
        "UML Диаграмма компонентов (Component Diagram) — Версия Дня 7",
        "Логическая организация модулей с ядром валидации, исключений и логирования «VetCare»",
        w=112,
        h=68,
    )

    ui = draw_component_box(ax, 13.0, 44.0, 19.0, 9.0, "«component»", "CLI / Web UI (Jinja2)", "main.py (--demo / --interactive)", "#0277BD")
    gw = draw_component_box(ax, 40.0, 44.0, 21.5, 9.0, "«component»", "VetCareApp & Auth", "Фасад (DI), RBAC, сессии", "#C62828")
    sched = draw_component_box(ax, 72.0, 53.0, 22.0, 8.5, "«component»", "Schedule Service", "Слоты, запись, статусы", "#1565C0")
    med = draw_component_box(ax, 72.0, 34.0, 22.0, 8.5, "«component»", "EMKP & Vaccine Service", "Карты, протоколы, прививки", "#2E7D32")
    orm = draw_component_box(ax, 70.0, 11.0, 20.0, 8.5, "«component»", "In-Memory / ORM Layer", "Репозитории и модели", "#6A1B9A")
    db = draw_component_box(ax, 101.0, 11.0, 15.0, 8.5, "«database»", "SQLite / Store", "vetcare.db", "#374151")

    # Новые компоненты Дня 7: Validation & Exception Core + Logging & Masking Engine
    val_core = draw_component_box(ax, 40.0, 11.0, 23.0, 8.5, "«component»", "Validation & Exception Core", "validators.py, exceptions.py", "#D97706")
    log_eng = draw_component_box(ax, 13.0, 11.0, 21.0, 8.5, "«component»", "Logging & Masking Engine", "logger.py -> application.log", "#0F766E")

    draw_lollipop(ax, ui["right"], gw["left"], "IFacadeApi", "#0277BD", label_dy=1.6)
    draw_lollipop(ax, (gw["right"][0], gw["right"][1] + 1.5), sched["left"], "IScheduleApi", "#1565C0", label_dy=1.8)
    draw_lollipop(ax, (gw["right"][0], gw["right"][1] - 1.5), med["left"], "IMedicalApi", "#2E7D32", label_dy=-1.8)

    ax.plot([sched["right"][0], 86.0, 86.0, orm["right"][0]], [sched["right"][1], sched["right"][1], orm["right"][1] + 1.5, orm["right"][1] + 1.5], color="#6A1B9A", linewidth=1.3, zorder=2)
    draw_lollipop(ax, med["bottom"], orm["top"], "IDataAccess", "#6A1B9A", label_dy=0.0)
    ax.texts[-1].set_position((med["bottom"][0] + 5.2, (med["bottom"][1] + orm["top"][1]) / 2))

    draw_lollipop(ax, orm["right"], db["left"], "ISqlStorage", "#374151", label_dy=1.8)
    draw_lollipop(ax, val_core["left"], log_eng["right"], "ILogEvent", "#0F766E", label_dy=1.6)

    # Связь сервисов с ядром валидации и исключений
    ax.plot([med["left"][0] + 3.0, 56.0, 56.0, val_core["right"][0]], [med["bottom"][1], 24.0, 12.5, 12.5], color="#D97706", linewidth=1.3, linestyle=(0, (4, 3)), zorder=2)
    ax.text(55.5, 25.0, "IValidate / VetCareError", ha="center", fontsize=7.8, color="#B45309", fontweight="bold")

    # Связь фасада с логгером и ядром исключений («catches & masks»)
    arr_log = FancyArrowPatch(gw["bottom"], val_core["top"], arrowstyle="-|>", mutation_scale=12, linestyle=(0, (5, 4)), linewidth=1.4, color="#D97706", zorder=3)
    ax.add_patch(arr_log)
    ax.text(39.0, 27.5, "«catches & logs»", ha="right", fontsize=7.8, style="italic", color="#B45309")

    arr_ui_log = FancyArrowPatch(ui["bottom"], log_eng["top"], arrowstyle="-|>", mutation_scale=12, linestyle=(0, (5, 4)), linewidth=1.4, color="#0F766E", zorder=3)
    ax.add_patch(arr_ui_log)
    ax.text(13.8, 27.5, "«finally: close_logging()»", ha="left", fontsize=7.6, style="italic", color="#0F766E")

    save_canvas(fig, "component.png")


def draw_node_3d(ax, x: float, y: float, w: float, h: float, title: str, subtitle: str, border_color: str) -> None:
    """Рисует 3D-узел развертывания UML."""
    d = 1.6
    # Основная грань
    ax.add_patch(Rectangle((x, y), w, h, facecolor="#FFFFFF", edgecolor=border_color, linewidth=1.8, zorder=3))
    # Верхняя грань
    top_poly = Polygon([(x, y + h), (x + d, y + h + d), (x + w + d, y + h + d), (x + w, y + h)], closed=True, facecolor="#EFF6FF", edgecolor=border_color, linewidth=1.4, zorder=2)
    ax.add_patch(top_poly)
    # Правая грань
    side_poly = Polygon([(x + w, y), (x + w + d, y + d), (x + w + d, y + h + d), (x + w, y + h)], closed=True, facecolor="#DBEAFE", edgecolor=border_color, linewidth=1.4, zorder=2)
    ax.add_patch(side_poly)

    ax.text(x + w / 2, y + h - 2.1, title, ha="center", va="center", fontsize=8.8, fontweight="bold", color="#111827", zorder=5)
    ax.text(x + w / 2, y + h - 4.0, subtitle, ha="center", va="center", fontsize=8.2, color="#374151", zorder=5)


def build_deployment_diagram() -> None:
    """Строит UML-диаграмму развертывания системы VetCare."""
    fig, ax = init_canvas(
        "UML Диаграмма развёртывания (Deployment Diagram)",
        "Физическая архитектура и размещение компонентов веб-приложения «VetCare»",
        w=100,
        h=62,
    )

    # Узел 1: Клиент
    draw_node_3d(ax, 4.0, 14.0, 25.0, 32.0, "«device: Client Device»", "ПК / Смартфон пользователя", "#1976D2")
    ax.add_patch(Rectangle((6.5, 22.0), 20.0, 17.0, facecolor="#F8FAFC", edgecolor="#0277BD", linewidth=1.4, zorder=4))
    ax.text(16.5, 36.3, "«execution environment»", ha="center", fontsize=8.0, style="italic", color="#0277BD", zorder=5)
    ax.text(16.5, 33.8, "Браузер (Chrome / Edge / Firefox)", ha="center", fontsize=8.3, fontweight="bold", zorder=5)
    ax.add_patch(Rectangle((8.2, 24.5), 16.6, 6.2, facecolor="#FFFFFF", edgecolor="#64748B", linewidth=1.1, zorder=5))
    ax.text(16.5, 28.4, "«artifact»", ha="center", fontsize=7.8, style="italic", color="#475569", zorder=6)
    ax.text(16.5, 26.2, "Web UI (HTML5 / CSS3 / JS)", ha="center", fontsize=8.2, fontweight="bold", zorder=6)

    # Узел 2: Сервер приложений
    draw_node_3d(ax, 38.0, 10.0, 30.0, 40.0, "«device: Application Host»", "Локальный сервер / Хост (Windows / Linux)", "#1976D2")
    ax.add_patch(Rectangle((40.5, 23.0), 25.0, 20.5, facecolor="#F0FDF4", edgecolor="#2E7D32", linewidth=1.4, zorder=4))
    ax.text(53.0, 40.8, "«execution environment»", ha="center", fontsize=8.0, style="italic", color="#2E7D32", zorder=5)
    ax.text(53.0, 38.3, "Python 3.12 + Uvicorn ASGI (Port 8000)", ha="center", fontsize=8.3, fontweight="bold", zorder=5)
    ax.add_patch(Rectangle((42.5, 25.2), 21.0, 10.2, facecolor="#FFFFFF", edgecolor="#2E7D32", linewidth=1.2, zorder=5))
    ax.text(53.0, 33.1, "«artifact»", ha="center", fontsize=7.8, style="italic", color="#2E7D32", zorder=6)
    ax.text(53.0, 30.6, "VetCare FastAPI Application", ha="center", fontsize=8.6, fontweight="bold", zorder=6)
    ax.text(53.0, 27.6, "Routers, Services, Jinja2, RBAC", ha="center", fontsize=7.8, color="#374151", zorder=6)

    # Внутренняя среда SQLite на хосте или отдельный узел данных
    draw_node_3d(ax, 74.5, 16.0, 21.0, 28.0, "«execution environment»", "Хранилище данных (Local Disk)", "#6A1B9A")
    ax.add_patch(Rectangle((76.8, 20.5), 16.4, 15.0, facecolor="#FAF5FF", edgecolor="#6A1B9A", linewidth=1.4, zorder=4))
    ax.text(85.0, 32.8, "«database engine»", ha="center", fontsize=8.0, style="italic", color="#6A1B9A", zorder=5)
    ax.text(85.0, 30.2, "SQLite 3 Engine", ha="center", fontsize=8.6, fontweight="bold", zorder=5)
    ax.add_patch(Rectangle((78.3, 22.2), 13.4, 5.6, facecolor="#FFFFFF", edgecolor="#6A1B9A", linewidth=1.1, zorder=5))
    ax.text(85.0, 25.8, "«artifact / db»", ha="center", fontsize=7.6, style="italic", color="#6A1B9A", zorder=6)
    ax.text(85.0, 23.7, "vetcare.db (ACID)", ha="center", fontsize=8.2, fontweight="bold", zorder=6)

    # Соединения
    ax.plot([29.0, 38.0], [30.0, 30.0], color="#0277BD", linewidth=1.8, zorder=4)
    ax.text(33.5, 32.6, "HTTP / HTTPS", ha="center", fontsize=8.0, fontweight="bold", color="#0277BD")
    ax.text(33.5, 30.9, "(Port 8000 / 443)", ha="center", fontsize=7.6, color="#475569")

    ax.plot([68.0, 74.5], [29.0, 29.0], color="#6A1B9A", linewidth=1.8, zorder=4)
    ax.text(71.25, 31.6, "SQLAlchemy", ha="center", fontsize=8.0, fontweight="bold", color="#6A1B9A")
    ax.text(71.25, 29.9, "File I/O", ha="center", fontsize=7.6, color="#475569")

    save_canvas(fig, "deployment.png")


if __name__ == "__main__":
    build_class_diagram()
    build_component_diagram()
    build_deployment_diagram()
