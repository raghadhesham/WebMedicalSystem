from pydantic import BaseModel
from datetime import datetime, date, time
from typing import List, Optional, Literal
from enum import Enum


class Role(str, Enum):
    PATIENT = "patient"
    DOCTOR = "doctor"
    ADMIN = "admin"

# Medical Record Schemas
class MedicalRecordBase(BaseModel):
    diagnosis: str
    treatment: Optional[str] = None
    notes: Optional[str] = None
    prescription: Optional[str] = None
    record_date: Optional[datetime] = None

class MedicalRecordCreate(MedicalRecordBase):
    patient_id: int

class MedicalRecordUpdate(BaseModel):
    diagnosis: Optional[str] = None
    treatment: Optional[str] = None
    notes: Optional[str] = None
    prescription: Optional[str] = None
    record_date: Optional[datetime] = None

# --- Enums for controlled vocabularies ---
class AppointmentStatus(str, Enum):
    BOOKED = "Booked"
    CANCELLED = "Cancelled"
    COMPLETED = "Completed"


# --- Data coming from the Database (via Repository) ---
class DoctorSchedule(BaseModel):
    """Data needed to calculate availability for a doctor."""

    doctor_id: int
    working_hours_start: time  # e.g., "09:00"
    working_hours_end: time  # e.g., "17:00"
    appointment_duration_minutes: int  # e.g., 30


class AppointmentDB(BaseModel):
    """The full data structure of an appointment record."""

    appointment_id: int
    doctor_id: int
    patient_id: int
    start_time: datetime  # Full timestamp for precise comparison
    end_time: datetime
    status: AppointmentStatus


# --- Data for API Input (to Service Layer) ---
class AppointmentCreate(BaseModel):
    """Data required from the user to book a new appointment."""

    doctor_id: int
    patient_id: int
    requested_start_time: datetime
    # End time will be calculated by the Service Layer


class AppointmentModify(BaseModel):
    """Data for modifying an existing appointment."""

    new_start_time: datetime
    # You might also include new_doctor_id, etc.
