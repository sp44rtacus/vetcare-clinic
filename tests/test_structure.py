"""Базовая проверка структуры проекта на этапе проектирования (День 2)."""

from pathlib import Path


def test_project_documentation_exists() -> None:
    """Проверяет наличие ключевых файлов документации и исходной структуры."""
    root = Path(__file__).resolve().parent.parent
    assert (root / "README.md").is_file()
    assert (root / "docs" / "requirements.md").is_file()
    assert (root / "docs" / "use-case.md").is_file()
    assert (root / "docs" / "use-case-diagram.png").is_file()
    assert (root / "src" / "vetcare" / "main.py").is_file()
