"""Интеграционные HTTP-тесты веб-интерфейса VetCare (FastAPI + Jinja2)."""

from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient

from config.settings import AppConfig
from vetcare.web.app_factory import create_web_app


@pytest.fixture()
def client(tmp_path):
    """Создаёт изолированный TestClient веб-приложения с демо-данными."""
    cfg = AppConfig(
        db_path=tmp_path / "web_test.db",
        log_file=tmp_path / "web_test.log",
        pbkdf2_iterations=1000,
    )
    app = create_web_app(config=cfg, seed_demo=True, use_sqlite=True)
    with TestClient(app) as test_client:
        yield test_client
    app.state.web_state.app.shutdown()


def test_public_home_and_static_assets(client: TestClient) -> None:
    resp = client.get("/")
    assert resp.status_code == 200
    assert "Ветеринарная клиника VetCare" in resp.text
    assert "Первичный осмотр ветеринара" in resp.text
    assert "Соколов Игорь Дмитриевич" in resp.text

    css_resp = client.get("/static/css/style.css")
    assert css_resp.status_code == 200
    js_resp = client.get("/static/js/app.js")
    assert js_resp.status_code == 200


def test_api_slots_returns_available_times_and_validates_date(client: TestClient) -> None:
    vets = client.app.state.web_state.app.list_vets()
    target = (date.today() + timedelta(days=2)).isoformat()

    resp = client.get(f"/api/slots?vet_id={vets[0].id}&target_date={target}")
    assert resp.status_code == 200
    payload = resp.json()
    assert payload["ok"] is True
    assert len(payload["slots"]) == 22

    bad = client.get(f"/api/slots?vet_id={vets[0].id}&target_date=not-a-date")
    assert bad.status_code == 400
    assert bad.json()["ok"] is False


def test_register_and_login_flow(client: TestClient) -> None:
    reg = client.post(
        "/auth/register",
        data={
            "full_name": "Иванов Пётр Сергеевич",
            "email": "ivanov@test.ru",
            "phone": "+79997778899",
            "password": "MyPassword123",
        },
        follow_redirects=False,
    )
    assert reg.status_code == 303
    assert "vetcare_session" in reg.cookies

    pets_page = client.get("/pets")
    assert pets_page.status_code == 200
    assert "Иванов Пётр Сергеевич" in pets_page.text

    client.get("/auth/logout")
    bad_login = client.post(
        "/auth/login",
        data={"email": "ivanov@test.ru", "password": "wrong-password"},
    )
    assert bad_login.status_code == 400
    assert "Неверный" in bad_login.text or "пароль" in bad_login.text.lower()


def test_owner_creates_pet_books_slot_and_hits_conflict(client: TestClient) -> None:
    demo = client.post("/auth/demo-login", data={"demo_role": "owner"}, follow_redirects=True)
    assert demo.status_code == 200
    assert "Барсик" in demo.text

    create_pet = client.post(
        "/pets/create",
        data={
            "name": "Снежок",
            "species": "Кот",
            "breed": "Сибирский",
            "birth_date": "2024-02-01",
            "weight_kg": "3,8",
            "allergies": "Нет",
        },
        follow_redirects=True,
    )
    assert create_pet.status_code == 200
    assert "Электронная карта: Снежок" in create_pet.text

    vets = client.app.state.web_state.app.list_vets()
    pets = client.app.state.web_state.app.emkp_service.search_pets("Снежок", actor_role="ADMIN")
    assert len(pets) == 1
    visit_day = (date.today() + timedelta(days=3)).isoformat()

    book_ok = client.post(
        "/appointments/book",
        data={
            "pet_id": pets[0].id,
            "vet_id": vets[0].id,
            "service_id": "srv_primary",
            "slot_date": visit_day,
            "slot_time": "12:00",
            "notes": "Первичный осмотр",
        },
        follow_redirects=True,
    )
    assert book_ok.status_code == 200
    assert "12:00" in book_ok.text

    conflict = client.post(
        "/appointments/book",
        data={
            "pet_id": pets[0].id,
            "vet_id": vets[0].id,
            "service_id": "srv_primary",
            "slot_date": visit_day,
            "slot_time": "12:00",
            "notes": "Дубль слота",
        },
        follow_redirects=True,
    )
    assert conflict.status_code == 200
    assert "уже занят" in conflict.text.lower() or "слот" in conflict.text.lower()


def test_rbac_blocks_owner_from_admin_and_allows_vet_workflow(client: TestClient) -> None:
    client.post("/auth/demo-login", data={"demo_role": "owner"})
    forbidden = client.get("/admin")
    assert forbidden.status_code == 403

    # Администратор подтверждает визит
    client.post("/auth/demo-login", data={"demo_role": "admin"})
    admin_page = client.get("/admin")
    assert admin_page.status_code == 200
    assert "Панель клиники" in admin_page.text or "Персонал клиники" in admin_page.text

    appts = client.app.state.web_state.app.schedule_service.list_appointments()
    pending = [a for a in appts if a.status.value == "PENDING"][0]

    conf = client.post(f"/appointments/{pending.id}/confirm", follow_redirects=True)
    assert conf.status_code == 200
    assert "подтверждена" in conf.text

    # Врач начинает, завершает приём и делает прививку
    client.post("/auth/demo-login", data={"demo_role": "vet"})
    start = client.post(f"/appointments/{pending.id}/start", follow_redirects=True)
    assert start.status_code == 200
    assert "начат" in start.text

    done = client.post(
        f"/appointments/{pending.id}/complete",
        data={
            "complaints": "Осмотр после корма",
            "diagnosis": "Здоров",
            "prescriptions": "Вода и режим",
        },
        follow_redirects=True,
    )
    assert done.status_code == 200
    assert "Протокол осмотра сохранён" in done.text
    assert "Здоров" in done.text

    vac = client.post(
        f"/pets/{pending.pet_id}/vaccinate",
        data={
            "vaccine_name": "Вангард Плюс",
            "batch_series": "VG-2026",
            "administered_at": date.today().isoformat(),
            "interval_days": "365",
        },
        follow_redirects=True,
    )
    assert vac.status_code == 200
    assert "Вангард Плюс" in vac.text


def test_role_specific_ui_hides_booking_for_staff_and_admin_adds_service(
    client: TestClient,
) -> None:
    # На главной больше услуг и информации о клинике
    home = client.get("/")
    assert home.status_code == 200
    assert "УЗИ и экспресс-диагностика" in home.text
    assert "Терапевт, УЗИ-диагност" in home.text

    # Владелец видит форму записи, но не видит фильтров регистратуры
    client.post("/auth/demo-login", data={"demo_role": "owner"})
    owner_appts = client.get("/appointments")
    assert "Онлайн-запись к специалисту" in owner_appts.text
    assert "Все врачи" not in owner_appts.text

    # Администратор НЕ видит форму онлайн-записи, но может добавить новую услугу
    client.post("/auth/demo-login", data={"demo_role": "admin"})
    admin_appts = client.get("/appointments")
    assert "Онлайн-запись к специалисту" not in admin_appts.text
    assert "Регистратура: журнал записей клиники" in admin_appts.text

    add_srv = client.post(
        "/admin/services",
        data={"title": "Кардиограмма (ЭКГ) питомца", "price": "1950.00"},
        follow_redirects=True,
    )
    assert add_srv.status_code == 200
    assert "Кардиограмма (ЭКГ) питомца" in add_srv.text

    # Врач НЕ видит форму онлайн-записи, а видит только очередь своих приёмов
    client.post("/auth/demo-login", data={"demo_role": "vet"})
    vet_appts = client.get("/appointments")
    assert "Онлайн-запись к специалисту" not in vet_appts.text
    assert "Очередь моих приёмов" in vet_appts.text
