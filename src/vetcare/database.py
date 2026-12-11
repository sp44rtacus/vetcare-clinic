"""Постоянное хранилище данных VetCare на базе SQLite (stdlib sqlite3)."""

import sqlite3
import threading
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

from vetcare.domain.entities import (
    Appointment,
    AppointmentStatus,
    AuthSession,
    MedicalRecord,
    PetCard,
    ServiceItem,
    User,
    UserRole,
    VaccinationRecord,
)


class SQLiteStorage:
    """Потокобезопасный слой постоянного хранения сущностей VetCare в файле SQLite."""

    def __init__(self, db_path: Path | str) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        self._conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._init_schema()

    def _init_schema(self) -> None:
        with self._lock, self._conn:
            self._conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id TEXT PRIMARY KEY,
                    full_name TEXT NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    phone TEXT NOT NULL,
                    password_hash TEXT NOT NULL,
                    password_salt TEXT NOT NULL,
                    role TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS sessions (
                    token TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    expires_at TEXT
                );
                CREATE TABLE IF NOT EXISTS pets (
                    id TEXT PRIMARY KEY,
                    owner_id TEXT NOT NULL,
                    name TEXT NOT NULL,
                    species TEXT NOT NULL,
                    breed TEXT NOT NULL,
                    birth_date TEXT NOT NULL,
                    weight_kg REAL NOT NULL,
                    allergies TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS services (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    price TEXT NOT NULL,
                    duration_min INTEGER NOT NULL,
                    is_active INTEGER NOT NULL
                );
                CREATE TABLE IF NOT EXISTS appointments (
                    id TEXT PRIMARY KEY,
                    pet_id TEXT NOT NULL,
                    vet_id TEXT NOT NULL,
                    service_id TEXT NOT NULL,
                    scheduled_at TEXT NOT NULL,
                    status TEXT NOT NULL,
                    notes TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS medical_records (
                    id TEXT PRIMARY KEY,
                    appointment_id TEXT NOT NULL,
                    pet_id TEXT NOT NULL,
                    vet_id TEXT NOT NULL,
                    complaints TEXT NOT NULL,
                    diagnosis TEXT NOT NULL,
                    prescriptions TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS vaccinations (
                    id TEXT PRIMARY KEY,
                    pet_id TEXT NOT NULL,
                    vet_id TEXT NOT NULL,
                    vaccine_name TEXT NOT NULL,
                    batch_series TEXT NOT NULL,
                    administered_at TEXT NOT NULL,
                    next_due_date TEXT NOT NULL
                );
                """
            )

    def close(self) -> None:
        """Закрывает соединение с файлом SQLite."""
        with self._lock:
            self._conn.close()

    def save_user(self, user: User) -> None:
        with self._lock, self._conn:
            self._conn.execute(
                """
                INSERT OR REPLACE INTO users
                    (id, full_name, email, phone, password_hash, password_salt, role)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    user.id,
                    user.full_name,
                    user.email,
                    user.phone,
                    user.password_hash,
                    user.password_salt,
                    user.role.value,
                ),
            )

    def load_users(self) -> list[User]:
        with self._lock:
            rows = self._conn.execute("SELECT * FROM users").fetchall()
        return [
            User(
                id=r["id"],
                full_name=r["full_name"],
                email=r["email"],
                phone=r["phone"],
                password_hash=r["password_hash"],
                password_salt=r["password_salt"],
                role=UserRole(r["role"]),
            )
            for r in rows
        ]

    def save_session(self, session: AuthSession) -> None:
        with self._lock, self._conn:
            self._conn.execute(
                """
                INSERT OR REPLACE INTO sessions (token, user_id, role, created_at, expires_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    session.token,
                    session.user_id,
                    session.role.value,
                    session.created_at.isoformat(),
                    session.expires_at.isoformat() if session.expires_at else None,
                ),
            )

    def delete_session(self, token: str) -> None:
        with self._lock, self._conn:
            self._conn.execute("DELETE FROM sessions WHERE token = ?", (token,))

    def load_sessions(self) -> list[AuthSession]:
        with self._lock:
            rows = self._conn.execute("SELECT * FROM sessions").fetchall()
        return [
            AuthSession(
                token=r["token"],
                user_id=r["user_id"],
                role=UserRole(r["role"]),
                created_at=datetime.fromisoformat(r["created_at"]),
                expires_at=datetime.fromisoformat(r["expires_at"]) if r["expires_at"] else None,
            )
            for r in rows
        ]

    def save_pet(self, pet: PetCard) -> None:
        with self._lock, self._conn:
            self._conn.execute(
                """
                INSERT OR REPLACE INTO pets
                    (id, owner_id, name, species, breed, birth_date, weight_kg, allergies)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    pet.id,
                    pet.owner_id,
                    pet.name,
                    pet.species,
                    pet.breed,
                    pet.birth_date.isoformat(),
                    pet.weight_kg,
                    pet.allergies,
                ),
            )

    def load_pets(self) -> list[PetCard]:
        with self._lock:
            rows = self._conn.execute("SELECT * FROM pets").fetchall()
        return [
            PetCard(
                id=r["id"],
                owner_id=r["owner_id"],
                name=r["name"],
                species=r["species"],
                breed=r["breed"],
                birth_date=date.fromisoformat(r["birth_date"]),
                weight_kg=float(r["weight_kg"]),
                allergies=r["allergies"],
            )
            for r in rows
        ]

    def save_service(self, service: ServiceItem) -> None:
        with self._lock, self._conn:
            self._conn.execute(
                """
                INSERT OR REPLACE INTO services (id, title, price, duration_min, is_active)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    service.id,
                    service.title,
                    str(service.price),
                    service.duration_min,
                    1 if service.is_active else 0,
                ),
            )

    def load_services(self) -> list[ServiceItem]:
        with self._lock:
            rows = self._conn.execute("SELECT * FROM services").fetchall()
        return [
            ServiceItem(
                id=r["id"],
                title=r["title"],
                price=Decimal(r["price"]),
                duration_min=int(r["duration_min"]),
                is_active=bool(r["is_active"]),
            )
            for r in rows
        ]

    def save_appointment(self, appt: Appointment) -> None:
        with self._lock, self._conn:
            self._conn.execute(
                """
                INSERT OR REPLACE INTO appointments
                    (id, pet_id, vet_id, service_id, scheduled_at, status, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    appt.id,
                    appt.pet_id,
                    appt.vet_id,
                    appt.service_id,
                    appt.scheduled_at.isoformat(),
                    appt.status.value,
                    appt.notes,
                ),
            )

    def load_appointments(self) -> list[Appointment]:
        with self._lock:
            rows = self._conn.execute("SELECT * FROM appointments").fetchall()
        return [
            Appointment(
                id=r["id"],
                pet_id=r["pet_id"],
                vet_id=r["vet_id"],
                service_id=r["service_id"],
                scheduled_at=datetime.fromisoformat(r["scheduled_at"]),
                status=AppointmentStatus(r["status"]),
                notes=r["notes"],
            )
            for r in rows
        ]

    def save_medical_record(self, rec: MedicalRecord) -> None:
        with self._lock, self._conn:
            self._conn.execute(
                """
                INSERT OR REPLACE INTO medical_records (
                    id, appointment_id, pet_id, vet_id,
                    complaints, diagnosis, prescriptions, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    rec.id,
                    rec.appointment_id,
                    rec.pet_id,
                    rec.vet_id,
                    rec.complaints,
                    rec.diagnosis,
                    rec.prescriptions,
                    rec.created_at.isoformat(),
                ),
            )

    def load_medical_records(self) -> list[MedicalRecord]:
        with self._lock:
            rows = self._conn.execute("SELECT * FROM medical_records").fetchall()
        return [
            MedicalRecord(
                id=r["id"],
                appointment_id=r["appointment_id"],
                pet_id=r["pet_id"],
                vet_id=r["vet_id"],
                complaints=r["complaints"],
                diagnosis=r["diagnosis"],
                prescriptions=r["prescriptions"],
                created_at=datetime.fromisoformat(r["created_at"]),
            )
            for r in rows
        ]

    def save_vaccination(self, vac: VaccinationRecord) -> None:
        with self._lock, self._conn:
            self._conn.execute(
                """
                INSERT OR REPLACE INTO vaccinations
                    (id, pet_id, vet_id, vaccine_name, batch_series, administered_at, next_due_date)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    vac.id,
                    vac.pet_id,
                    vac.vet_id,
                    vac.vaccine_name,
                    vac.batch_series,
                    vac.administered_at.isoformat(),
                    vac.next_due_date.isoformat(),
                ),
            )

    def load_vaccinations(self) -> list[VaccinationRecord]:
        with self._lock:
            rows = self._conn.execute("SELECT * FROM vaccinations").fetchall()
        return [
            VaccinationRecord(
                id=r["id"],
                pet_id=r["pet_id"],
                vet_id=r["vet_id"],
                vaccine_name=r["vaccine_name"],
                batch_series=r["batch_series"],
                administered_at=date.fromisoformat(r["administered_at"]),
                next_due_date=date.fromisoformat(r["next_due_date"]),
            )
            for r in rows
        ]
