"""Маршруты аутентификации, регистрации и быстрого демо-входа."""

from fastapi import APIRouter, Form, Request
from fastapi.responses import RedirectResponse

from vetcare.domain.entities import UserRole
from vetcare.domain.exceptions import VetCareError
from vetcare.web.state import (
    SESSION_COOKIE_NAME,
    get_web_state,
    redirect_with_feedback,
    render_page,
)

router = APIRouter(prefix="/auth", tags=["auth"])

DEMO_CREDENTIALS: dict[str, tuple[str, str]] = {
    "owner": ("petrov@vetcare.ru", "owner123"),
    "vet": ("sokolov@vetcare.ru", "vetpass123"),
    "admin": ("admin@vetcare.ru", "admin123"),
}


def _set_auth_cookie(response: RedirectResponse, token: str) -> RedirectResponse:
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=token,
        httponly=True,
        samesite="lax",
    )
    return response


@router.get("/login")
def login_page(request: Request):
    """Страница входа в систему и быстрого демо-переключения ролей."""
    state = get_web_state(request)
    return render_page(request, state, "login.html", {"active_nav": "login"})


@router.post("/login")
def login_submit(
    request: Request,
    email: str = Form(""),
    password: str = Form(""),
):
    """Проверяет логин/пароль и устанавливает cookie-сессию."""
    state = get_web_state(request)
    try:
        session = state.app.auth_service.authenticate(
            email, password, ttl_minutes=state.app.config.session_ttl_minutes
        )
    except VetCareError as exc:
        return render_page(
            request,
            state,
            "login.html",
            {"err_override": exc.user_message, "last_email": email, "active_nav": "login"},
            status_code=400,
        )

    resp = redirect_with_feedback("/", msg="Вход выполнен успешно.")
    return _set_auth_cookie(resp, session.token)


@router.post("/demo-login")
def demo_login(request: Request, demo_role: str = Form("owner")):
    """Выполняет вход в одну из предустановленных демонстрационных ролей."""
    state = get_web_state(request)
    creds = DEMO_CREDENTIALS.get(demo_role)
    if creds is None:
        return redirect_with_feedback("/auth/login", err="Неизвестная демо-роль.")
    try:
        session = state.app.auth_service.authenticate(
            creds[0], creds[1], ttl_minutes=state.app.config.session_ttl_minutes
        )
    except VetCareError as exc:
        return redirect_with_feedback("/auth/login", err=exc.user_message)

    resp = redirect_with_feedback("/", msg=f"Вы вошли в демо-профиль ({creds[0]}).")
    return _set_auth_cookie(resp, session.token)


@router.get("/register")
def register_page(request: Request):
    """Страница регистрации нового владельца питомца."""
    state = get_web_state(request)
    return render_page(request, state, "register.html", {"active_nav": "register"})


@router.post("/register")
def register_submit(
    request: Request,
    full_name: str = Form(""),
    email: str = Form(""),
    phone: str = Form(""),
    password: str = Form(""),
):
    """Создаёт учётную запись владельца и сразу авторизует пользователя."""
    state = get_web_state(request)
    try:
        state.app.auth_service.register_user(
            full_name=full_name,
            email=email,
            phone=phone,
            password=password,
            role=UserRole.OWNER,
            actor_role=UserRole.GUEST,
        )
        session = state.app.auth_service.authenticate(
            email, password, ttl_minutes=state.app.config.session_ttl_minutes
        )
    except VetCareError as exc:
        return render_page(
            request,
            state,
            "register.html",
            {
                "err_override": exc.user_message,
                "form_data": {"full_name": full_name, "email": email, "phone": phone},
            },
            status_code=400,
        )

    resp = redirect_with_feedback("/pets", msg="Регистрация завершена! Добро пожаловать в VetCare.")
    return _set_auth_cookie(resp, session.token)


@router.post("/logout")
@router.get("/logout")
def logout_action(request: Request):
    """Завершает cookie-сессию пользователя."""
    state = get_web_state(request)
    token = request.cookies.get(SESSION_COOKIE_NAME)
    if token:
        state.app.auth_service.logout(token)
    resp = redirect_with_feedback("/", msg="Вы вышли из системы.")
    resp.delete_cookie(SESSION_COOKIE_NAME)
    return resp
