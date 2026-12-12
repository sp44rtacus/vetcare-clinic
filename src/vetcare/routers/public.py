"""Публичные страницы, ролевой дашборд главной и JSON API свободных слотов."""

from datetime import date, timedelta

from fastapi import APIRouter, Query, Request
from fastapi.responses import JSONResponse

from vetcare.domain.entities import ACTIVE_SLOT_STATUSES, Appointment, AppointmentStatus, UserRole
from vetcare.domain.exceptions import VetCareError
from vetcare.web.state import WebState, get_current_user, get_web_state, render_page

router = APIRouter(tags=["public"])


def _enrich_short_visit(appt: Appointment, state: WebState) -> dict:
    """Формирует краткую карточку визита для главной страницы."""
    pet = state.app.emkp_service.get_pet(appt.pet_id)
    vet = state.app.auth_service.get_user(appt.vet_id)
    service = state.app.schedule_service.get_service(appt.service_id)
    return {"appt": appt, "pet": pet, "vet": vet, "service": service}


def _build_staff_home_context(user, state: WebState, vets: list) -> dict:
    """Собирает сводку клиники, заявки на подтверждение и очередь врача для главной."""
    appointments = state.app.schedule_service.list_appointments()
    by_status = {st.value: 0 for st in AppointmentStatus}
    for appt in appointments:
        by_status[appt.status.value] += 1
    alerts = state.app.emkp_service.get_upcoming_vaccinations()
    summary = {
        "total_appointments": len(appointments),
        "by_status": by_status,
        "vets_count": len(vets),
        "owners_count": len(state.app.auth_service.list_users_by_role(UserRole.OWNER)),
        "vaccine_alerts": len(alerts),
    }
    pending_visits = (
        [
            _enrich_short_visit(a, state)
            for a in appointments
            if a.status == AppointmentStatus.PENDING
        ]
        if user.role == UserRole.ADMIN
        else []
    )
    vet_visits = (
        [
            _enrich_short_visit(a, state)
            for a in appointments
            if a.vet_id == user.id and a.status in ACTIVE_SLOT_STATUSES
        ]
        if user.role == UserRole.VET
        else []
    )
    return {
        "summary": summary,
        "alerts": alerts,
        "pending_visits": pending_visits,
        "vet_visits": vet_visits,
    }


def _build_owner_home_context(user, state: WebState) -> dict:
    """Собирает питомцев, предстоящие визиты и прививки владельца."""
    my_pets = state.app.emkp_service.list_pets_by_owner(user.id)
    pet_ids = {p.id for p in my_pets}
    all_appts = state.app.schedule_service.list_appointments()
    owner_visits = [
        _enrich_short_visit(a, state)
        for a in all_appts
        if a.pet_id in pet_ids and a.status in ACTIVE_SLOT_STATUSES
    ]
    alerts = state.app.emkp_service.get_upcoming_vaccinations(owner_id=user.id)
    return {"my_pets": my_pets, "owner_visits": owner_visits, "alerts": alerts}


@router.get("/")
def home_page(request: Request):
    """Отображает главную страницу: информацию о клинике, каталог и ролевой дашборд."""
    state = get_web_state(request)
    user = get_current_user(request, state)
    services = state.app.list_services()
    vets = state.app.list_vets()

    ctx: dict = {
        "user": user,
        "active_nav": "home",
        "services": services,
        "vets": vets,
        "summary": None,
        "alerts": [],
        "my_pets": [],
        "owner_visits": [],
        "pending_visits": [],
        "vet_visits": [],
        "tomorrow_iso": (date.today() + timedelta(days=1)).isoformat(),
    }
    if user is not None:
        if user.role in (UserRole.ADMIN, UserRole.VET):
            ctx.update(_build_staff_home_context(user, state, vets))
        elif user.role == UserRole.OWNER:
            ctx.update(_build_owner_home_context(user, state))

    return render_page(request, state, "index.html", ctx)


@router.get("/api/slots")
def api_free_slots(
    request: Request,
    vet_id: str = Query(...),
    target_date: str = Query(...),
) -> JSONResponse:
    """Возвращает JSON со списком свободных слотов врача на дату для динамической формы."""
    state = get_web_state(request)
    try:
        parsed_date = date.fromisoformat(target_date)
        slots = state.app.schedule_service.get_free_slots(vet_id=vet_id, target_date=parsed_date)
    except (ValueError, VetCareError) as exc:
        msg = exc.user_message if isinstance(exc, VetCareError) else "Некорректная дата"
        return JSONResponse({"ok": False, "error": msg, "slots": []}, status_code=400)

    return JSONResponse(
        {
            "ok": True,
            "slots": [
                {"iso": dt.strftime("%H:%M"), "label": dt.strftime("%H:%M")} for dt in slots
            ],
        }
    )
