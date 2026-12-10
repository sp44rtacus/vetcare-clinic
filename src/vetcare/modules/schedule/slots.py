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
) -> list[datetime]:
    """Исключает уже занятые временные интервалы из расписания врача."""
    return [slot for slot in all_slots if slot not in occupied_datetimes]
