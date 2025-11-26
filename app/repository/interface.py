from abc import ABC, abstractmethod
from typing import List, Optional
from datetime import date, datetime
from app.schemas import (
    AppointmentDB,
    AppointmentCreate,
    DoctorSchedule,
    AppointmentStatus,
)


class AppointmentRepository(ABC):
    """
    Abstract Repository Interface.
    Defines the contract for the Data Access Layer (implemented by your SQL colleague).
    """

    @abstractmethod
    async def get_doctor_schedule(self, doctor_id: int) -> Optional[DoctorSchedule]:
        """Retrieves working hours and duration for a doctor."""
        raise NotImplementedError

    @abstractmethod
    async def get_appointments_by_doctor_on_date(
        self, doctor_id: int, target_date: date
    ) -> List[AppointmentDB]:
        """Retrieves all existing appointments for conflict checking."""
        raise NotImplementedError

    @abstractmethod
    async def create_new_appointment(
        self, data: AppointmentCreate, calculated_end_time: datetime
    ) -> AppointmentDB:
        """Creates a new record in the database."""
        raise NotImplementedError

    @abstractmethod
    async def update_appointment_status(
        self, appointment_id: int, new_status: AppointmentStatus
    ) -> bool:
        """Handles Cancel logic."""
        raise NotImplementedError

    @abstractmethod
    async def get_appointment_by_id(
        self, appointment_id: int
    ) -> Optional[AppointmentDB]:
        """Gets a specific appointment for modification/cancellation validation."""
        raise NotImplementedError

    @abstractmethod
    async def update_appointment_time(
        self, appointment_id: int, start_time: datetime, end_time: datetime
    ) -> AppointmentDB:
        """Handles Modify logic."""
        raise NotImplementedError
