"""Маршруты панели персонала и администрирования клиники."""

from fastapi import APIRouter, Form, Request

from vetcare.domain.entities import AppointmentStatus, UserRole
from vetcare.domain.exceptions import VetCareError
from vetcare.web.state import (
    get_current_user,
    get_web_state,
    redirect_with_feedback,
    render_page,
)

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("")
def admin_dashboard(request: Request):
    """Сводка клиники, уведомления о прививках и список персонала."""
    state = get_web_state(request)
    user = get_current_user(request, state)
    if user is None:
        return redirect_with_feedback("/auth/login", err="Для доступа к панели требуется вход.")
    if user.role not in (UserRole.ADMIN, UserRole.VET):
        return render_page(
            request,
            state,
            "error.html",
            {
                "user": user,
                "error_title": "Доступ запрещён (403)",
                "error_message": (
                    "Панель управления клиникой доступна только врачам и администраторам."
                ),
            },
            status_code=403,
        )

    appointments = state.app.schedule_service.list_appointments()
    by_status = {st.value: 0 for st in AppointmentStatus}
    for appt in appointments:
        by_status[appt.status.value] += 1

    vets = state.app.auth_service.list_users_by_role(UserRole.VET)
    admins = state.app.auth_service.list_users_by_role(UserRole.ADMIN)
    owners = state.app.auth_service.list_users_by_role(UserRole.OWNER)
    alerts = state.app.emkp_service.get_upcoming_vaccinations()

    return render_page(
        request,
        state,
        "admin.html",
        {
            "user": user,
            "summary": {
                "total_appointments": len(appointments),
                "by_status": by_status,
                "vets_count": len(vets),
                "owners_count": len(owners),
                "vaccine_alerts": len(alerts),
            },
            "vets": vets,
            "admins": admins,
            "alerts": alerts,
        },
    )


@router.post("/staff")
def create_staff(
    request: Request,
    full_name: str = Form(""),
    email: str = Form(""),
    phone: str = Form(""),
    password: str = Form(""),
    role: str = Form("VET"),
):
    """Регистрирует нового врача или администратора (только ADMIN)."""
    state = get_web_state(request)
    user = get_current_user(request, state)
    if user is None:
        return redirect_with_feedback("/auth/login", err="Требуется авторизация.")
    if user.role != UserRole.ADMIN:
        return redirect_with_feedback(
            "/admin", err="Регистрировать сотрудников может только Администратор."
        )

    try:
        target_role = UserRole(role)
        if target_role not in (UserRole.VET, UserRole.ADMIN):
            return redirect_with_feedback("/admin", err="Допустимы только роли VET или ADMIN.")
        state.app.auth_service.register_user(
            full_name=full_name,
            email=email,
            phone=phone,
            password=password,
            role=target_role,
            actor_role=user.role,
        )
    except (ValueError, VetCareError) as exc:
        msg = exc.user_message if isinstance(exc, VetCareError) else "Некорректные данные роли."
        return redirect_with_feedback("/admin", err=msg)

    return redirect_with_feedback("/admin", msg=f"Сотрудник «{full_name}» ({role}) добавлен.")
