from sqlalchemy.orm import Session
from sqlalchemy import func, desc
import db.models as models
from datetime import datetime, timedelta, date
from typing import List, Dict

class ReportService:
    def __init__(self, db: Session):
        self.db = db
    
    def get_appointments_per_doctor(self, start_date: datetime, end_date: datetime) -> List[Dict]:
        results = self.db.query(
            models.Doctor.name,
            func.count(models.Appointment.appointment_id).label("appointment_count")
        ).join(
            models.Appointment, models.Appointment.doctor_id == models.Doctor.doctor_id
        ).join(
            models.User, models.Doctor.user_id == models.User.user_id
        ).filter(
            models.Appointment.date.between(start_date.date(), end_date.date())
        ).group_by(models.Doctor.doctor_id, models.Doctor.name).all()
        
        return [{"doctor_name": r[0], "appointment_count": r[1]} for r in results]
    
    def get_appointments_per_day(self, target_date: date = None):
        if not target_date:
            target_date = datetime.now().date()
        
        results = self.db.query(
            models.Appointment.date.label("appointment_day"),
            func.count(models.Appointment.appointment_id).label("appointment_count")
        ).filter(
            models.Appointment.date == target_date
        ).group_by(models.Appointment.date).all()
        
        return [{"date": r[0], "appointment_count": r[1]} for r in results]
    
    def get_patient_visit_history(self, patient_id: int):
        results = self.db.query(
            models.Appointment.date,
            models.Appointment.time,
            models.Doctor.name.label("doctor_name"),
            models.Doctor.specialization,
            models.Appointment.status,
            models.MedicalRecord.diagnosis
        ).join(
            models.Doctor, models.Appointment.doctor_id == models.Doctor.doctor_id
        ).outerjoin(
            models.MedicalRecord, models.Appointment.appointment_id == models.MedicalRecord.appointment_id
        ).filter(
            models.Appointment.patient_id == patient_id
        ).order_by(desc(models.Appointment.date), desc(models.Appointment.time)).all()
        
        return [{
            "appointment_date": r.date,
            "appointment_time": r.time,
            "doctor_name": r.doctor_name,
            "specialization": r.specialization,
            "status": r.status,
            "diagnosis": r.diagnosis
        } for r in results]
    
    def get_system_stats(self):
        # Count patients - users with patient profiles
        total_patients = self.db.query(models.Patient).count()
        
        # Count doctors - users with doctor profiles
        total_doctors = self.db.query(models.Doctor).count()
        
        # Count all appointments
        total_appointments = self.db.query(models.Appointment).count()
        
        # Count today's appointments
        today_appointments = self.db.query(models.Appointment).filter(
            models.Appointment.date == datetime.now().date()
        ).count()
        
        # Count total users
        total_users = self.db.query(models.User).count()
        
        return {
            "total_patients": total_patients,
            "total_doctors": total_doctors,
            "total_appointments": total_appointments,
            "today_appointments": today_appointments,
            "total_users": total_users
        }
    
    # Additional useful reports
    
    def get_doctor_appointment_stats(self, doctor_id: int, start_date: date = None, end_date: date = None):
        """Get appointment statistics for a specific doctor"""
        query = self.db.query(
            models.Appointment.status,
            func.count(models.Appointment.appointment_id).label("count")
        ).filter(
            models.Appointment.doctor_id == doctor_id
        )
        
        if start_date:
            query = query.filter(models.Appointment.date >= start_date)
        if end_date:
            query = query.filter(models.Appointment.date <= end_date)
            
        results = query.group_by(models.Appointment.status).all()
        
        return {r.status: r.count for r in results}
    
    def get_patient_demographics(self):
        """Get patient demographics statistics"""
        # Gender distribution
        gender_stats = self.db.query(
            models.Patient.gender,
            func.count(models.Patient.patient_id).label("count")
        ).group_by(models.Patient.gender).all()
        
        # Age groups (example)
        current_year = datetime.now().year
        age_groups = self.db.query(
            func.floor((current_year - func.extract('year', models.Patient.date_of_birth)) / 10) * 10,
            func.count(models.Patient.patient_id).label("count")
        ).filter(models.Patient.date_of_birth.isnot(None)).group_by(
            func.floor((current_year - func.extract('year', models.Patient.date_of_birth)) / 10)
        ).all()
        
        return {
            "gender_distribution": {r.gender or 'Unknown': r.count for r in gender_stats},
            "age_groups": {f"{int(r[0])}-{int(r[0])+9}": r[1] for r in age_groups if r[0] is not None}
        }
    
    def get_appointment_status_overview(self):
        """Get overview of appointment statuses"""
        results = self.db.query(
            models.Appointment.status,
            func.count(models.Appointment.appointment_id).label("count")
        ).group_by(models.Appointment.status).all()
        
        return {r.status: r.count for r in results}