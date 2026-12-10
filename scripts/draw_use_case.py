"""Генератор UML-диаграммы вариантов использования (Use Case) для системы VetCare."""

from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, FancyBboxPatch


OUT_PATH = Path(__file__).resolve().parent.parent / "docs" / "use-case-diagram.png"


def draw_actor(ax, x: float, y: float, label: str, color: str) -> None:
    """Рисует стилизованного UML-актора (человечка) с подписью."""
    head = Circle((x, y + 2.3), 1.15, facecolor="white", edgecolor=color, linewidth=2.0, zorder=5)
    ax.add_patch(head)
    # Тело
    ax.plot([x, x], [y + 1.15, y - 1.2], color=color, linewidth=2.0, zorder=5)
    # Руки
    ax.plot([x - 1.5, x + 1.5], [y + 0.35, y + 0.35], color=color, linewidth=2.0, zorder=5)
    # Ноги
    ax.plot([x, x - 1.2], [y - 1.2, y - 3.0], color=color, linewidth=2.0, zorder=5)
    ax.plot([x, x + 1.2], [y - 1.2, y - 3.0], color=color, linewidth=2.0, zorder=5)
    ax.text(
        x,
        y - 4.0,
        label,
        ha="center",
        va="top",
        fontsize=9.5,
        fontweight="bold",
        color="#1A1A1A",
        zorder=6,
    )


def draw_use_case(
    ax,
    x: float,
    y: float,
    w: float,
    h: float,
    label: str,
    edge_color: str,
    fill_color: str = "#FFFFFF",
) -> tuple[float, float, float, float]:
    """Рисует овал варианта использования."""
    ellipse = Ellipse(
        (x, y),
        width=w,
        height=h,
        facecolor=fill_color,
        edgecolor=edge_color,
        linewidth=1.8,
        zorder=4,
    )
    ax.add_patch(ellipse)
    ax.text(
        x,
        y,
        label,
        ha="center",
        va="center",
        fontsize=8.3,
        color="#111111",
        zorder=5,
    )
    return (x, y, w, h)


def connect_assoc(ax, p1: tuple[float, float], p2: tuple[float, float], color: str) -> None:
    """Рисует сплошную линию ассоциации между актором и вариантом использования."""
    ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=color, linewidth=1.3, alpha=0.85, zorder=2)


def connect_rel(
    ax,
    start: tuple[float, float],
    end: tuple[float, float],
    stereotype: str,
    color: str,
    rad: float = 0.0,
    label_offset: tuple[float, float] = (0.0, 0.0),
) -> None:
    """Рисует пунктирную направленную связь <<include>> или <<extend>>."""
    arrow = FancyArrowPatch(
        start,
        end,
        connectionstyle=f"arc3,rad={rad}",
        arrowstyle="-|>",
        mutation_scale=13,
        linestyle=(0, (5, 4)),
        linewidth=1.4,
        color=color,
        zorder=3,
    )
    ax.add_patch(arrow)
    mx = (start[0] + end[0]) / 2 + label_offset[0]
    my = (start[1] + end[1]) / 2 + label_offset[1]
    ax.text(
        mx,
        my,
        stereotype,
        ha="center",
        va="center",
        fontsize=7.8,
        style="italic",
        color=color,
        bbox={"boxstyle": "round,pad=0.15", "facecolor": "white", "edgecolor": "none", "alpha": 0.85},
        zorder=6,
    )


def build_diagram() -> None:
    """Строит и сохраняет диаграмму Use Case."""
    fig, ax = plt.subplots(figsize=(16, 10.5), dpi=180)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 74)
    ax.axis("off")
    fig.patch.set_facecolor("#FFFFFF")

    # Заголовок
    ax.text(
        50,
        71.2,
        "UML Диаграмма вариантов использования (Use Case Diagram)",
        ha="center",
        va="center",
        fontsize=15.5,
        fontweight="bold",
        color="#1A1A1A",
    )
    ax.text(
        50,
        68.5,
        "Информационная система ветеринарной клиники «VetCare» — Спецификация взаимодействия",
        ha="center",
        va="center",
        fontsize=11,
        color="#4B5563",
    )

    # Граница системы
    boundary = FancyBboxPatch(
        (17, 3.5),
        66,
        62.0,
        boxstyle="round,pad=0.3,rounding_size=0.6",
        facecolor="#FAFCFF",
        edgecolor="#1976D2",
        linewidth=2.0,
        zorder=1,
    )
    ax.add_patch(boundary)
    title_pill = FancyBboxPatch(
        (17.8, 62.2),
        27.5,
        2.7,
        boxstyle="round,pad=0.15,rounding_size=0.3",
        facecolor="#1976D2",
        edgecolor="none",
        zorder=2,
    )
    ax.add_patch(title_pill)
    ax.text(
        31.55,
        63.55,
        "Система «VetCare» (Scope Boundary)",
        ha="center",
        va="center",
        fontsize=9.5,
        fontweight="bold",
        color="white",
        zorder=3,
    )

    # Акторы
    c_guest = "#546E7A"
    c_owner = "#1565C0"
    c_vet = "#2E7D32"
    c_admin = "#C62828"
    c_inc = "#00838F"
    c_ext = "#E65100"

    draw_actor(ax, 7.5, 55.0, "Гость", c_guest)
    draw_actor(ax, 7.5, 35.5, "Владелец\nпитомца", c_owner)
    draw_actor(ax, 7.5, 14.5, "Ветеринарный\nврач", c_vet)
    draw_actor(ax, 92.5, 34.5, "Администратор", c_admin)

    # Варианты использования
    w_std, h_std = 16.2, 5.8

    # Верхний блок
    uc01 = draw_use_case(ax, 30.0, 56.5, w_std, h_std, "Просмотр услуг,\nврачей и графика", c_guest)
    uc02 = draw_use_case(ax, 30.0, 48.2, w_std, h_std, "Регистрация\nв системе", c_guest)
    uc03 = draw_use_case(ax, 54.0, 56.5, w_std, h_std, "Авторизация в системе\n(RBAC)", c_inc, "#F0FAFB")

    # Зона владельца и общие операции
    uc04 = draw_use_case(ax, 30.0, 39.2, w_std, h_std, "Управление картой\nпитомца (ЭМКП)", c_owner)
    uc05 = draw_use_case(ax, 30.0, 30.2, w_std, h_std, "Онлайн-запись на приём\n(выбор слота)", c_owner)
    uc07 = draw_use_case(ax, 30.0, 21.8, w_std, h_std, "Отмена своей записи\nна приём", c_owner)

    uc06 = draw_use_case(ax, 51.5, 39.2, w_std, h_std, "Просмотр назначений\nи графика прививок", c_owner)
    uc15 = draw_use_case(ax, 72.5, 48.2, w_std, h_std, "Индикация сроков\nревакцинации", c_ext, "#FFF7ED")
    uc14 = draw_use_case(ax, 51.5, 30.2, w_std, h_std, "Проверка занятости\nслота (без накладок)", c_inc, "#F0FAFB")

    # Зона врача
    uc08 = draw_use_case(ax, 30.0, 12.2, w_std, h_std, "Просмотр рабочего\nрасписания", c_vet)
    uc09 = draw_use_case(ax, 51.5, 19.5, w_std, h_std, "Оформление протокола\nи назначений", c_vet)
    uc10 = draw_use_case(ax, 51.5, 11.2, w_std, h_std, "Внесение прививки\nи расчёт ревакцинации", c_vet)

    # Зона администратора
    uc12 = draw_use_case(ax, 72.5, 30.2, w_std, h_std, "Подтверждение и\nперенос записей", c_admin)
    uc13 = draw_use_case(ax, 72.5, 39.2, w_std, h_std, "Настройка графиков\nврачей и справочников", c_admin)
    uc11 = draw_use_case(ax, 72.5, 19.5, w_std, h_std, "Поиск и фильтрация\nкарт и записей", c_admin)

    # Ассоциации Гостя
    p_guest = (9.5, 55.2)
    connect_assoc(ax, p_guest, (uc01[0] - uc01[2] / 2, uc01[1]), c_guest)
    connect_assoc(ax, p_guest, (uc02[0] - uc02[2] / 2, uc02[1] + 0.6), c_guest)

    # Ассоциации Владельца
    p_owner = (9.5, 35.5)
    connect_assoc(ax, p_owner, (uc01[0] - uc01[2] / 2, uc01[1] - 1.2), c_owner)
    connect_assoc(ax, p_owner, (uc04[0] - uc04[2] / 2, uc04[1]), c_owner)
    connect_assoc(ax, p_owner, (uc05[0] - uc05[2] / 2, uc05[1]), c_owner)
    connect_assoc(ax, p_owner, (uc07[0] - uc07[2] / 2, uc07[1]), c_owner)
    connect_assoc(ax, p_owner, (uc06[0] - uc06[2] / 2, uc06[1] + 1.1), c_owner)

    # Ассоциации Ветеринарного врача
    p_vet = (9.5, 14.5)
    # Обход левого края к UC-04 без пересечения других овалов
    ax.plot([9.5, 19.2, 21.9], [16.0, 34.0, 39.2], color=c_vet, linewidth=1.3, alpha=0.85, zorder=2)
    connect_assoc(ax, p_vet, (uc08[0] - uc08[2] / 2, uc08[1]), c_vet)
    connect_assoc(ax, p_vet, (uc09[0] - uc09[2] / 2, uc09[1]), c_vet)
    connect_assoc(ax, p_vet, (uc10[0] - uc10[2] / 2, uc10[1]), c_vet)

    # Ассоциации Администратора
    p_admin = (90.5, 34.5)
    connect_assoc(ax, p_admin, (uc13[0] + uc13[2] / 2, uc13[1]), c_admin)
    connect_assoc(ax, p_admin, (uc12[0] + uc12[2] / 2, uc12[1]), c_admin)
    connect_assoc(ax, p_admin, (uc11[0] + uc11[2] / 2, uc11[1]), c_admin)
    # Обход сверху к авторизации, не пересекая оранжевый овал
    ax.plot([90.5, 84.5, 62.1], [36.5, 56.5, 56.5], color=c_admin, linewidth=1.3, alpha=0.85, zorder=2)

    # Чистая связь от врача через нижний край к UC-11
    ax.plot([9.5, 20.5, 63.0, 72.5], [12.0, 7.6, 7.6, 16.6], color=c_vet, linewidth=1.3, alpha=0.85, zorder=2)

    # Связь Администратора к UC-08 (расписание) в обход нижних овалов
    ax.plot([90.5, 84.0, 62.0, 34.5], [32.0, 6.2, 6.2, 9.6], color=c_admin, linewidth=1.3, alpha=0.85, zorder=2)

    # Связи <<include>>
    connect_rel(
        ax,
        (uc04[0] + 5.8, uc04[1] + 2.2),
        (uc03[0] - 4.2, uc03[1] - 2.6),
        "<<include>>",
        c_inc,
        rad=0.14,
        label_offset=(1.2, -0.3),
    )
    connect_rel(
        ax,
        (uc06[0], uc06[1] + 2.9),
        (uc03[0] - 1.0, uc03[1] - 2.9),
        "<<include>>",
        c_inc,
        rad=0.05,
        label_offset=(0.5, 0.2),
    )
    connect_rel(
        ax,
        (uc05[0] + uc05[2] / 2, uc05[1]),
        (uc14[0] - uc14[2] / 2, uc14[1]),
        "<<include>>",
        c_inc,
        label_offset=(0.0, 1.3),
    )
    connect_rel(
        ax,
        (uc12[0] - uc12[2] / 2, uc12[1]),
        (uc14[0] + uc14[2] / 2, uc14[1]),
        "<<include>>",
        c_inc,
        label_offset=(0.0, 1.3),
    )

    # Связь <<extend>>
    connect_rel(
        ax,
        (uc15[0] - uc15[2] / 2 + 1.0, uc15[1] - 1.9),
        (uc06[0] + uc06[2] / 2 - 1.0, uc06[1] + 2.0),
        "<<extend>>",
        c_ext,
        rad=0.08,
        label_offset=(0.2, 1.0),
    )

    # Легенда внизу рамки
    legend_box = FancyBboxPatch(
        (19.0, 4.3),
        41.0,
        2.4,
        boxstyle="round,pad=0.1,rounding_size=0.25",
        facecolor="#FFFFFF",
        edgecolor="#CBD5E1",
        linewidth=1.0,
        zorder=4,
    )
    ax.add_patch(legend_box)
    ax.text(20.0, 5.5, "Легенда:", fontsize=8.3, fontweight="bold", va="center", zorder=5)
    ax.plot([25.2, 28.5], [5.5, 5.5], color="#334155", linewidth=1.4, zorder=5)
    ax.text(29.0, 5.5, "Ассоциация", fontsize=8.0, va="center", zorder=5)

    ax.plot([36.0, 39.2], [5.5, 5.5], color=c_inc, linewidth=1.4, linestyle=(0, (4, 3)), zorder=5)
    ax.text(39.7, 5.5, "<<include>>", fontsize=8.0, style="italic", color=c_inc, va="center", zorder=5)

    ax.plot([47.5, 50.7], [5.5, 5.5], color=c_ext, linewidth=1.4, linestyle=(0, (4, 3)), zorder=5)
    ax.text(51.2, 5.5, "<<extend>>", fontsize=8.0, style="italic", color=c_ext, va="center", zorder=5)

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout(pad=0.3)
    plt.savefig(OUT_PATH, dpi=180, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    print(f"Saved diagram to: {OUT_PATH}")


if __name__ == "__main__":
    build_diagram()
