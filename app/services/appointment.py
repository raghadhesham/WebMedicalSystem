from datetime import datetime, date, time, timedelta
from typing import List, Optional
from app.repository.interface import AppointmentRepository
from app.schemas import (
    AppointmentCreate,
    AppointmentDB,
    AppointmentModify,
    DoctorSchedule,
    AppointmentStatus,
)


# =========================================================================
# Custom Exception Classes for Service Layer
# =========================================================================
class AppointmentConflictError(ValueError):
    """Raised when an appointment overlaps with another."""

    pass


class SlotOutsideWorkingHoursError(ValueError):
    """Raised when an appointment is booked outside of a doctor's working hours."""

    pass


class AppointmentNotFoundError(ValueError):
    """Raised when a requested appointment ID does not exist."""

    pass


# =========================================================================
# Service Class - Contains all business logic
# =========================================================================
class AppointmentService:
    def __init__(self, repository: AppointmentRepository):
        self.repo = repository

    async def _validate_slot(
        self,
        doctor_id: int,
        start_time: datetime,
        end_time: datetime,
        ignore_appointment_id: Optional[int] = None,
    ):
        schedule = await self.repo.get_doctor_schedule(doctor_id)
        if not schedule:
            raise AppointmentNotFoundError(f"Doctor with ID {doctor_id} not found.")

        # Check if within working hours
        day_start = datetime.combine(start_time.date(), schedule.working_hours_start)
        day_end = datetime.combine(start_time.date(), schedule.working_hours_end)
        if not (
            day_start.time() <= start_time.time() and end_time.time() <= day_end.time()
        ):
            raise SlotOutsideWorkingHoursError(
                f"Slot is outside working hours ({schedule.working_hours_start} - {schedule.working_hours_end})."
            )

        # Check for conflicts with existing appointments
        existing_appointments = await self.repo.get_appointments_by_doctor_on_date(
            doctor_id, start_time.date()
        )
        for appt in existing_appointments:
            if (
                appt.appointment_id == ignore_appointment_id
                or appt.status != AppointmentStatus.BOOKED
            ):
                continue
            if max(start_time, appt.start_time) < min(end_time, appt.end_time):
                raise AppointmentConflictError(
                    f"Slot conflicts with existing appointment {appt.appointment_id}."
                )

    async def book_appointment(self, data: AppointmentCreate) -> AppointmentDB:
        schedule = await self.repo.get_doctor_schedule(data.doctor_id)
        if not schedule:
            raise AppointmentNotFoundError(
                f"Doctor with ID {data.doctor_id} not found."
            )

        duration = timedelta(minutes=schedule.appointment_duration_minutes)
        end_time = data.requested_start_time + duration

        await self._validate_slot(data.doctor_id, data.requested_start_time, end_time)

        return await self.repo.create_new_appointment(data, end_time)

    async def get_availability(
        self, doctor_id: int, target_date: date
    ) -> List[datetime]:
        schedule = await self.repo.get_doctor_schedule(doctor_id)
        if not schedule:
            return []  # Or raise AppointmentNotFoundError if you prefer

        day_start = datetime.combine(target_date, schedule.working_hours_start)
        day_end = datetime.combine(target_date, schedule.working_hours_end)
        duration = timedelta(minutes=schedule.appointment_duration_minutes)

        existing_appointments = await self.repo.get_appointments_by_doctor_on_date(
            doctor_id, target_date
        )
        booked_slots = {
            appt.start_time
            for appt in existing_appointments
            if appt.status == AppointmentStatus.BOOKED
        }

        available_slots = []
        current_time = day_start
        while current_time + duration <= day_end:
            if current_time not in booked_slots:
                available_slots.append(current_time)
            current_time += duration

        return available_slots

    async def cancel_appointment(
        self, appointment_id: int, new_status: AppointmentStatus
    ) -> bool:
        appointment = await self.repo.get_appointment_by_id(appointment_id)
        if not appointment:
            raise AppointmentNotFoundError(f"Appointment {appointment_id} not found.")

        # Optional: Add business logic, e.g., cannot cancel if already started
        if appointment.status != AppointmentStatus.BOOKED:
            raise ValueError(
                f"Appointment {appointment_id} is not in a bookable state to be cancelled."
            )

        return await self.repo.update_appointment_status(appointment_id, new_status)

    async def modify_appointment(
        self, appointment_id: int, data: AppointmentModify
    ) -> AppointmentDB:
        appointment = await self.repo.get_appointment_by_id(appointment_id)
        if not appointment:
            raise AppointmentNotFoundError(f"Appointment {appointment_id} not found.")

        schedule = await self.repo.get_doctor_schedule(appointment.doctor_id)
        duration = timedelta(minutes=schedule.appointment_duration_minutes)
        new_end_time = data.new_start_time + duration

        await self._validate_slot(
            appointment.doctor_id,
            data.new_start_time,
            new_end_time,
            ignore_appointment_id=appointment_id,
        )

        return await self.repo.update_appointment_time(
            appointment_id, data.new_start_time, new_end_time
        )
