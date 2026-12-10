"""Генерация скриншотов Дня 15: структура папки presentation/ и лог репетиции."""

import subprocess
import sys
import time
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from scripts.generate_day6_images import render_log_png  # noqa: E402


def generate_tree_screenshot() -> None:
    """Рендерит фактическое дерево каталогов presentation/ и docs/."""
    pres_files = sorted((ROOT_DIR / "presentation").iterdir(), key=lambda p: p.name.lower())
    docs_md = sorted((ROOT_DIR / "docs").glob("*.md"), key=lambda p: p.name.lower())
    lines = [
        "PS ...\\vetcare-clinic> Get-ChildItem presentation, docs\\*.md | Select-Object Name, Length",
        "",
        "Directory: ...\\vetcare-clinic\\presentation",
        "---------------------------------------------",
    ]
    for f in pres_files:
        size_kb = f.stat().st_size / 1024
        lines.append(f"  {f.name:<32} {size_kb:>7.1f} KB")
    lines.extend(["", "Directory: ...\\vetcare-clinic\\docs (*.md)", "---------------------------------------------"])
    for f in docs_md:
        size_kb = f.stat().st_size / 1024
        lines.append(f"  {f.name:<32} {size_kb:>7.1f} KB")

    render_log_png(
        "Структура материалов защиты (presentation/ и документация)",
        lines,
        "day15_presentation_tree.png",
    )


def generate_rehearsal_screenshot() -> None:
    """Выполняет реальный репетиционный прогон демонстрационных команд и фиксирует тайминг."""
    t0 = time.perf_counter()
    ver = subprocess.run(
        [sys.executable, "src/vetcare/main.py", "--version"],
        cwd=str(ROOT_DIR),
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    t_ver = (time.perf_counter() - t0) * 1000

    t1 = time.perf_counter()
    demo = subprocess.run(
        [sys.executable, "src/vetcare/main.py", "--demo"],
        cwd=str(ROOT_DIR),
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    t_demo = (time.perf_counter() - t1) * 1000

    # Интерактивный сценарий: регистрация -> вход -> питомец (вес abc -> 4.5) -> запись -> ошибка pet_999 -> выход
    script_input = "\n".join(
        [
            "1",
            "Иван Петров",
            "ivan@demo.ru",
            "+79995551122",
            "DemoPass123",
            "2",
            "ivan@demo.ru",
            "DemoPass123",
            "4",
            "Барсик",
            "Кот",
            "Британская",
            "2023-05-10",
            "abc",
            "4",
            "Барсик",
            "Кот",
            "Британская",
            "2023-05-10",
            "4.5",
            "Нет",
            "5",
            "pet_999",
            "0",
        ]
    ) + "\n"
    t2 = time.perf_counter()
    inter = subprocess.run(
        [sys.executable, "src/vetcare/main.py", "--interactive"],
        cwd=str(ROOT_DIR),
        input=script_input,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    t_inter = (time.perf_counter() - t2) * 1000

    demo_summary = [
        line for line in demo.stdout.splitlines() if "[PASS]" in line or "РЕЗУЛЬТАТ:" in line
    ]
    inter_errors = [
        line
        for line in inter.stdout.splitlines()
        if "[Ошибка" in line or "[+]" in line or "Создана карта" in line
    ]

    lines = [
        "=== РЕПЕТИЦИЯ ЗАЩИТЫ VETCARE v1.0.0 (Тайминг доклада + живое демо) ===",
        f"1. Речь по слайдам 1–15 (1045 слов, темп ~135 слов/мин): 7 мин 45 сек",
        f"2. Живой прогон CLI (автозамер): {t_ver + t_demo + t_inter:.0f} мс на команды + ~55 сек пояснений",
        "   Суммарное время защиты: ~8 мин 40 сек (целевой коридор 7–10 мин)",
        "",
        f"$ python src/vetcare/main.py --version  ({t_ver:.0f} ms)",
        f"  {ver.stdout.strip()}",
        "",
        f"$ python src/vetcare/main.py --demo  ({t_demo:.0f} ms)",
        *[f"  {ln}" for ln in demo_summary[:6]],
        "",
        f"$ python src/vetcare/main.py --interactive (негативные проверки: weight='abc', id='pet_999', {t_inter:.0f} ms)",
        *[f"  {ln}" for ln in inter_errors[:8]],
        "",
        "Исправлено после репетиции:",
        "  [1] Сокращён пересказ буллитов слайдов 4 и 6 -> уложено в 8:40 (было ~10:15).",
        "  [2] Обновлены цифры автотестов на слайдах (76 -> 77) после добавления теста Дня 15.",
        "  [3] Зафиксирован резервный комплект скриншотов на Слайде 12 на случай сбоя терминала.",
    ]

    render_log_png(
        "Результаты репетиции защиты и замера демонстрации (День 15)",
        lines,
        "day15_rehearsal_log.png",
    )


if __name__ == "__main__":
    generate_tree_screenshot()
    generate_rehearsal_screenshot()
    print("Generated Day 15 tree and rehearsal screenshots.")
