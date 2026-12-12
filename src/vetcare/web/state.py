"""Общее состояние веб-приложения, cookie-сессии и помощники отображения."""

from datetime import date, datetime
from urllib.parse import urlencode

from fastapi import Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from vetcare.app import VetCareApp
from vetcare.domain.entities import AppointmentStatus, User, UserRole
from vetcare.domain.exceptions import NotFoundError, PermissionDeniedError

SESSION_COOKIE_NAME = "vetcare_session"

ROLE_LABELS: dict[UserRole, str] = {
    UserRole.ADMIN: "Администратор",
    UserRole.VET: "Ветеринарный врач",
    UserRole.OWNER: "Владелец питомца",
    UserRole.GUEST: "Гость",
}

STATUS_LABELS: dict[AppointmentStatus, str] = {
    AppointmentStatus.PENDING: "Ожидает подтверждения",
    AppointmentStatus.CONFIRMED: "Подтверждена",
    AppointmentStatus.IN_PROGRESS: "Идёт приём",
    AppointmentStatus.COMPLETED: "Завершена",
    AppointmentStatus.CANCELLED: "Отменена",
    AppointmentStatus.NO_SHOW: "Неявка",
}

STATUS_BADGES: dict[AppointmentStatus, str] = {
    AppointmentStatus.PENDING: "badge-amber",
    AppointmentStatus.CONFIRMED: "badge-blue",
    AppointmentStatus.IN_PROGRESS: "badge-purple",
    AppointmentStatus.COMPLETED: "badge-green",
    AppointmentStatus.CANCELLED: "badge-muted",
    AppointmentStatus.NO_SHOW: "badge-red",
}

VACCINE_STATUS_LABELS: dict[str, str] = {
    "ok": "В норме",
    "soon": "Скоро ревакцинация",
    "overdue": "Просрочена",
}

VACCINE_BADGES: dict[str, str] = {
    "ok": "badge-green",
    "soon": "badge-amber",
    "overdue": "badge-red",
}

VET_PROFILES: dict[str, dict[str, str]] = {
    "sokolov@vetcare.ru": {
        "specialty": "Терапевт, УЗИ-диагност",
        "room": "Каб. 101",
        "experience": "Стаж 9 лет",
    },
    "orlova@vetcare.ru": {
        "specialty": "Хирург, вакцинация",
        "room": "Каб. 102",
        "experience": "Стаж 7 лет",
    },
}


def get_vet_profile(email: str) -> dict[str, str]:
    """Возвращает специализацию, кабинет и стаж врача для карточек UI."""
    return VET_PROFILES.get(
        email.lower(),
        {
            "specialty": "Ветеринарный врач-терапевт",
            "room": "Каб. 103",
            "experience": "Приём 09:00–20:00",
        },
    )


class WebState:
    """Контейнер сервисов и шаблонизатора для веб-обработчиков FastAPI."""

    def __init__(self, vet_app: VetCareApp, templates: Jinja2Templates) -> None:
        self.app = vet_app
        self.templates = templates


def get_web_state(request: Request) -> WebState:
    """Возвращает WebState из app.state."""
    return request.app.state.web_state


def get_current_user(request: Request, state: WebState) -> User | None:
    """Извлекает текущего пользователя по cookie-токену без мутации CLI-контекста."""
    token = request.cookies.get(SESSION_COOKIE_NAME)
    if not token:
        return None
    if not state.app.auth_service.is_session_valid(token):
        return None
    try:
        session = state.app.auth_service.get_session(token)
        return state.app.auth_service.get_user(session.user_id)
    except (PermissionDeniedError, NotFoundError):
        return None


def redirect_with_feedback(
    url: str,
    *,
    msg: str | None = None,
    err: str | None = None,
    status_code: int = 303,
) -> RedirectResponse:
    """Формирует PRG-редирект с сообщением об успехе или ошибке в query string."""
    params: dict[str, str] = {}
    if msg:
        params["msg"] = msg
    if err:
        params["err"] = err
    target = f"{url}?{urlencode(params)}" if params else url
    return RedirectResponse(url=target, status_code=status_code)


def render_page(
    request: Request,
    state: WebState,
    template_name: str,
    context: dict,
    *,
    status_code: int = 200,
):
    """Рендерит HTML-страницу с базовым контекстом пользователя, сообщений и словарей."""
    user = context.get("user")
    if user is None:
        user = get_current_user(request, state)

    base_ctx = {
        "request": request,
        "user": user,
        "active_nav": "",
        "role_labels": ROLE_LABELS,
        "status_labels": STATUS_LABELS,
        "status_badges": STATUS_BADGES,
        "vaccine_labels": VACCINE_STATUS_LABELS,
        "vaccine_badges": VACCINE_BADGES,
        "get_vet_profile": get_vet_profile,
        "msg": request.query_params.get("msg", ""),
        "err": context.get("err_override") or request.query_params.get("err", ""),
        "today_iso": date.today().isoformat(),
        "now_year": datetime.now().year,
    }
    base_ctx.update(context)
    return state.templates.TemplateResponse(
        request, template_name, base_ctx, status_code=status_code
    )
