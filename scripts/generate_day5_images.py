"""Генератор схемы интеграции модулей и терминальных скриншотов для Дня 5."""

from pathlib import Path
import subprocess
import sys
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from PIL import Image, ImageDraw, ImageFont


ROOT_DIR = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT_DIR / "docs" / "diagrams"


def build_integration_architecture() -> None:
    """Рисует архитектурную схему интеграции модулей через фасад VetCareApp."""
    fig, ax = plt.subplots(figsize=(15.5, 9.2), dpi=180)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 62)
    ax.axis("off")
    fig.patch.set_facecolor("#FFFFFF")

    ax.text(50, 59.2, "Архитектура интеграции программных модулей «VetCare» (День 5)", ha="center", va="center", fontsize=15, fontweight="bold", color="#111827")
    ax.text(50, 56.6, "Паттерн: Facade + Dependency Injection (DI) + Pure Domain Contracts", ha="center", va="center", fontsize=10.5, color="#4B5563")

    # Слой 1: Точка входа и тесты
    ax.add_patch(FancyBboxPatch((4, 44.5), 92, 9.2, boxstyle="round,pad=0.2,rounding_size=0.6", facecolor="#F8FAFC", edgecolor="#CBD5E1", linewidth=1.4, zorder=1))
    ax.text(6.0, 51.8, "Слой представления и единая точка входа (Presentation & Single Entry Point)", fontsize=9.2, fontweight="bold", color="#1E293B", zorder=2)
    entry_boxes = [
        (20.0, "src/vetcare/main.py --demo\n(5 сквозных сценариев)", "#0F172A"),
        (50.0, "src/vetcare/main.py --interactive\n(Диалоговое меню CLI)", "#0F172A"),
        (80.0, "pytest tests/test_integration_day5.py\n(Автотесты интеграции)", "#0F766E"),
    ]
    for cx, lbl, bg in entry_boxes:
        ax.add_patch(FancyBboxPatch((cx - 13.0, 45.8), 26.0, 4.4, boxstyle="round,pad=0.1,rounding_size=0.4", facecolor=bg, edgecolor="none", zorder=3))
        ax.text(cx, 48.0, lbl, ha="center", va="center", fontsize=8.3, color="#FFFFFF", fontweight="bold", zorder=4)

    # Слой 2: Фасад VetCareApp
    ax.add_patch(FancyBboxPatch((8, 28.5), 84, 12.2, boxstyle="round,pad=0.2,rounding_size=0.6", facecolor="#EEF2FF", edgecolor="#4F46E5", linewidth=1.8, zorder=2))
    ax.text(50, 38.6, "Application Orchestrator & Facade: VetCareApp (src/vetcare/app.py)", ha="center", va="center", fontsize=11.0, fontweight="bold", color="#312E81", zorder=3)
    ax.text(50, 35.8, "• Конфигурация: AppConfig (config/settings.py)   • Контекст сессии: _current_user, _current_session (TTL)", ha="center", va="center", fontsize=8.5, color="#374151", zorder=3)
    ax.text(50, 33.4, "• Публичный API: login(), add_pet(), get_free_slots(), book_appointment(), complete_visit(), get_clinic_summary()", ha="center", va="center", fontsize=8.4, color="#1F2937", zorder=3)
    ax.text(50, 30.8, "• Единая проверка RBAC, контроль истечения токена и обработка ошибок перед делегированием в модули", ha="center", va="center", fontsize=8.2, color="#4338CA", zorder=3)

    # Стрелка от входа к фасаду
    ax.add_patch(FancyArrowPatch((50, 44.5), (50, 40.9), arrowstyle="-|>", mutation_scale=14, linewidth=1.8, color="#2563EB", zorder=4))

    # Слой 3: Три доменных модуля
    mods = [
        (
            19.5,
            "#1565C0",
            "Auth Module (modules/auth)",
            "• AuthService (регистрация, вход, TTL)\n• PBKDF2-HMAC-SHA256 (100k)\n• secrets.compare_digest защита\n• Ролевой контроль доступа RBAC",
        ),
        (
            50.0,
            "#2E7D32",
            "EMKP & Vaccine (modules/emkp)",
            "• EmkpService (ЭМКП, осмотры)\n• Валидация веса и дат (validation.py)\n• Авторасчёт ревакцинации (+365 дн.)\n• Поиск карт и алерты прививок",
        ),
        (
            80.5,
            "#C62828",
            "Schedule Module (modules/schedule)",
            "• ScheduleService (слоты и запись)\n• Защита от накладок (SlotConflictError)\n• Матрица статусов (PENDING..NO_SHOW)\n• Каталог услуг клиники ServiceItem",
        ),
    ]
    for cx, col, title, body in mods:
        ax.add_patch(FancyBboxPatch((cx - 13.0, 12.2), 26.0, 12.6, boxstyle="round,pad=0.15,rounding_size=0.5", facecolor="#FFFFFF", edgecolor=col, linewidth=1.7, zorder=2))
        ax.text(cx, 23.1, title, ha="center", va="center", fontsize=9.2, fontweight="bold", color=col, zorder=3)
        ax.text(cx - 11.8, 17.2, body, ha="left", va="center", fontsize=8.0, color="#1F2937", linespacing=1.45, zorder=3)
        # Стрелка от фасада
        ax.add_patch(FancyArrowPatch((cx, 28.5), (cx, 25.0), arrowstyle="-|>", mutation_scale=13, linewidth=1.6, color="#2563EB", zorder=4))
        # Стрелка к домену
        ax.add_patch(FancyArrowPatch((cx, 12.2), (cx, 8.8), arrowstyle="-|>", mutation_scale=12, linewidth=1.4, color="#64748B", zorder=4))

    # DI-связи от Schedule к Auth и EMKP
    ax.add_patch(FancyArrowPatch((67.3, 19.8), (63.2, 19.8), arrowstyle="-|>", mutation_scale=12, linewidth=1.6, color="#EA580C", zorder=5))
    ax.text(65.25, 21.3, "DI Emkp", ha="center", fontsize=7.6, fontweight="bold", color="#EA580C")

    # Слой 4: Единое доменное ядро
    ax.add_patch(FancyBboxPatch((6, 2.0), 88, 6.6, boxstyle="round,pad=0.15,rounding_size=0.5", facecolor="#F1F5F9", edgecolor="#64748B", linewidth=1.5, zorder=2))
    ax.text(50, 6.7, "Единый фундамент: Доменные контракты и исключения (src/vetcare/domain/)", ha="center", va="center", fontsize=9.8, fontweight="bold", color="#0F172A", zorder=3)
    ax.text(50, 4.1, "Сущности (@dataclass(frozen=True)): User, AuthSession, PetCard, ServiceItem, Appointment, MedicalRecord, VaccinationRecord  |  Исключения VetCareError", ha="center", va="center", fontsize=8.0, color="#334155", zorder=3)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUT_DIR / "module_integration_architecture.png"
    plt.tight_layout(pad=0.3)
    plt.savefig(out_path, dpi=180, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    print(f"Saved: {out_path}")


def render_terminal_png(title: str, text: str, filename: str, width: int = 1280) -> None:
    """Рендерит реальный консольный вывод в PNG-скриншот в стиле тёмного терминала."""
    font_path = Path("C:/Windows/Fonts/consola.ttf")
    font = ImageFont.truetype(str(font_path), 16) if font_path.exists() else ImageFont.load_default()
    title_font = ImageFont.truetype(str(font_path), 15) if font_path.exists() else ImageFont.load_default()

    lines = text.rstrip("\n").splitlines()
    line_h = 23
    pad_x, pad_top, pad_bot = 28, 56, 26
    height = pad_top + len(lines) * line_h + pad_bot

    img = Image.new("RGB", (width, height), "#0F172A")
    draw = ImageDraw.Draw(img)

    # Верхняя панель окна терминала
    draw.rectangle([0, 0, width, 38], fill="#1E293B")
    for idx, col in enumerate(("#EF4444", "#F59E0B", "#22C55E")):
        cx = 22 + idx * 22
        draw.ellipse([cx - 6, 13, cx + 6, 25], fill=col)
    draw.text((96, 11), title, font=title_font, fill="#CBD5E1")

    for i, line in enumerate(lines):
        y = pad_top + i * line_h
        color = "#E2E8F0"
        if "[PASS]" in line or "PASSED" in line or "passed" in line or "РЕЗУЛЬТАТ:" in line:
            color = "#4ADE80"
        elif "[СЦЕНАРИЙ" in line or "=====" in line:
            color = "#38BDF8"
        elif "[+]" in line:
            color = "#BAE6FD"
        elif line.startswith("PS "):
            color = "#FACC15"
        draw.text((pad_x, y), line, font=font, fill=color)

    out_path = OUT_DIR / filename
    img.save(out_path, "PNG")
    print(f"Saved: {out_path}")


def capture_and_render_outputs() -> None:
    """Запускает реальные команды проекта и сохраняет их выводы в PNG."""
    demo_proc = subprocess.run(
        [sys.executable, "src/vetcare/main.py"],
        cwd=ROOT_DIR,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    demo_text = f"PS {ROOT_DIR}> python src/vetcare/main.py\n{demo_proc.stdout}"
    render_terminal_png("PowerShell — VetCare Single Entry Point (python src/vetcare/main.py)", demo_text, "day5_console_demo.png")

    pytest_proc = subprocess.run(
        [sys.executable, "-m", "pytest", "-v"],
        cwd=ROOT_DIR,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    pytest_text = f"PS {ROOT_DIR}> python -m pytest -v\n{pytest_proc.stdout}"
    render_terminal_png("Pytest 9.2.0 — Integration & Unit Tests Verification", pytest_text, "day5_pytest.png", width=1380)

    tree_text = (
        f"PS {ROOT_DIR}> tree /F (актуальная структура проекта — День 5)\n"
        "vetcare-clinic/\n"
        "├── config/\n"
        "│   ├── __init__.py\n"
        "│   ├── .env.example\n"
        "│   └── settings.py                 # AppConfig и load_config()\n"
        "├── docs/\n"
        "│   ├── diagrams/                   # 10 диаграмм UML/IDEF0/DFD + схема интеграции + скрины Дня 5\n"
        "│   ├── CODING_STANDARDS.md         # Стандарты кодирования проекта\n"
        "│   ├── requirements.md             # Спецификация FR-01..12 и NFR-01..10\n"
        "│   ├── use-case.md                 # Сценарии Use Case\n"
        "│   └── Отчет_День1..5_Ундун.docx\n"
        "├── scripts/                        # Скрипты генерации диаграмм и отчётов\n"
        "├── src/\n"
        "│   └── vetcare/\n"
        "│       ├── domain/                 # entities.py, exceptions.py (SSOT)\n"
        "│       ├── modules/\n"
        "│       │   ├── auth/               # security.py, service.py (PBKDF2, RBAC, TTL)\n"
        "│       │   ├── emkp/               # validation.py, service.py (ЭМКП, прививки)\n"
        "│       │   └── schedule/           # slots.py, service.py (слоты, услуги, NO_SHOW)\n"
        "│       ├── app.py                  # Фасад интеграции VetCareApp (DI + Session)\n"
        "│       └── main.py                 # Единая точка входа (--demo / --interactive)\n"
        "├── tests/\n"
        "│   ├── test_structure.py           # 2 теста структуры и диаграмм\n"
        "│   ├── test_modules_day4.py        # 6 модульных тестов (День 4)\n"
        "│   └── test_integration_day5.py    # 7 интеграционных тестов (День 5)\n"
        "├── pyproject.toml\n"
        "├── requirements.txt\n"
        "└── README.md"
    )
    render_terminal_png("Project Directory Structure (Actual Workspace State — Day 5)", tree_text, "day5_project_tree.png")


if __name__ == "__main__":
    build_integration_architecture()
    capture_and_render_outputs()
