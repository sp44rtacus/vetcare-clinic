"""Тесты релизного CLI-флага --version и артефактов управления версиями (День 13)."""

import pytest

from vetcare.main import APP_VERSION, main


def test_day13_cli_version_flag(capsys) -> None:
    """Проверяет вывод стабильной версии v1.0.0 по флагу --version."""
    with pytest.raises(SystemExit) as exc_info:
        main(["--version"])
    assert exc_info.value.code == 0
    captured = capsys.readouterr()
    assert APP_VERSION in captured.out
    assert "1.0.0" in captured.out
