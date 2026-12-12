"""Маршруты электронных медицинских карт питомцев (ЭМКП) и вакцинации."""

from datetime import date

from fastapi import APIRouter, Form, Query, Request

from vetcare.domain.entities import UserRole
from vetcare.domain.exceptions import VetCareError
from vetcare.web.state import (
    get_current_user,
    get_web_state,
    redirect_with_feedback,
    render_page,
)

router = APIRouter(prefix="/pets", tags=["pets"])


def _parse_float_weight(raw: str) -> float:
    return float(raw.strip().replace(",", "."))


@router.get("")
def pets_list(request: Request, q: str = Query("")):
    """Отображает список карт питомцев (свои для OWNER, поиск для персонала)."""
    state = get_web_state(request)
    user = get_current_user(request, state)
    if user is None:
        return redirect_with_feedback("/auth/login", err="Для просмотра ЭМКП выполните вход.")

    if user.role in (UserRole.ADMIN, UserRole.VET):
        pets = state.app.emkp_service.search_pets(query=q, actor_role=user.role)
    else:
        pets = state.app.emkp_service.list_pets_by_owner(user.id)

    owners = state.app.auth_service.list_users_by_role(UserRole.OWNER)
    owner_names = {u.id: u.full_name for u in owners}

    return render_page(
        request,
        state,
        "pets.html",
        {
            "user": user,
            "active_nav": "pets",
            "pets": pets,
            "query": q,
            "owners": owners,
            "owner_names": owner_names,
            "can_create": user.role in (UserRole.OWNER, UserRole.ADMIN),
        },
    )


@router.post("/create")
def create_pet(
    request: Request,
    name: str = Form(""),
    species: str = Form(""),
    breed: str = Form(""),
    birth_date: str = Form(""),
    weight_kg: str = Form(""),
    allergies: str = Form(""),
    owner_id: str = Form(""),
):
    """Создаёт электронную карту питомца."""
    state = get_web_state(request)
    user = get_current_user(request, state)
    if user is None:
        return redirect_with_feedback("/auth/login", err="Требуется авторизация.")

    try:
        parsed_birth = date.fromisoformat(birth_date)
        parsed_weight = _parse_float_weight(weight_kg)
        target_owner = (
            owner_id.strip() if user.role == UserRole.ADMIN and owner_id.strip() else user.id
        )
        pet = state.app.emkp_service.create_pet(
            owner_id=target_owner,
            name=name,
            species=species,
            breed=breed,
            birth_date=parsed_birth,
            weight_kg=parsed_weight,
            actor_id=user.id,
            actor_role=user.role,
            allergies=allergies,
        )
    except ValueError:
        return redirect_with_feedback("/pets", err="Проверьте формат даты рождения и веса (число).")
    except VetCareError as exc:
        return redirect_with_feedback("/pets", err=exc.user_message)

    return redirect_with_feedback(f"/pets/{pet.id}", msg=f"Карта питомца «{pet.name}» создана.")


@router.get("/{pet_id}")
def pet_detail(request: Request, pet_id: str):
    """Детальная страница ЭМКП: анкета, протоколы приёмов и график прививок."""
    state = get_web_state(request)
    user = get_current_user(request, state)
    if user is None:
        return redirect_with_feedback("/auth/login", err="Требуется вход в систему.")

    try:
        history = state.app.emkp_service.get_pet_history(
            pet_id=pet_id, actor_id=user.id, actor_role=user.role
        )
        owner = state.app.auth_service.get_user(history["pet"].owner_id)
    except VetCareError as exc:
        return render_page(
            request,
            state,
            "error.html",
            {"user": user, "error_title": "Карта недоступна", "error_message": exc.user_message},
            status_code=403 if "доступ" in exc.user_message.lower() else 404,
        )

    vets = state.app.auth_service.list_users_by_role(UserRole.VET)
    vet_names = {v.id: v.full_name for v in vets}

    return render_page(
        request,
        state,
        "pet_detail.html",
        {
            "user": user,
            "active_nav": "pets",
            "pet": history["pet"],
            "owner": owner,
            "medical_records": list(reversed(history["medical_records"])),
            "vaccinations": list(reversed(history["vaccinations"])),
            "vet_names": vet_names,
            "can_edit": user.role in (UserRole.OWNER, UserRole.ADMIN),
            "can_vaccinate": user.role == UserRole.VET,
        },
    )


@router.post("/{pet_id}/update")
def update_pet(
    request: Request,
    pet_id: str,
    weight_kg: str = Form(""),
    breed: str = Form(""),
    allergies: str = Form(""),
):
    """Обновляет анкету питомца в ЭМКП."""
    state = get_web_state(request)
    user = get_current_user(request, state)
    if user is None:
        return redirect_with_feedback("/auth/login", err="Требуется авторизация.")

    try:
        parsed_weight = _parse_float_weight(weight_kg) if weight_kg.strip() else None
        state.app.emkp_service.update_pet_info(
            pet_id=pet_id,
            actor_id=user.id,
            actor_role=user.role,
            weight_kg=parsed_weight,
            allergies=allergies,
            breed=breed or None,
        )
    except ValueError:
        return redirect_with_feedback(f"/pets/{pet_id}", err="Некорректное значение веса.")
    except VetCareError as exc:
        return redirect_with_feedback(f"/pets/{pet_id}", err=exc.user_message)

    return redirect_with_feedback(f"/pets/{pet_id}", msg="Данные карты питомца обновлены.")


@router.post("/{pet_id}/vaccinate")
def vaccinate_pet(
    request: Request,
    pet_id: str,
    vaccine_name: str = Form(""),
    batch_series: str = Form(""),
    administered_at: str = Form(""),
    interval_days: str = Form("365"),
):
    """Добавляет запись о вакцинации (только Ветеринарный врач)."""
    state = get_web_state(request)
    user = get_current_user(request, state)
    if user is None:
        return redirect_with_feedback("/auth/login", err="Требуется авторизация.")

    try:
        parsed_date = date.fromisoformat(administered_at)
        parsed_interval = int(interval_days)
        vac = state.app.emkp_service.add_vaccination(
            pet_id=pet_id,
            vet_id=user.id,
            actor_role=user.role,
            vaccine_name=vaccine_name,
            batch_series=batch_series,
            administered_at=parsed_date,
            interval_days=parsed_interval,
        )
    except ValueError:
        return redirect_with_feedback(
            f"/pets/{pet_id}", err="Проверьте дату прививки и интервал (в днях)."
        )
    except VetCareError as exc:
        return redirect_with_feedback(f"/pets/{pet_id}", err=exc.user_message)

    return redirect_with_feedback(
        f"/pets/{pet_id}",
        msg=f"Прививка «{vac.vaccine_name}» добавлена. Срок: {vac.next_due_date.isoformat()}.",
    )
