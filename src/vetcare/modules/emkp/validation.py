"""Валидаторы и расчётные функции для ЭМКП и календаря вакцинации."""

from datetime import date, timedelta

from vetcare.domain.exceptions import ValidationError
from vetcare.domain.validators import require_non_empty_string, validate_number_range


def validate_pet_input(
    name: str,
    species: str,
    birth_date: date,
    weight_kg: float,
    today: date | None = None,
) -> tuple[str, str, float]:
    """Проверяет корректность параметров электронной карты питомца."""
    ref_today = today or date.today()
    clean_name = require_non_empty_string(name, "Кличка питомца", min_len=1, max_len=60)
    clean_species = require_non_empty_string(species, "Вид животного", min_len=2, max_len=40)
    if not isinstance(birth_date, date):
        raise ValidationError("Дата рождения питомца должна быть корректной датой.")
    if birth_date > ref_today:
        raise ValidationError("Дата рождения питомца не может быть в будущем.")
    valid_weight = float(validate_number_range(weight_kg, "Вес (кг)", min_val=0.01, max_val=200.0))
    return clean_name, clean_species, round(valid_weight, 2)


def calculate_next_due_date(administered_at: date, interval_days: int = 365) -> date:
    """Рассчитывает дату следующей плановой ревакцинации."""
    if not isinstance(administered_at, date):
        raise ValidationError("Дата вакцинации должна быть корректной датой.")
    days = int(validate_number_range(interval_days, "Интервал ревакцинации (дни)", min_val=1, max_val=3650, integer_only=True))
    return administered_at + timedelta(days=days)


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
