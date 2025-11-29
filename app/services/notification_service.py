from services.celery_worker import send_email_notification, log_notification_to_db
from sqlalchemy.orm import Session
import models as models
from datetime import datetime
from typing import Optional

class NotificationService:
    def __init__(self, db: Session):
        self.db = db
    
    def send_appointment_confirmation(self, appointment_id: int):
        """Send appointment confirmation notification"""
        appointment = self.db.query(models.Appointment).filter(
            models.Appointment.appointment_id == appointment_id
        ).first()
        
        if not appointment:
            return {"error": "Appointment not found"}
        
        # Get patient and doctor details
        patient = appointment.patient
        doctor = appointment.doctor
        
        context = {
            "patient_name": patient.name,
            "doctor_name": doctor.name,
            "appointment_date": appointment.date.strftime("%Y-%m-%d"),
            "appointment_time": appointment.time,
            "appointment_status": appointment.status
        }
        
        # Get patient's email from User table
        user_email = patient.user.email
        
        # Send email notification
        result = send_email_notification.delay(
            recipient_email=user_email,
            subject="Appointment Confirmation",
            template_name="appointment_confirmation",
            context=context
        )
        
        # Log notification in database
        message = f"Appointment confirmed with Dr. {doctor.name} on {appointment.date}"
        self._create_notification_record(
            user_id=patient.user_id,
            appointment_id=appointment_id,
            message=message,
            notification_type="email"
        )
        
        return result
    
    def send_appointment_cancellation(self, appointment_id: int):
        """Send appointment cancellation notification"""
        appointment = self.db.query(models.Appointment).filter(
            models.Appointment.appointment_id == appointment_id
        ).first()
        
        if not appointment:
            return {"error": "Appointment not found"}
        
        patient = appointment.patient
        doctor = appointment.doctor
        
        context = {
            "patient_name": patient.name,
            "doctor_name": doctor.name,
            "appointment_date": appointment.date.strftime("%Y-%m-%d"),
            "appointment_time": appointment.time
        }
        
        user_email = patient.user.email
        
        result = send_email_notification.delay(
            recipient_email=user_email,
            subject="Appointment Cancellation",
            template_name="appointment_cancellation",
            context=context
        )
        
        # Log notification in database
        message = f"Appointment with Dr. {doctor.name} on {appointment.date} has been cancelled"
        self._create_notification_record(
            user_id=patient.user_id,
            appointment_id=appointment_id,
            message=message,
            notification_type="email"
        )
        
        return result
    
    def send_appointment_reminder(self, appointment_id: int):
        """Send appointment reminder notification"""
        appointment = self.db.query(models.Appointment).filter(
            models.Appointment.appointment_id == appointment_id
        ).first()
        
        if not appointment:
            return {"error": "Appointment not found"}
        
        patient = appointment.patient
        doctor = appointment.doctor
        
        context = {
            "patient_name": patient.name,
            "doctor_name": doctor.name,
            "appointment_date": appointment.date.strftime("%Y-%m-%d"),
            "appointment_time": appointment.time
        }
        
        user_email = patient.user.email
        
        result = send_email_notification.delay(
            recipient_email=user_email,
            subject="Appointment Reminder",
            template_name="appointment_reminder",
            context=context
        )
        
        # Log notification in database
        message = f"Reminder: Appointment with Dr. {doctor.name} tomorrow at {appointment.time}"
        self._create_notification_record(
            user_id=patient.user_id,
            appointment_id=appointment_id,
            message=message,
            notification_type="email"
        )
        
        return result
    
    def send_appointment_rescheduled(self, appointment_id: int):
        """Send appointment rescheduled notification"""
        appointment = self.db.query(models.Appointment).filter(
            models.Appointment.appointment_id == appointment_id
        ).first()
        
        if not appointment:
            return {"error": "Appointment not found"}
        
        patient = appointment.patient
        doctor = appointment.doctor
        
        context = {
            "patient_name": patient.name,
            "doctor_name": doctor.name,
            "appointment_date": appointment.date.strftime("%Y-%m-%d"),
            "appointment_time": appointment.time
        }
        
        user_email = patient.user.email
        
        result = send_email_notification.delay(
            recipient_email=user_email,
            subject="Appointment Rescheduled",
            template_name="appointment_rescheduled",
            context=context
        )
        
        # Log notification in database
        message = f"Appointment with Dr. {doctor.name} rescheduled to {appointment.date} at {appointment.time}"
        self._create_notification_record(
            user_id=patient.user_id,
            appointment_id=appointment_id,
            message=message,
            notification_type="email"
        )
        
        return result
    
    def _create_notification_record(self, user_id: int, appointment_id: int, message: str, notification_type: str):
        """Create a notification record in the database"""
        notification = models.Notification(
            user_id=user_id,
            appointment_id=appointment_id,
            message=message,
            type=notification_type,
            status="pending"  # Will be updated when email is sent
        )
        
        self.db.add(notification)
        self.db.commit()
        
        return notification
    
    def get_user_notifications(self, user_id: int, limit: int = 50):
        """Get notifications for a specific user"""
        notifications = self.db.query(models.Notification).filter(
            models.Notification.user_id == user_id
        ).order_by(models.Notification.sent_at.desc()).limit(limit).all()
        
        return notifications
    
    def mark_notification_as_sent(self, notification_id: int):
        """Mark a notification as sent"""
        notification = self.db.query(models.Notification).filter(
            models.Notification.notification_id == notification_id
        ).first()
        
        if notification:
            notification.status = "sent"
            self.db.commit()
        
        return notification
    
    def mark_notification_as_failed(self, notification_id: int, error_message: str):
        """Mark a notification as failed"""
        notification = self.db.query(models.Notification).filter(
            models.Notification.notification_id == notification_id
        ).first()
        
        if notification:
            notification.status = "failed"
            self.db.commit()
        
        return notification