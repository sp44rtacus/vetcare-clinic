"""Маршруты расписания, выбора свободных слотов и жизненного цикла визита."""

from datetime import date, datetime, time, timedelta

from fastapi import APIRouter, Form, Query, Request

from vetcare.domain.entities import Appointment, AppointmentStatus, User, UserRole
from vetcare.domain.exceptions import VetCareError
from vetcare.web.state import (
    WebState,
    get_current_user,
    get_web_state,
    redirect_with_feedback,
    render_page,
)

router = APIRouter(prefix="/appointments", tags=["appointments"])


def _build_appointment_row(appt: Appointment, user: User, state: WebState) -> dict:
    """Обогащает запись на приём названиями питомца, врача, услуги и правами кнопок."""
    pet = state.app.emkp_service.get_pet(appt.pet_id)
    owner = state.app.auth_service.get_user(pet.owner_id)
    vet = state.app.auth_service.get_user(appt.vet_id)
    service = state.app.schedule_service.get_service(appt.service_id)

    is_pending = appt.status == AppointmentStatus.PENDING
    is_confirmed = appt.status == AppointmentStatus.CONFIRMED
    is_in_progress = appt.status == AppointmentStatus.IN_PROGRESS

    return {
        "appt": appt,
        "pet": pet,
        "owner": owner,
        "vet": vet,
        "service": service,
        "can_confirm": user.role == UserRole.ADMIN and is_pending,
        "can_reschedule": user.role == UserRole.ADMIN and is_confirmed,
        "can_no_show": user.role in (UserRole.ADMIN, UserRole.VET) and is_confirmed,
        "can_start": user.role == UserRole.VET and is_confirmed and appt.vet_id == user.id,
        "can_complete": user.role == UserRole.VET and is_in_progress and appt.vet_id == user.id,
        "can_cancel": (is_pending or is_confirmed)
        and (
            user.role == UserRole.ADMIN
            or (user.role == UserRole.OWNER and pet.owner_id == user.id)
        ),
    }


def _filter_appointments_for_user(
    state: WebState,
    user: User,
    vet_filter: str,
    date_filter: date | None,
    status_filter: AppointmentStatus | None,
) -> list[dict]:
    """Возвращает отфильтрованный список записей в рамках прав доступа пользователя."""
    raw = state.app.schedule_service.list_appointments(
        vet_id=vet_filter or None,
        target_date=date_filter,
        status=status_filter,
    )
    rows: list[dict] = []
    for appt in raw:
        pet = state.app.emkp_service.get_pet(appt.pet_id)
        if user.role == UserRole.OWNER and pet.owner_id != user.id:
            continue
        if user.role == UserRole.VET and not vet_filter and appt.vet_id != user.id:
            continue
        rows.append(_build_appointment_row(appt, user, state))
    return rows


def _parse_optional_status(raw: str) -> AppointmentStatus | None:
    if not raw.strip():
        return None
    try:
        return AppointmentStatus(raw.strip())
    except ValueError:
        return None


def _parse_optional_date(raw: str) -> date | None:
    if not raw.strip():
        return None
    return date.fromisoformat(raw.strip())


def _parse_slot_datetime(day_str: str, time_str: str) -> datetime:
    d = date.fromisoformat(day_str.strip())
    parts = time_str.strip().split(":")
    if len(parts) != 2:
        raise ValueError("Invalid time")
    t = time(int(parts[0]), int(parts[1]))
    return datetime.combine(d, t)


@router.get("")
def appointments_page(
    request: Request,
    vet_id: str = Query(""),
    filter_date: str = Query(""),
    status_filter: str = Query(""),
    book_vet_id: str = Query(""),
    book_date: str = Query(""),
):
    """Страница расписания, онлайн-записи (OWNER) и рабочего стола приёмов (VET/ADMIN)."""
    state = get_web_state(request)
    user = get_current_user(request, state)
    if user is None:
        return redirect_with_feedback(
            "/auth/login", err="Для записи и просмотра приёмов войдите в систему."
        )

    vets = state.app.list_vets()
    services = state.app.list_services()
    is_owner = user.role == UserRole.OWNER
    pets = state.app.emkp_service.list_pets_by_owner(user.id) if is_owner else []

    try:
        parsed_filter_date = _parse_optional_date(filter_date)
    except ValueError:
        parsed_filter_date = None
    parsed_status = _parse_optional_status(status_filter)

    selected_vet = book_vet_id or (vets[0].id if vets else "")
    default_book_day = date.today() + timedelta(days=1)
    try:
        parsed_book_date = _parse_optional_date(book_date) or default_book_day
    except ValueError:
        parsed_book_date = default_book_day

    free_slots = (
        state.app.schedule_service.get_free_slots(selected_vet, parsed_book_date)
        if is_owner and selected_vet
        else []
    )
    rows = _filter_appointments_for_user(
        state, user, "" if is_owner else vet_id, parsed_filter_date, parsed_status
    )

    return render_page(
        request,
        state,
        "appointments.html",
        {
            "user": user,
            "active_nav": "appointments",
            "rows": rows,
            "vets": vets,
            "services": services,
            "pets": pets,
            "vet_filter": vet_id,
            "date_filter": filter_date,
            "status_filter": status_filter,
            "all_statuses": list(AppointmentStatus),
            "selected_vet": selected_vet,
            "book_date": parsed_book_date.isoformat(),
            "free_slots": [dt.strftime("%H:%M") for dt in free_slots],
            "can_book": is_owner,
        },
    )


@router.post("/book")
def book_appointment(
    request: Request,
    pet_id: str = Form(""),
    vet_id: str = Form(""),
    service_id: str = Form(""),
    slot_date: str = Form(""),
    slot_time: str = Form(""),
    notes: str = Form(""),
):
    """Бронирует свободный слот приёма."""
    state = get_web_state(request)
    user = get_current_user(request, state)
    if user is None:
        return redirect_with_feedback("/auth/login", err="Требуется авторизация.")

    try:
        scheduled_at = _parse_slot_datetime(slot_date, slot_time)
        appt = state.app.schedule_service.book_appointment(
            pet_id=pet_id,
            vet_id=vet_id,
            service_id=service_id,
            scheduled_at=scheduled_at,
            actor_id=user.id,
            actor_role=user.role,
            notes=notes,
        )
    except ValueError:
        return redirect_with_feedback("/appointments", err="Укажите корректную дату и время слота.")
    except VetCareError as exc:
        return redirect_with_feedback("/appointments", err=exc.user_message)

    return redirect_with_feedback(
        "/appointments",
        msg=f"Запись [{appt.id}] на {scheduled_at.strftime('%d.%m.%Y %H:%M')} создана.",
    )


@router.post("/{appt_id}/confirm")
def confirm_appointment(request: Request, appt_id: str):
    """Подтверждает запись (Администратор)."""
    state = get_web_state(request)
    user = get_current_user(request, state)
    if user is None:
        return redirect_with_feedback("/auth/login", err="Требуется авторизация.")
    try:
        state.app.schedule_service.confirm_appointment(appt_id, actor_role=user.role)
    except VetCareError as exc:
        return redirect_with_feedback("/appointments", err=exc.user_message)
    return redirect_with_feedback("/appointments", msg=f"Запись [{appt_id}] подтверждена.")


@router.post("/{appt_id}/reschedule")
def reschedule_appointment(
    request: Request,
    appt_id: str,
    new_date: str = Form(""),
    new_time: str = Form(""),
):
    """Переносит подтверждённую запись на новое время (Администратор)."""
    state = get_web_state(request)
    user = get_current_user(request, state)
    if user is None:
        return redirect_with_feedback("/auth/login", err="Требуется авторизация.")
    try:
        new_dt = _parse_slot_datetime(new_date, new_time)
        state.app.schedule_service.reschedule_appointment(
            appointment_id=appt_id, new_dt=new_dt, actor_role=user.role
        )
    except ValueError:
        return redirect_with_feedback("/appointments", err="Некорректная новая дата или время.")
    except VetCareError as exc:
        return redirect_with_feedback("/appointments", err=exc.user_message)
    return redirect_with_feedback(
        "/appointments",
        msg=f"Запись [{appt_id}] перенесена на {new_dt.strftime('%d.%m.%Y %H:%M')}.",
    )


@router.post("/{appt_id}/cancel")
def cancel_appointment(request: Request, appt_id: str):
    """Отменяет запись на приём."""
    state = get_web_state(request)
    user = get_current_user(request, state)
    if user is None:
        return redirect_with_feedback("/auth/login", err="Требуется авторизация.")
    try:
        state.app.schedule_service.cancel_appointment(
            appointment_id=appt_id, actor_id=user.id, actor_role=user.role
        )
    except VetCareError as exc:
        return redirect_with_feedback("/appointments", err=exc.user_message)
    return redirect_with_feedback("/appointments", msg=f"Запись [{appt_id}] отменена.")


@router.post("/{appt_id}/no-show")
def mark_no_show(request: Request, appt_id: str):
    """Отмечает неявку клиента на приём."""
    state = get_web_state(request)
    user = get_current_user(request, state)
    if user is None:
        return redirect_with_feedback("/auth/login", err="Требуется авторизация.")
    try:
        state.app.schedule_service.mark_no_show(appt_id, actor_role=user.role)
    except VetCareError as exc:
        return redirect_with_feedback("/appointments", err=exc.user_message)
    return redirect_with_feedback("/appointments", msg=f"Для записи [{appt_id}] отмечена неявка.")


@router.post("/{appt_id}/start")
def start_visit(request: Request, appt_id: str):
    """Переводит подтверждённую запись в статус приёма (Врач)."""
    state = get_web_state(request)
    user = get_current_user(request, state)
    if user is None:
        return redirect_with_feedback("/auth/login", err="Требуется авторизация.")
    try:
        state.app.schedule_service.start_visit(
            appointment_id=appt_id, vet_id=user.id, actor_role=user.role
        )
    except VetCareError as exc:
        return redirect_with_feedback("/appointments", err=exc.user_message)
    return redirect_with_feedback("/appointments", msg=f"Приём по записи [{appt_id}] начат.")


@router.post("/{appt_id}/complete")
def complete_visit(
    request: Request,
    appt_id: str,
    complaints: str = Form(""),
    diagnosis: str = Form(""),
    prescriptions: str = Form(""),
):
    """Завершает приём и сохраняет протокол в ЭМКП (Врач)."""
    state = get_web_state(request)
    user = get_current_user(request, state)
    if user is None:
        return redirect_with_feedback("/auth/login", err="Требуется авторизация.")
    try:
        appt, _ = state.app.schedule_service.complete_visit(
            appointment_id=appt_id,
            vet_id=user.id,
            actor_role=user.role,
            complaints=complaints,
            diagnosis=diagnosis,
            prescriptions=prescriptions,
        )
    except VetCareError as exc:
        return redirect_with_feedback("/appointments", err=exc.user_message)
    return redirect_with_feedback(
        f"/pets/{appt.pet_id}",
        msg="Приём завершён! Протокол осмотра сохранён в электронной карте питомца.",
    )
