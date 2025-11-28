# models.py
from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Date, DateTime, ForeignKey, Text, Enum, Index, UniqueConstraint, func
)
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


#Role entity
class Role(Base):
    __tablename__ = "roles"

    role_id = Column(Integer, primary_key=True, autoincrement=True)
    role_name = Column(String(50), nullable=False, unique=True)

    users = relationship("User", back_populates="role", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Role(id={self.role_id} name={self.role_name})>"


# User
class User(Base):
    __tablename__ = "users"

    user_id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(150), nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    phone = Column(String(50))
    password = Column(String(255), nullable=False)  # store hashes only
    role_id = Column(Integer, ForeignKey("roles.role_id"), nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    role = relationship("Role", back_populates="users")
    patient_profile = relationship("Patient", back_populates="user", uselist=False, cascade="all, delete-orphan")
    doctor_profile = relationship("Doctor", back_populates="user", uselist=False, cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="user", cascade="all, delete-orphan")
    reports = relationship("Report", back_populates="generated_by", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<User(id={self.user_id} email={self.email})>"


#Patient
class Patient(Base):
    __tablename__ = "patients"

    patient_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False, unique=True)  # unique => 1:1
    name = Column(String(150), nullable=False)
    gender = Column(String(20))
    date_of_birth = Column(Date)
    address = Column(String(255))

    user = relationship("User", back_populates="patient_profile")
    appointments = relationship("Appointment", back_populates="patient", cascade="all, delete-orphan")
    medical_record = relationship("MedicalRecord", back_populates="patient", uselist=False, cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Patient(id={self.patient_id} name={self.name})>"


#Doctor
class Doctor(Base):
    __tablename__ = "doctors"

    doctor_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False, unique=True)  # unique => 1:1
    specialization = Column(String(150))
    room_number = Column(String(50))
    availability_hours = Column(String(255))

    user = relationship("User", back_populates="doctor_profile")
    appointments = relationship("Appointment", back_populates="doctor", cascade="all, delete-orphan")
    medical_records = relationship("MedicalRecord", back_populates="doctor", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Doctor(id={self.doctor_id} specialization={self.specialization})>"


# Appointment
class Appointment(Base):
    __tablename__ = "appointments"

    appointment_id = Column(Integer, primary_key=True, autoincrement=True)
    patient_id = Column(Integer, ForeignKey("patients.patient_id"), nullable=False)
    doctor_id = Column(Integer, ForeignKey("doctors.doctor_id"), nullable=False)

    date = Column(Date, nullable=False)
    time = Column(String(20))  # you could use TIME if you prefer DB-level time type
    status = Column(String(50))  # e.g., Confirmed, Cancelled, Completed
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    patient = relationship("Patient", back_populates="appointments")
    doctor = relationship("Doctor", back_populates="appointments")
    notifications = relationship("Notification", back_populates="appointment", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Appointment(id={self.appointment_id} patient={self.patient_id} doctor={self.doctor_id})>"



#Medical Record
class MedicalRecord(Base):
    __tablename__ = "medical_records"

    medical_record_id = Column(Integer, primary_key=True, autoincrement=True)
    patient_id = Column(Integer, ForeignKey("patients.patient_id"), nullable=False, unique=True)  # unique => 1:1
    doctor_id = Column(Integer, ForeignKey("doctors.doctor_id"), nullable=False)
    appointment_id = Column(Integer, ForeignKey("appointments.appointment_id"), nullable=True)

    diagnosis = Column(Text)
    treatment = Column(Text)
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    patient = relationship("Patient", back_populates="medical_record")
    doctor = relationship("Doctor", back_populates="medical_records")
    appointment = relationship("Appointment")

    def __repr__(self):
        return f"<MedicalRecord(id={self.medical_record_id} patient={self.patient_id})>"


#Notification
class Notification(Base):
    __tablename__ = "notifications"

    notification_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    appointment_id = Column(Integer, ForeignKey("appointments.appointment_id"), nullable=True)  # optional
    message = Column(Text, nullable=False)
    type = Column(String(50))   # e.g., Email, SMS
    status = Column(String(50)) # e.g., Sent, Failed, Pending
    sent_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    user = relationship("User", back_populates="notifications")
    appointment = relationship("Appointment", back_populates="notifications")

    def __repr__(self):
        return f"<Notification(id={self.notification_id} user={self.user_id})>"


# Report
class Report(Base):
    __tablename__ = "reports"

    report_id = Column(Integer, primary_key=True, autoincrement=True)
    generated_by = Column(Integer, ForeignKey("users.user_id"), nullable=False)  # who generated
    type = Column(String(50))  # e.g., Daily, Weekly, Monthly
    date = Column(Date, nullable=False)
    file_path = Column(String(255))
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    generated_by_user = relationship("User", back_populates="reports")

    def __repr__(self):
        return f"<Report(id={self.report_id} by={self.generated_by} type={self.type})>"
