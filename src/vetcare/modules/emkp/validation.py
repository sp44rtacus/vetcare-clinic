"""Валидаторы и расчётные функции для ЭМКП и календаря вакцинации."""

from datetime import date, timedelta
import math

from vetcare.domain.exceptions import ValidationError


def validate_pet_input(
    name: str,
    species: str,
    birth_date: date,
    weight_kg: float,
    today: date | None = None,
) -> None:
    """Проверяет корректность параметров электронной карты питомца."""
    ref_today = today or date.today()
    if not isinstance(name, str) or not name.strip():
        raise ValidationError("Кличка питомца не может быть пустой.")
    if not isinstance(species, str) or not species.strip():
        raise ValidationError("Вид животного обязателен для заполнения.")
    if birth_date > ref_today:
        raise ValidationError("Дата рождения питомца не может быть в будущем.")
    if (
        isinstance(weight_kg, bool)
        or not isinstance(weight_kg, (int, float))
        or not math.isfinite(weight_kg)
    ):
        raise ValidationError("Вес питомца должен быть конечным положительным числом.")
    if weight_kg <= 0 or weight_kg > 200:
        raise ValidationError("Вес питомца должен быть в диапазоне от 0.01 до 200 кг.")


def calculate_next_due_date(administered_at: date, interval_days: int = 365) -> date:
    """Рассчитывает дату следующей плановой ревакцинации."""
    if isinstance(interval_days, bool) or not isinstance(interval_days, int) or interval_days <= 0:
        raise ValidationError("Интервал ревакцинации должен быть положительным целым числом дней.")
    return administered_at + timedelta(days=interval_days)


def get_vaccination_status(
    next_due_date: date,
    today: date | None = None,
    warn_days: int = 14,
) -> str:
    """Определяет статус срока прививки: overdue, soon или ok."""
    ref_today = today or date.today()
    if next_due_date < ref_today:
        return "overdue"
    if next_due_date <= ref_today + timedelta(days=warn_days):
        return "soon"
    return "ok"
