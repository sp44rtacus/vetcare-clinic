"""Базовая проверка структуры проекта и комплекта диаграмм (Дни 2–3)."""

from pathlib import Path


def test_project_documentation_exists() -> None:
    """Проверяет наличие ключевых файлов документации и исходной структуры."""
    root = Path(__file__).resolve().parent.parent
    assert (root / "README.md").is_file()
    assert (root / "docs" / "requirements.md").is_file()
    assert (root / "docs" / "use-case.md").is_file()
    assert (root / "docs" / "use-case-diagram.png").is_file()
    assert (root / "src" / "vetcare" / "main.py").is_file()


def test_day3_diagrams_suite_complete() -> None:
    """Проверяет наличие всех 10 архитектурных и функциональных диаграмм Дня 3."""
    diagrams_dir = Path(__file__).resolve().parent.parent / "docs" / "diagrams"
    expected = [
        "class.png",
        "component.png",
        "deployment.png",
        "activity.png",
        "state-machine.png",
        "communication.png",
        "idef0-a-0.png",
        "idef0-a0.png",
        "dfd-level-0.png",
        "dfd-level-1.png",
    ]
    for filename in expected:
        path = diagrams_dir / filename
        assert path.is_file(), f"Missing diagram: {filename}"
        assert path.stat().st_size > 10_000, f"Diagram seems empty: {filename}"
