"""Сервисный слой и фасад оркестрации VetCare."""

from vetcare.app import VetCareApp
from vetcare.modules.auth.service import AuthService
from vetcare.modules.emkp.service import EmkpService
from vetcare.modules.schedule.service import ScheduleService

__all__ = ["AuthService", "EmkpService", "ScheduleService", "VetCareApp"]
