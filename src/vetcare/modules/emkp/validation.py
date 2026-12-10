"""Валидаторы и расчётные функции для ЭМКП и календаря вакцинации."""

from datetime import date, datetime, timedelta

from vetcare.domain.exceptions import ValidationError
from vetcare.domain.validators import require_non_empty_string, validate_number_range


MAX_PET_AGE_YEARS = 50
MIN_VACCINATION_YEAR = 1970


def _ensure_pure_date(value: object, field_name: str) -> date:
    """Проверяет, что значение является именно date (исключая подкласс datetime)."""
    if not isinstance(value, date) or isinstance(value, datetime):
        raise ValidationError(f"Поле «{field_name}» должно быть корректной датой (date), без времени.")
    return value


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
    clean_birth = _ensure_pure_date(birth_date, "Дата рождения питомца")
    if clean_birth > ref_today:
        raise ValidationError("Дата рождения питомца не может быть в будущем.")
    if clean_birth.year < ref_today.year - MAX_PET_AGE_YEARS:
        raise ValidationError(
            f"Дата рождения питомца не может быть раньше {ref_today.year - MAX_PET_AGE_YEARS} года."
        )
    valid_weight = float(validate_number_range(weight_kg, "Вес (кг)", min_val=0.01, max_val=200.0))
    return clean_name, clean_species, round(valid_weight, 2)


def calculate_next_due_date(
    administered_at: date,
    interval_days: int = 365,
    birth_date: date | None = None,
) -> date:
    """Рассчитывает дату следующей плановой ревакцинации с проверкой хронологии."""
    clean_admin_date = _ensure_pure_date(administered_at, "Дата вакцинации")
    if clean_admin_date.year < MIN_VACCINATION_YEAR:
        raise ValidationError(f"Дата вакцинации не может быть раньше {MIN_VACCINATION_YEAR} года.")
    if birth_date is not None and clean_admin_date < birth_date:
        raise ValidationError("Дата вакцинации не может быть раньше даты рождения питомца.")
    days = int(validate_number_range(interval_days, "Интервал ревакцинации (дни)", min_val=1, max_val=3650, integer_only=True))
    return clean_admin_date + timedelta(days=days)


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
