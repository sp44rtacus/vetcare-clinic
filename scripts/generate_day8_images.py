"""Генератор скриншотов структуры проекта и тестовой документации для Дня 8."""

from pathlib import Path
import sys
import textwrap

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from generate_day6_images import render_log_png  # noqa: E402


ROOT_DIR = SCRIPT_DIR.parent


def _wrap_lines(lines: list[str], max_chars: int = 128) -> list[str]:
    """Переносит длинные строки для читаемого отображения в терминальном скриншоте."""
    wrapped: list[str] = []
    for line in lines:
        if not line.strip():
            wrapped.append("")
        else:
            wrapped.extend(textwrap.wrap(line, width=max_chars, break_long_words=False))
    return wrapped


def main() -> None:
    """Рендерит дерево каталогов с docs/testing/ и фрагменты тестовых документов."""
    tree_lines = [
        "PS ...\\vetcare-clinic> tree /F (структура проекта и документация — День 8)",
        "vetcare-clinic/",
        "├── config/",
        "│   ├── .env.example",
        "│   └── settings.py                 # AppConfig и load_config()",
        "├── docs/",
        "│   ├── diagrams/                   # Диаграммы UML/IDEF0/DFD и скриншоты",
        "│   ├── testing/                    # Комплект тестовой документации (День 8)",
        "│   │   ├── TEST_STRATEGY.md        # Стратегия тестирования",
        "│   │   ├── TEST_SCENARIOS.md       # 12 тестовых сценариев (TS-01..TS-12)",
        "│   │   ├── TEST_CASES.md           # 18 воспроизводимых тест-кейсов (TC-01..TC-18)",
        "│   │   └── TRACEABILITY_MATRIX.md  # Матрица трассируемости и покрытие (83.3%)",
        "│   ├── CODING_STANDARDS.md",
        "│   ├── requirements.md             # 12 FR и 10 NFR",
        "│   └── use-case.md",
        "├── scripts/                        # Генераторы диаграмм, скриншотов и отчётов",
        "├── src/vetcare/",
        "│   ├── domain/                     # entities.py, exceptions.py, validators.py",
        "│   ├── infrastructure/             # logger.py (SensitiveDataFilter, close_logging)",
        "│   ├── modules/                    # auth/, emkp/, schedule/",
        "│   ├── app.py                      # Фасад VetCareApp",
        "│   └── main.py                     # Единая точка входа (--demo / --interactive)",
        "├── tests/                          # Автотесты (32 passed)",
        "└── README.md",
    ]
    render_log_png(
        "Project Directory Structure — docs/testing/ (День 8)",
        tree_lines,
        "day8_project_tree.png",
        width=1360,
    )

    strategy_head = _wrap_lines(
        (ROOT_DIR / "docs" / "testing" / "TEST_STRATEGY.md").read_text(encoding="utf-8").splitlines()[:18]
    )
    matrix_tail = _wrap_lines(
        (ROOT_DIR / "docs" / "testing" / "TRACEABILITY_MATRIX.md").read_text(encoding="utf-8").splitlines()[-16:]
    )
    preview_lines = (
        ["=== docs/testing/TEST_STRATEGY.md (фрагмент) ==="]
        + strategy_head
        + ["", "=== docs/testing/TRACEABILITY_MATRIX.md (итоговый расчёт) ==="]
        + matrix_tail
    )
    render_log_png(
        "Документация тестирования VetCare — TEST_STRATEGY.md & TRACEABILITY_MATRIX.md",
        preview_lines,
        "day8_docs_preview.png",
        width=1420,
    )


if __name__ == "__main__":
    main()
