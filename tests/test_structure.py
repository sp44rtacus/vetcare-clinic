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


def test_day9_manual_testing_artifacts_exist() -> None:
    """Проверяет наличие результатов ручного тестирования, баг-репортов и скриншотов (День 9)."""
    testing_dir = Path(__file__).resolve().parent.parent / "docs" / "testing"
    for filename in ("TEST_EXECUTION_REPORT.md", "BUG_REPORTS.md"):
        path = testing_dir / filename
        assert path.is_file(), f"Missing Day 9 testing doc: {filename}"
        assert path.stat().st_size > 500, f"Day 9 testing doc seems empty: {filename}"

    screenshots_dir = testing_dir / "screenshots"
    assert screenshots_dir.is_dir(), "Missing docs/testing/screenshots/ directory"
    for img_name in (
        "01_app_demo_run.png",
        "02_manual_cli_tc_run.png",
        "03_bugs_reproduction.png",
        "04_code_diff_fixes.png",
        "05_retest_and_pytest_pass.png",
    ):
        img_path = screenshots_dir / img_name
        assert img_path.is_file(), f"Missing screenshot: {img_name}"
        assert img_path.stat().st_size > 5_000, f"Screenshot seems empty: {img_name}"


def test_day10_automated_testing_and_ci_exist() -> None:
    """Проверяет наличие отчётов автоматизации, CI-конфига и unit-тестов (День 10)."""
    root = Path(__file__).resolve().parent.parent
    testing_dir = root / "docs" / "testing"
    assert (root / ".github" / "workflows" / "tests.yml").is_file()
    assert (root / "tests" / "test_unit_day10.py").is_file()
    for filename in ("UNIT_TEST_REPORT.md", "COVERAGE_REPORT.md"):
        path = testing_dir / filename
        assert path.is_file(), f"Missing Day 10 testing doc: {filename}"
        assert path.stat().st_size > 500, f"Day 10 testing doc seems empty: {filename}"


def test_day11_code_review_and_refactoring_docs_exist() -> None:
    """Проверяет наличие чек-листа и отчётов инспекции/рефакторинга (День 11)."""
    docs_dir = Path(__file__).resolve().parent.parent / "docs"
    for filename in (
        "CODE_REVIEW_CHECKLIST.md",
        "CODE_REVIEW_REPORT.md",
        "REFACTORING_REPORT.md",
    ):
        path = docs_dir / filename
        assert path.is_file(), f"Missing Day 11 doc: {filename}"
        assert path.stat().st_size > 500, f"Day 11 doc seems empty: {filename}"


def test_day12_quality_metrics_docs_exist() -> None:
    """Проверяет наличие комплекта метрик качества ПО в docs/metrics/ (День 12)."""
    metrics_dir = Path(__file__).resolve().parent.parent / "docs" / "metrics"
    for filename in (
        "METRICS_PLAN.md",
        "CODE_METRICS.md",
        "PERFORMANCE_REPORT.md",
        "UX_REPORT.md",
        "QUALITY_ASSESSMENT.md",
    ):
        path = metrics_dir / filename
        assert path.is_file(), f"Missing Day 12 metrics doc: {filename}"
        assert path.stat().st_size > 400, f"Day 12 metrics doc seems empty: {filename}"


def test_day13_release_and_git_docs_exist() -> None:
    """Проверяет наличие документации ветвления и релиза v1.0.0 (День 13)."""
    root = Path(__file__).resolve().parent.parent
    assert (root / "CHANGELOG.md").is_file()
    assert (root / "docs" / "GIT_WORKFLOW.md").is_file()
    assert (root / "docs" / "RELEASE_NOTES.md").is_file()
    assert 'version = "1.0.0"' in (root / "pyproject.toml").read_text(encoding="utf-8")


def test_day14_user_and_installation_docs_exist() -> None:
    """Проверяет наличие руководства пользователя, установки и troubleshooting (День 14)."""
    docs_dir = Path(__file__).resolve().parent.parent / "docs"
    for filename in ("USER_GUIDE.md", "INSTALLATION_GUIDE.md", "TROUBLESHOOTING.md"):
        path = docs_dir / filename
        assert path.is_file(), f"Missing Day 14 doc: {filename}"
        assert path.stat().st_size > 1_000, f"Day 14 doc seems empty: {filename}"


def test_day15_defense_materials_exist() -> None:
    """Проверяет наличие презентации, текста речи и вопросов комиссии (День 15)."""
    pres_dir = Path(__file__).resolve().parent.parent / "presentation"
    for filename in ("Project_Presentation.pptx", "Speech.docx", "Defense_Questions.docx"):
        path = pres_dir / filename
        assert path.is_file(), f"Missing Day 15 artifact: {filename}"
        assert path.stat().st_size > 10_000, f"Day 15 artifact too small: {filename}"


def test_web_ui_templates_and_static_exist() -> None:
    """Проверяет наличие веб-роутеров, шаблонов Jinja2 и статики CSS/JS."""
    root = Path(__file__).resolve().parent.parent / "src" / "vetcare"
    for tpl in ("base.html", "index.html", "login.html", "pets.html", "appointments.html"):
        assert (root / "templates" / tpl).is_file(), f"Missing template: {tpl}"
    assert (root / "static" / "css" / "style.css").is_file()
    assert (root / "static" / "js" / "app.js").is_file()
    assert (root / "web" / "app_factory.py").is_file()
