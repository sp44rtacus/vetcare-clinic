"""Базовая конфигурация веб-приложения VetCare."""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
APP_TITLE = "VetCare — Информационная система ветеринарной клиники"
DATABASE_URL = f"sqlite:///{BASE_DIR.parent.parent / 'vetcare.db'}"
