"""Генератор скриншотов отладки pdb, диффов кода До/После, application.log и pytest для Дня 6."""

from pathlib import Path
import subprocess
import sys
from PIL import Image, ImageDraw, ImageFont


ROOT_DIR = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT_DIR / "docs" / "diagrams"
PDB_LOG_PATH = Path(
    r"C:\Users\sundu\.gemini\antigravity\brain\0b8ddec3-6831-4523-8b81-94894854d963\scratch\pdb_session.log"
)


def _load_font(size: int = 15):
    font_path = Path("C:/Windows/Fonts/consola.ttf")
    return ImageFont.truetype(str(font_path), size) if font_path.exists() else ImageFont.load_default()


def render_log_png(title: str, lines: list[str], filename: str, width: int = 1380) -> None:
    """Рендерит строки лога или терминала в PNG в стиле тёмного окна."""
    font = _load_font(15)
    title_font = _load_font(14)
    line_h = 22
    pad_x, pad_top, pad_bot = 24, 52, 22
    height = pad_top + len(lines) * line_h + pad_bot

    img = Image.new("RGB", (width, height), "#0F172A")
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, width, 36], fill="#1E293B")
    for idx, col in enumerate(("#EF4444", "#F59E0B", "#22C55E")):
        cx = 20 + idx * 20
        draw.ellipse([cx - 5, 12, cx + 5, 22], fill=col)
    draw.text((88, 10), title, font=title_font, fill="#CBD5E1")

    for i, line in enumerate(lines):
        y = pad_top + i * line_h
        color = "#E2E8F0"
        if " ERROR " in line or "FAILED" in line:
            color = "#F87171"
        elif " WARNING " in line:
            color = "#FACC15"
        elif " DEBUG " in line:
            color = "#94A3B8"
        elif " INFO " in line or "PASSED" in line or "passed" in line:
            color = "#4ADE80"
        elif line.startswith("(Pdb)") or line.startswith("PS "):
            color = "#38BDF8"
        elif line.startswith("->"):
            color = "#FDE047"
        draw.text((pad_x, y), line, font=font, fill=color)

    out_path = OUT_DIR / filename
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    img.save(out_path, "PNG")
    print(f"Saved: {out_path}")


def render_diff_card(
    header: str,
    before_title: str,
    before_lines: list[str],
    after_title: str,
    after_lines: list[str],
    filename: str,
    width: int = 1360,
) -> None:
    """Рендерит карточку сравнения исходного кода ДО и ПОСЛЕ исправления."""
    font = _load_font(15)
    title_font = _load_font(16)
    line_h = 22
    pad = 24
    box_pad = 16
    hdr_h = 46

    before_h = 34 + len(before_lines) * line_h + box_pad
    after_h = 34 + len(after_lines) * line_h + box_pad
    total_h = hdr_h + pad + before_h + 20 + after_h + pad

    img = Image.new("RGB", (width, total_h), "#0B1120")
    draw = ImageDraw.Draw(img)

    # Шапка
    draw.rectangle([0, 0, width, hdr_h], fill="#1E293B")
    draw.text((pad, 14), header, font=title_font, fill="#F8FAFC")

    # Блок ДО
    y_b = hdr_h + pad
    draw.rounded_rectangle([pad, y_b, width - pad, y_b + before_h], radius=10, fill="#111827", outline="#B91C1C", width=2)
    draw.rectangle([pad + 2, y_b + 2, width - pad - 2, y_b + 32], fill="#7F1D1D")
    draw.text((pad + 14, y_b + 8), before_title, font=_load_font(14), fill="#FEF2F2")
    for idx, line in enumerate(before_lines):
        col = "#FCA5A5" if line.startswith("-") else "#CBD5E1"
        draw.text((pad + 14, y_b + 38 + idx * line_h), line, font=font, fill=col)

    # Блок ПОСЛЕ
    y_a = y_b + before_h + 20
    draw.rounded_rectangle([pad, y_a, width - pad, y_a + after_h], radius=10, fill="#111827", outline="#15803D", width=2)
    draw.rectangle([pad + 2, y_a + 2, width - pad - 2, y_a + 32], fill="#14532D")
    draw.text((pad + 14, y_a + 8), after_title, font=_load_font(14), fill="#F0FDF4")
    for idx, line in enumerate(after_lines):
        col = "#86EFAC" if line.startswith("+") else "#CBD5E1"
        draw.text((pad + 14, y_a + 38 + idx * line_h), line, font=font, fill=col)

    out_path = OUT_DIR / filename
    img.save(out_path, "PNG")
    print(f"Saved: {out_path}")


def main() -> None:
    """Генерирует все визуальные артефакты Дня 6."""
    # 1. Скриншоты реальной сессии pdb
    if PDB_LOG_PATH.exists():
        raw_bytes = PDB_LOG_PATH.read_bytes()
        pdb_text = raw_bytes.decode("utf-16" if raw_bytes.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8", errors="replace")
        pdb_text = (
            pdb_text.replace("c:\\users\\sundu\\.gemini\\antigravity\\scratch\\", "...\\")
            .replace("c:\\users\\sundu\\.gemini\\antigravity\\brain\\0b8ddec3-6831-4523-8b81-94894854d963\\scratch\\", "...\\scratch\\")
        )
        pdb_lines = pdb_text.splitlines()
        part1 = ["PS ...\\vetcare-clinic> python -m pdb repro_bugs_day6.py"] + pdb_lines[:24]
        part2 = ["... (продолжение отладочной сессии pdb: Breakpoints 2–4, Call Stack и Step Into) ..."] + pdb_lines[24:]
        render_log_png("Python Debugger (pdb) — Breakpoints 1–4 & Variable Inspection", part1, "day6_pdb_part1.png", width=1460)
        render_log_png("Python Debugger (pdb) — Breakpoints 2–4, Call Stack (w) & Step Into (s)", part2, "day6_pdb_part2.png", width=1460)

    # 2. Сравнение кода ДО и ПОСЛЕ (BUG-001 и BUG-002)
    render_diff_card(
        "BUG-001 и BUG-002: Запрет пробельного пароля, пустого телефона и NaN/Inf/bool веса",
        "ДО ИСПРАВЛЕНИЯ — security.py + validation.py (День 5)",
        [
            "  # src/vetcare/modules/auth/security.py",
            "- 12: if len(password) < 6:  # строка '      ' проходила!",
            "  # src/vetcare/modules/emkp/validation.py",
            "- 23: if weight_kg <= 0 or weight_kg > 200:  # float('nan') и True проходили!",
        ],
        "ПОСЛЕ ИСПРАВЛЕНИЯ — security.py + validation.py (День 6)",
        [
            "  # src/vetcare/modules/auth/security.py",
            "+ 12: if not isinstance(password, str) or len(password.strip()) < 6:",
            "  # src/vetcare/modules/emkp/validation.py",
            "+ 23: if isinstance(weight_kg, bool) or not isinstance(weight_kg, (int, float)) or not math.isfinite(weight_kg):",
            "+ 27:     raise ValidationError(\"Вес питомца должен быть конечным положительным числом.\")",
        ],
        "day6_diff_bug001_002.png",
    )

    # 3. Сравнение кода ДО и ПОСЛЕ (BUG-003 и BUG-004)
    render_diff_card(
        "BUG-003 и BUG-004: Валидация сетки слотов и проверка существования owner_id",
        "ДО ИСПРАВЛЕНИЯ — schedule/service.py + app.py (День 5)",
        [
            "  # src/vetcare/modules/schedule/service.py",
            "- 142: self._ensure_slot_free(vet_id, scheduled_at)  # 03:17 ночи проходило!",
            "  # src/vetcare/app.py",
            "- 149: return self.emkp_service.create_pet(owner_id=target_owner, ...)  # ghost_owner_999 проходил!",
        ],
        "ПОСЛЕ ИСПРАВЛЕНИЯ — schedule/service.py + app.py (День 6)",
        [
            "  # src/vetcare/modules/schedule/service.py",
            "+ 161: self._ensure_slot_valid(scheduled_at)  # Проверка графика 09:00..20:00 и шага 30 мин",
            "+ 162: self._ensure_slot_free(vet_id, scheduled_at)",
            "  # src/vetcare/app.py",
            "+ 155: owner_user = self.auth_service.get_user(target_owner)",
            "+ 156: if owner_user.role != UserRole.OWNER: raise ValidationError(...)",
        ],
        "day6_diff_bug003_004.png",
    )

    # 4. Реальный файл application.log
    log_path = ROOT_DIR / "application.log"
    if log_path.exists():
        app_log_lines = log_path.read_text(encoding="utf-8").splitlines()
        render_log_png(
            "application.log — Журнал событий VetCare (DEBUG / INFO / WARNING / ERROR)",
            app_log_lines[-38:],
            "day6_application_log.png",
            width=1460,
        )

    # 5. Реальный вывод pytest -v
    pytest_proc = subprocess.run(
        [sys.executable, "-m", "pytest", "-v"],
        cwd=ROOT_DIR,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    pytest_lines = [f"PS {ROOT_DIR}> python -m pytest -v"] + pytest_proc.stdout.splitlines()
    render_log_png("Pytest 9.2.0 — Повторное и регрессионное тестирование (День 6)", pytest_lines, "day6_pytest.png", width=1420)


if __name__ == "__main__":
    main()
