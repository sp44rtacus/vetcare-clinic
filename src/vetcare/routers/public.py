"""Публичные страницы, дашборд главной и JSON API свободных слотов."""

from datetime import date, timedelta

from fastapi import APIRouter, Query, Request
from fastapi.responses import JSONResponse

from vetcare.domain.entities import AppointmentStatus, UserRole
from vetcare.domain.exceptions import VetCareError
from vetcare.web.state import get_current_user, get_web_state, render_page

router = APIRouter(tags=["public"])


@router.get("/")
def home_page(request: Request):
    """Отображает главную страницу: каталог клиники, врачи и персональную сводку."""
    state = get_web_state(request)
    user = get_current_user(request, state)
    services = state.app.list_services()
    vets = state.app.list_vets()

    summary = None
    alerts = []
    my_pets = []
    if user is not None:
        if user.role in (UserRole.ADMIN, UserRole.VET):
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
        elif user.role == UserRole.OWNER:
            my_pets = state.app.emkp_service.list_pets_by_owner(user.id)
            alerts = state.app.emkp_service.get_upcoming_vaccinations(owner_id=user.id)

    return render_page(
        request,
        state,
        "index.html",
        {
            "user": user,
            "services": services,
            "vets": vets,
            "summary": summary,
            "alerts": alerts,
            "my_pets": my_pets,
            "tomorrow_iso": (date.today() + timedelta(days=1)).isoformat(),
        },
    )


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
