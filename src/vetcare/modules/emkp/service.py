"""Сервис управления электронными картами питомцев, осмотрами и прививками."""

import uuid
from dataclasses import replace
from datetime import UTC, date, datetime

from vetcare.domain.entities import (
    MedicalRecord,
    PetCard,
    UserRole,
    VaccinationRecord,
)
from vetcare.domain.exceptions import (
    NotFoundError,
    PermissionDeniedError,
)
from vetcare.domain.validators import (
    require_non_empty_string,
    validate_optional_text,
)
from vetcare.infrastructure.logger import get_logger
from vetcare.modules.emkp.validation import (
    calculate_next_due_date,
    get_vaccination_status,
    validate_pet_input,
)

logger = get_logger("vetcare.emkp")


class EmkpService:
    """Обеспечивает ведение ЭМКП, протоколов лечения и графика вакцинации."""

    def __init__(self, storage=None) -> None:
        self._storage = storage
        self._pets: dict[str, PetCard] = {}
        self._records: dict[str, MedicalRecord] = {}
        self._vaccinations: dict[str, VaccinationRecord] = {}
        if self._storage is not None:
            for p in self._storage.load_pets():
                self._pets[p.id] = p
            for r in self._storage.load_medical_records():
                self._records[r.id] = r
            for v in self._storage.load_vaccinations():
                self._vaccinations[v.id] = v

    def create_pet(
        self,
        owner_id: str,
        name: str,
        species: str,
        breed: str,
        birth_date: date,
        weight_kg: float,
        actor_id: str,
        actor_role: UserRole,
        allergies: str = "",
    ) -> PetCard:
        """Создаёт электронную карту питомца с проверкой прав доступа и валидацией."""
        if actor_role not in (UserRole.OWNER, UserRole.ADMIN):
            raise PermissionDeniedError(
                "Создавать карты питомцев может только Владелец или Администратор."
            )
        if actor_role == UserRole.OWNER and actor_id != owner_id:
            raise PermissionDeniedError("Владелец может добавлять только своих питомцев.")

        clean_name, clean_species, clean_weight = validate_pet_input(
            name, species, birth_date, weight_kg
        )
        clean_breed = validate_optional_text(breed, "Порода", max_len=80)
        clean_allergies = validate_optional_text(allergies, "Аллергии и примечания", max_len=300)
        pet = PetCard(
            id=f"pet_{uuid.uuid4().hex[:8]}",
            owner_id=owner_id,
            name=clean_name,
            species=clean_species,
            breed=clean_breed,
            birth_date=birth_date,
            weight_kg=clean_weight,
            allergies=clean_allergies,
        )
        self._pets[pet.id] = pet
        if self._storage is not None:
            self._storage.save_pet(pet)
        logger.info(
            "PetCard created: id=%s owner_id=%s species=%s", pet.id, pet.owner_id, pet.species
        )
        return pet

    def get_pet(self, pet_id: str) -> PetCard:
        """Возвращает карту питомца по ID."""
        clean_id = pet_id.strip() if isinstance(pet_id, str) else ""
        if not clean_id:
            raise NotFoundError("ID электронной карты питомца не указан.")
        pet = self._pets.get(clean_id)
        if pet is None:
            raise NotFoundError(f"Электронная карта питомца {clean_id} не найдена.")
        return pet

    def _require_pet_access(self, pet_id: str, actor_id: str, actor_role: UserRole) -> PetCard:
        """Возвращает карту питомца после проверки прав доступа (Гость/чужой Владелец)."""
        pet = self.get_pet(pet_id)
        if actor_role == UserRole.GUEST:
            raise PermissionDeniedError("Доступ к электронным картам запрещён для роли Гость.")
        if actor_role == UserRole.OWNER and pet.owner_id != actor_id:
            raise PermissionDeniedError("Доступ разрешён только к картам собственных питомцев.")
        return pet

    def update_pet_weight(
        self,
        pet_id: str,
        new_weight_kg: float,
        actor_id: str,
        actor_role: UserRole,
    ) -> PetCard:
        """Обновляет массу тела питомца в ЭМКП через общий метод обновления анкеты."""
        return self.update_pet_info(
            pet_id=pet_id,
            actor_id=actor_id,
            actor_role=actor_role,
            weight_kg=new_weight_kg,
        )

    def update_pet_info(
        self,
        pet_id: str,
        actor_id: str,
        actor_role: UserRole,
        weight_kg: float | None = None,
        allergies: str | None = None,
        breed: str | None = None,
    ) -> PetCard:
        """Обновляет анкетные данные питомца (вес, порода, аллергии) с проверкой прав."""
        pet = self._require_pet_access(pet_id, actor_id, actor_role)

        target_weight = pet.weight_kg if weight_kg is None else weight_kg
        target_breed = (
            pet.breed
            if breed is None
            else validate_optional_text(breed, "Порода", max_len=80)
        )
        target_allergies = (
            pet.allergies
            if allergies is None
            else validate_optional_text(allergies, "Аллергии и примечания", max_len=300)
        )
        _, _, clean_weight = validate_pet_input(
            pet.name, pet.species, pet.birth_date, target_weight
        )
        updated = replace(
            pet,
            weight_kg=clean_weight,
            breed=target_breed,
            allergies=target_allergies,
        )
        self._pets[pet_id] = updated
        if self._storage is not None:
            self._storage.save_pet(updated)
        return updated

    def list_pets_by_owner(self, owner_id: str) -> list[PetCard]:
        """Возвращает список электронных карт питомцев указанного владельца."""
        return [pet for pet in self._pets.values() if pet.owner_id == owner_id]

    def search_pets(self, query: str, actor_role: UserRole) -> list[PetCard]:
        """Ищет карты питомцев по кличке или виду (для врача и администратора)."""
        if actor_role not in (UserRole.VET, UserRole.ADMIN):
            raise PermissionDeniedError(
                "Поиск по общей базе ЭМКП доступен только персоналу клиники."
            )
        q = query.strip().lower()
        if not q:
            return list(self._pets.values())
        return [
            pet
            for pet in self._pets.values()
            if q in pet.name.lower() or q in pet.species.lower() or q in pet.breed.lower()
        ]

    def add_medical_record(
        self,
        appointment_id: str,
        pet_id: str,
        vet_id: str,
        actor_role: UserRole,
        complaints: str,
        diagnosis: str,
        prescriptions: str,
    ) -> MedicalRecord:
        """Фиксирует протокол осмотра и врачебные назначения (только Ветеринарный врач)."""
        if actor_role != UserRole.VET:
            raise PermissionDeniedError(
                "Оформлять диагноз и назначения может только Ветеринарный врач."
            )
        self.get_pet(pet_id)
        clean_diagnosis = require_non_empty_string(diagnosis, "Диагноз", min_len=2, max_len=500)
        clean_complaints = validate_optional_text(complaints, "Жалобы", max_len=1000)
        clean_prescriptions = validate_optional_text(prescriptions, "Назначения", max_len=1000)

        record = MedicalRecord(
            id=f"med_{uuid.uuid4().hex[:8]}",
            appointment_id=appointment_id,
            pet_id=pet_id,
            vet_id=vet_id,
            complaints=clean_complaints,
            diagnosis=clean_diagnosis,
            prescriptions=clean_prescriptions,
            created_at=datetime.now(UTC),
        )
        self._records[record.id] = record
        if self._storage is not None:
            self._storage.save_medical_record(record)
        logger.info("MedicalRecord added: id=%s pet_id=%s vet_id=%s", record.id, pet_id, vet_id)
        return record

    def add_vaccination(
        self,
        pet_id: str,
        vet_id: str,
        actor_role: UserRole,
        vaccine_name: str,
        batch_series: str,
        administered_at: date,
        interval_days: int = 365,
    ) -> VaccinationRecord:
        """Вносит запись о прививке и рассчитывает дату следующей ревакцинации."""
        if actor_role != UserRole.VET:
            raise PermissionDeniedError(
                "Вносить сведения о вакцинации может только Ветеринарный врач."
            )
        pet = self.get_pet(pet_id)
        clean_vaccine = require_non_empty_string(
            vaccine_name, "Наименование вакцины", min_len=2, max_len=100
        )
        clean_series = require_non_empty_string(
            batch_series, "Серия препарата", min_len=1, max_len=50
        )

        next_due = calculate_next_due_date(
            administered_at, interval_days, birth_date=pet.birth_date
        )
        vac = VaccinationRecord(
            id=f"vac_{uuid.uuid4().hex[:8]}",
            pet_id=pet_id,
            vet_id=vet_id,
            vaccine_name=clean_vaccine,
            batch_series=clean_series,
            administered_at=administered_at,
            next_due_date=next_due,
        )
        self._vaccinations[vac.id] = vac
        if self._storage is not None:
            self._storage.save_vaccination(vac)
        logger.info("Vaccination recorded: id=%s pet_id=%s next_due=%s", vac.id, pet_id, next_due)
        return vac

    def get_pet_history(
        self,
        pet_id: str,
        actor_id: str,
        actor_role: UserRole,
        today: date | None = None,
    ) -> dict:
        """Возвращает карту питомца, историю осмотров и график прививок со статусами сроков."""
        pet = self._require_pet_access(pet_id, actor_id, actor_role)

        records = [r for r in self._records.values() if r.pet_id == pet_id]
        vaccinations = [
            {
                "record": v,
                "due_status": get_vaccination_status(v.next_due_date, today=today),
            }
            for v in self._vaccinations.values()
            if v.pet_id == pet_id
        ]
        return {"pet": pet, "medical_records": records, "vaccinations": vaccinations}

    def get_upcoming_vaccinations(
        self,
        owner_id: str | None = None,
        today: date | None = None,
        warn_days: int = 14,
    ) -> list[dict]:
        """Возвращает прививки со статусом soon или overdue для напоминаний."""
        alerts: list[dict] = []
        for vac in self._vaccinations.values():
            pet = self._pets.get(vac.pet_id)
            if pet is None:
                continue
            if owner_id is not None and pet.owner_id != owner_id:
                continue
            status = get_vaccination_status(vac.next_due_date, today=today, warn_days=warn_days)
            if status in ("soon", "overdue"):
                alerts.append({"pet": pet, "vaccination": vac, "due_status": status})
        return alerts
