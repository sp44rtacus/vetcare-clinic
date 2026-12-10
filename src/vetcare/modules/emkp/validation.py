"""Валидаторы и расчётные функции для ЭМКП и календаря вакцинации."""

from datetime import date, datetime, timedelta

from vetcare.domain.exceptions import ValidationError
from vetcare.domain.validators import require_non_empty_string, validate_number_range

MAX_PET_AGE_YEARS = 50
MIN_VACCINATION_YEAR = 1970
MIN_PET_NAME_LEN = 1
MAX_PET_NAME_LEN = 60
MIN_SPECIES_LEN = 2
MAX_SPECIES_LEN = 40
MIN_WEIGHT_KG = 0.01
MAX_WEIGHT_KG = 200.0
DEFAULT_VACCINATION_INTERVAL_DAYS = 365
MIN_VACCINATION_INTERVAL_DAYS = 1
MAX_VACCINATION_INTERVAL_DAYS = 3650
DEFAULT_VACCINE_WARN_DAYS = 14


def _ensure_pure_date(value: object, field_name: str) -> date:
    """Проверяет, что значение является именно date (исключая подкласс datetime)."""
    if not isinstance(value, date) or isinstance(value, datetime):
        raise ValidationError(
            f"Поле «{field_name}» должно быть корректной датой (date), без времени."
        )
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
    clean_name = require_non_empty_string(
        name, "Кличка питомца", min_len=MIN_PET_NAME_LEN, max_len=MAX_PET_NAME_LEN
    )
    clean_species = require_non_empty_string(
        species, "Вид животного", min_len=MIN_SPECIES_LEN, max_len=MAX_SPECIES_LEN
    )
    clean_birth = _ensure_pure_date(birth_date, "Дата рождения питомца")
    if clean_birth > ref_today:
        raise ValidationError("Дата рождения питомца не может быть в будущем.")
    if clean_birth.year < ref_today.year - MAX_PET_AGE_YEARS:
        raise ValidationError(
            f"Дата рождения питомца не может быть раньше {ref_today.year - MAX_PET_AGE_YEARS} года."
        )
    valid_weight = float(
        validate_number_range(weight_kg, "Вес (кг)", min_val=MIN_WEIGHT_KG, max_val=MAX_WEIGHT_KG)
    )
    return clean_name, clean_species, round(valid_weight, 2)


def calculate_next_due_date(
    administered_at: date,
    interval_days: int = DEFAULT_VACCINATION_INTERVAL_DAYS,
    birth_date: date | None = None,
) -> date:
    """Рассчитывает дату следующей плановой ревакцинации с проверкой хронологии."""
    clean_admin_date = _ensure_pure_date(administered_at, "Дата вакцинации")
    if clean_admin_date.year < MIN_VACCINATION_YEAR:
        raise ValidationError(f"Дата вакцинации не может быть раньше {MIN_VACCINATION_YEAR} года.")
    if birth_date is not None and clean_admin_date < birth_date:
        raise ValidationError("Дата вакцинации не может быть раньше даты рождения питомца.")
    days = int(
        validate_number_range(
            interval_days,
            "Интервал ревакцинации (дни)",
            min_val=MIN_VACCINATION_INTERVAL_DAYS,
            max_val=MAX_VACCINATION_INTERVAL_DAYS,
            integer_only=True,
        )
    )
    return clean_admin_date + timedelta(days=days)


def get_vaccination_status(
    next_due_date: date,
    today: date | None = None,
    warn_days: int = DEFAULT_VACCINE_WARN_DAYS,
) -> str:
    """Определяет статус срока прививки: overdue, soon или ok."""
    ref_today = today or date.today()
    if next_due_date < ref_today:
        return "overdue"
    if next_due_date <= ref_today + timedelta(days=warn_days):
        return "soon"
    return "ok"
