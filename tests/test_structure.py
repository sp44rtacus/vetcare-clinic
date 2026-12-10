"""Базовая проверка структуры проекта, диаграмм и тестовой документации."""

from pathlib import Path


def test_project_documentation_exists() -> None:
    """Проверяет наличие ключевых файлов документации и исходной структуры."""
    root = Path(__file__).resolve().parent.parent
    assert (root / "README.md").is_file()
    assert (root / "docs" / "CODING_STANDARDS.md").is_file()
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


def test_day8_testing_documentation_exists() -> None:
    """Проверяет наличие комплекта тестовой документации в docs/testing/ (День 8)."""
    testing_dir = Path(__file__).resolve().parent.parent / "docs" / "testing"
    for filename in (
        "TEST_STRATEGY.md",
        "TEST_SCENARIOS.md",
        "TEST_CASES.md",
        "TRACEABILITY_MATRIX.md",
    ):
        path = testing_dir / filename
        assert path.is_file(), f"Missing testing doc: {filename}"
        assert path.stat().st_size > 500, f"Testing doc seems empty: {filename}"
