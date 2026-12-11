"""Генерация и фильтрация временных слотов ветеринарных врачей."""

from datetime import date, datetime, time, timedelta

from vetcare.domain.exceptions import ValidationError


def generate_daily_slots(
    target_date: date,
    start_hour: int = 9,
    end_hour: int = 20,
    slot_minutes: int = 30,
) -> list[datetime]:
    """Формирует список всех временных слотов врача на указанную дату."""
    if start_hour >= end_hour or slot_minutes <= 0:
        raise ValidationError("Некорректные параметры рабочего графика врача.")
    current = datetime.combine(target_date, time(hour=start_hour, minute=0))
    end_dt = datetime.combine(target_date, time(hour=end_hour, minute=0))
    step = timedelta(minutes=slot_minutes)
    slots: list[datetime] = []
    while current < end_dt:
        slots.append(current)
        current += step
    return slots


def filter_free_slots(
    all_slots: list[datetime],
    occupied_datetimes: set[datetime],
    *,
    min_dt: datetime | None = None,
) -> list[datetime]:
    """Исключает занятые (и при необходимости уже прошедшие) слоты из расписания врача."""
    return [
        slot
        for slot in all_slots
        if slot not in occupied_datetimes and (min_dt is None or slot > min_dt)
    ]


def is_valid_slot(
    scheduled_at: datetime,
    start_hour: int = 9,
    end_hour: int = 20,
    slot_minutes: int = 30,
) -> bool:
    """Проверяет попадание времени приёма в рабочий график и сетку слотов."""
    if scheduled_at.second != 0 or scheduled_at.microsecond != 0:
        return False
    start_dt = datetime.combine(scheduled_at.date(), time(hour=start_hour, minute=0))
    end_dt = datetime.combine(scheduled_at.date(), time(hour=end_hour, minute=0))
    if not (start_dt <= scheduled_at < end_dt):
        return False
    diff_minutes = int((scheduled_at - start_dt).total_seconds() // 60)
    return diff_minutes % slot_minutes == 0
