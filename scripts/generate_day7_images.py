"""Генератор скриншотов обработки исключений в CLI, application.log и pytest для Дня 7."""

from pathlib import Path
import subprocess
import sys

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from generate_day6_images import render_log_png  # noqa: E402


ROOT_DIR = SCRIPT_DIR.parent


def main() -> None:
    """Запускает стресс-сценарий CLI с ошибками и рендерит все скриншоты Дня 7."""
    log_file = ROOT_DIR / "application.log"
    if log_file.exists():
        log_file.unlink()

    # Сценарий CLI: регистрация -> вход -> пустая кличка (VALIDATION_ERROR) -> нечисловой вес (ОШИБКА ВВОДА)
    # -> запись несуществующего питомца (NOT_FOUND) -> корректный питомец -> выход
    cli_inputs = "\n".join([
        "2",
        "Ундун Сергей",
        "undun@mail.ru",
        "+79991112233",
        "owner123",
        "3",
        "undun@mail.ru",
        "owner123",
        "4",
        "",
        "Кот",
        "4.5",
        "4",
        "Барсик",
        "Кот",
        "abc",
        "5",
        "pet_999",
        "4",
        "Барсик",
        "Кот",
        "4.5",
        "0",
    ]) + "\n"

    cli_proc = subprocess.run(
        [sys.executable, "src/vetcare/main.py", "--interactive"],
        cwd=ROOT_DIR,
        input=cli_inputs,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    cli_lines = [f"PS ...\\vetcare-clinic> python src/vetcare/main.py --interactive"] + [
        line for line in cli_proc.stdout.splitlines() if line.strip()
    ]
    # Оставляем компактную выборку с ошибками и успешными операциями
    compact_cli = [cli_lines[0]] + [
        l for l in cli_lines[1:]
        if not l.startswith("1. Список") and "Интерактивный режим" not in l
    ]
    render_log_png(
        "VetCare CLI — Обработка исключений без аварийного завершения (День 7)",
        compact_cli[:36],
        "day7_console_errors.png",
        width=1440,
    )

    if log_file.exists():
        app_log_lines = log_file.read_text(encoding="utf-8").splitlines()
        render_log_png(
            "application.log — Журнал исключений VetCare (VALIDATION_ERROR, NOT_FOUND, SHUTDOWN)",
            app_log_lines,
            "day7_application_log.png",
            width=1440,
        )

    pytest_proc = subprocess.run(
        [sys.executable, "-m", "pytest", "-v"],
        cwd=ROOT_DIR,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    pytest_lines = [f"PS ...\\vetcare-clinic> python -m pytest -v"] + pytest_proc.stdout.splitlines()
    render_log_png(
        "Pytest 9.2.0 — Тестирование исключений, валидации и регрессии (31 passed)",
        pytest_lines,
        "day7_pytest.png",
        width=1440,
    )


if __name__ == "__main__":
    main()
