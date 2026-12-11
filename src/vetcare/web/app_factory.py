"""Фабрика FastAPI-приложения и сборка веб-слоя VetCare."""

from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from config.settings import AppConfig, load_config
from vetcare.app import VetCareApp
from vetcare.routers import ALL_ROUTERS
from vetcare.web.seed import seed_web_demo_data
from vetcare.web.state import WebState

VETCARE_DIR = Path(__file__).resolve().parent.parent
TEMPLATES_DIR = VETCARE_DIR / "templates"
STATIC_DIR = VETCARE_DIR / "static"


def create_web_app(
    vet_app: VetCareApp | None = None,
    *,
    config: AppConfig | None = None,
    seed_demo: bool = True,
    use_sqlite: bool = True,
) -> FastAPI:
    """Создаёт и настраивает экземпляр FastAPI поверх ядра VetCareApp."""
    core = vet_app or VetCareApp(config=config or load_config(), use_sqlite=use_sqlite)
    if seed_demo:
        seed_web_demo_data(core)

    fastapi_app = FastAPI(
        title="VetCare — Информационная система ветеринарной клиники",
        version="1.0.0",
        description="Веб-интерфейс записи на приём, ЭМКП и графика вакцинаций",
    )
    templates = Jinja2Templates(directory=str(TEMPLATES_DIR))
    fastapi_app.state.web_state = WebState(vet_app=core, templates=templates)
    fastapi_app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

    for router in ALL_ROUTERS:
        fastapi_app.include_router(router)

    return fastapi_app
