"""Автотесты закрытия всех 6 замечаний (DEF-01..DEF-06) после экспертизы Дня 16."""

from datetime import date, datetime, time, timedelta
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from config.settings import AppConfig, load_config
from vetcare.app import VetCareApp
from vetcare.domain.entities import UserRole
from vetcare.domain.exceptions import NotFoundError, ValidationError
from vetcare.domain.validators import validate_email_address
from vetcare.main import main
from vetcare.web.app_factory import create_web_app


def test_def01_dotenv_file_is_loaded(tmp_path: Path, monkeypatch) -> None:
    """DEF-01: load_config() реально считывает настройки из файла .env."""
    for var in ("VETCARE_APP_NAME", "VETCARE_SLOT_MINUTES", "VETCARE_DB_PATH", "PORT"):
        monkeypatch.delenv(var, raising=False)
    (tmp_path / ".env").write_text(
        'VETCARE_APP_NAME="TestClinicCustom"\nVETCARE_SLOT_MINUTES=15\n',
        encoding="utf-8",
    )
    cfg = load_config(base_dir=tmp_path)
    assert cfg.app_name == "TestClinicCustom"
    assert cfg.slot_minutes == 15


def test_cloud_port_env_overrides_vetcare_port(tmp_path: Path, monkeypatch) -> None:
    """Облачная переменная окружения PORT имеет приоритет над VETCARE_PORT."""
    monkeypatch.setenv("VETCARE_PORT", "8000")
    monkeypatch.setenv("PORT", "10000")
    cfg = load_config(base_dir=tmp_path)
    assert cfg.port == 10000


def test_def02_past_booking_rejected_and_past_slots_filtered(tmp_path: Path) -> None:
    """DEF-02: запрет бронирования в прошлое и фильтрация прошедших слотов дня."""
    cfg = AppConfig(log_file=tmp_path / "def02.log", pbkdf2_iterations=1000)
    app = VetCareApp(config=cfg)
    app.auth_service.register_user(
        "Админ", "admin@vet.ru", "+79001110001", "admin123",
        role=UserRole.ADMIN, actor_role=UserRole.ADMIN,
    )
    app.login("admin@vet.ru", "admin123")
    vet = app.register_staff(
        "Врач", "vet@vet.ru", "+79001110002", "vetpass123", role=UserRole.VET
    )
    app.register_owner("Владелец", "own@vet.ru", "+79001110003", "pass123")
    app.login("own@vet.ru", "pass123")
    pet = app.add_pet("Тузик", "Собака", "Корги", date(2022, 1, 1), 10.0)

    with pytest.raises(ValidationError):
        app.book_appointment(pet.id, vet.id, "srv_primary", datetime(1999, 1, 1, 9, 0))

    ref_now = datetime.combine(date.today(), time(11, 37))
    slots = app.get_free_slots(vet.id, date.today(), now=ref_now)
    assert all(s > ref_now for s in slots)
    assert slots[0].strftime("%H:%M") == "12:00"
    app.shutdown()


def test_def03_sqlite_persistence_survives_restart(tmp_path: Path) -> None:
    """DEF-03: данные владельца, ЭМКП, записи и веб-сессия сохраняются после рестарта."""
    db_file = tmp_path / "persist.db"
    log_file = tmp_path / "persist.log"
    cfg = AppConfig(db_path=db_file, log_file=log_file, pbkdf2_iterations=1000)

    app1 = create_web_app(config=cfg, seed_demo=True, use_sqlite=True)
    with TestClient(app1) as c1:
        reg = c1.post(
            "/auth/register",
            data={
                "full_name": "Сохранённый Клиент",
                "email": "saved_user@mail.ru",
                "phone": "+79991112233",
                "password": "SavePass123",
            },
            follow_redirects=False,
        )
        assert reg.status_code == 303
        saved_cookies = reg.cookies
        c1.post(
            "/pets/create",
            data={
                "name": "Тайсон",
                "species": "Собака",
                "breed": "Боксёр",
                "birth_date": "2022-05-05",
                "weight_kg": "24.0",
                "allergies": "Нет",
            },
        )
    app1.state.web_state.app.shutdown()

    # Перезапуск приложения с той же SQLite БД
    app2 = create_web_app(config=cfg, seed_demo=True, use_sqlite=True)
    with TestClient(app2, cookies=saved_cookies) as c2:
        pets_resp = c2.get("/pets")
        assert pets_resp.status_code == 200
        assert "Сохранённый Клиент" in pets_resp.text
        assert "Тайсон" in pets_resp.text
    app2.state.web_state.app.shutdown()


def test_def04_def06_cli_rbac_admin_and_fail_fast(tmp_path: Path, monkeypatch, capsys) -> None:
    """DEF-04 & DEF-06: Fail-Fast проверка прав до формы, выбор владельца ADMIN и пустой get_pet."""
    monkeypatch.setenv("VETCARE_DB_PATH", str(tmp_path / "cli.db"))
    monkeypatch.setenv("VETCARE_LOG_FILE", str(tmp_path / "cli.log"))

    # Вход под врачом -> пункт 4 сразу отклоняется до ввода клички/вида/веса
    inputs = iter([
        "3", "sokolov@vetcare.ru", "vetpass123",
        "4",
        "6",
        # Регистрация владельца, вход админом, выбор владельца 1 в п.4 и просмотр п.7
        "2", "Иван Владелец", "ivan_cli@mail.ru", "+79991110022", "CliPass123",
        "3", "admin@vetcare.ru", "admin123",
        "4", "1", "Кеша", "Попугай", "0.2",
        "7",
        "0",
    ])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))
    assert main(["--interactive", "--db"]) == 0
    out = capsys.readouterr().out
    assert "PERMISSION_DENIED" in out
    assert "Создана карта" in out
    assert "Кеша" in out

    app = VetCareApp(config=AppConfig(log_file=tmp_path / "e.log"))
    with pytest.raises(NotFoundError) as exc_info:
        app.emkp_service.get_pet("")
    assert "  " not in exc_info.value.user_message
    app.shutdown()


def test_def05_strict_email_validation() -> None:
    """DEF-05: отклонение '..' и ведущих/хвостовых дефисов в домене email."""
    assert validate_email_address("user.name+1@clinic-vet.ru") == "user.name+1@clinic-vet.ru"
    for bad in ("petrov..test@-mail.ru", ".ivan@mail.ru", "ivan@mail..ru", "ivan@mail-.ru"):
        with pytest.raises(ValidationError):
            validate_email_address(bad)


def test_future_slot_booking_in_web_rejects_past_date(tmp_path: Path) -> None:
    """Веб-форма записи отклоняет прошлую дату понятным сообщением ошибки."""
    cfg = AppConfig(
        db_path=tmp_path / "past.db",
        log_file=tmp_path / "past.log",
        pbkdf2_iterations=1000,
    )
    app = create_web_app(config=cfg, seed_demo=True, use_sqlite=True)
    with TestClient(app) as client:
        client.post("/auth/demo-login", data={"demo_role": "owner"})
        pets = app.state.web_state.app.emkp_service.search_pets("Барсик", actor_role=UserRole.ADMIN)
        vets = app.state.web_state.app.list_vets()
        yesterday = (date.today() - timedelta(days=1)).isoformat()
        resp = client.post(
            "/appointments/book",
            data={
                "pet_id": pets[0].id,
                "vet_id": vets[0].id,
                "service_id": "srv_primary",
                "slot_date": yesterday,
                "slot_time": "10:00",
            },
            follow_redirects=True,
        )
        assert resp.status_code == 200
        assert "прошедшее время" in resp.text.lower()
    app.state.web_state.app.shutdown()
