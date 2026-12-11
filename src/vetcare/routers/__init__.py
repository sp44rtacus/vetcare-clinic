"""Пакет HTTP-роутеров FastAPI для веб-интерфейса VetCare."""

from vetcare.routers import admin, appointments, auth, pets, public

ALL_ROUTERS = (
    public.router,
    auth.router,
    pets.router,
    appointments.router,
    admin.router,
)

__all__ = ["ALL_ROUTERS"]
