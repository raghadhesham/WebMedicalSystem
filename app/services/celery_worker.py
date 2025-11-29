from celery import Celery
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
from datetime import datetime

celery = Celery(
    "medical_app",
    broker=os.getenv("REDIS_URL", "redis://localhost:6379/0"),
    backend=os.getenv("REDIS_URL", "redis://localhost:6379/0")
)

@celery.task
def send_email_notification(recipient_email: str, subject: str, template_name: str, context: dict):
    """Send email notification using SMTP"""
    
    # Email configuration
    smtp_server = os.getenv("SMTP_SERVER")
    smtp_port = int(os.getenv("SMTP_PORT", 587))
    smtp_username = os.getenv("SMTP_USERNAME")
    smtp_password = os.getenv("SMTP_PASSWORD")
    
    # Create message
    msg = MIMEMultipart()
    msg["From"] = smtp_username
    msg["To"] = recipient_email
    msg["Subject"] = subject
    
    # Generate email body from template
    body = generate_email_body(template_name, context)
    msg.attach(MIMEText(body, "html"))
    
    # Send email
    try:
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()
        server.login(smtp_username, smtp_password)
        server.send_message(msg)
        server.quit()
        
        # Return success result that can be stored in Notification model
        return {
            "status": "sent",
            "recipient_email": recipient_email,
            "sent_at": datetime.now().isoformat()
        }
    except Exception as e:
        # Return failure result that can be stored in Notification model
        return {
            "status": "failed",
            "recipient_email": recipient_email,
            "error": str(e),
            "sent_at": datetime.now().isoformat()
        }

def generate_email_body(template_name: str, context: dict) -> str:
    """Generate email body from template"""
    templates = {
        "appointment_confirmation": """
        <h2>Appointment Confirmed</h2>
        <p>Dear {patient_name},</p>
        <p>Your appointment with Dr. {doctor_name} on {appointment_date} at {appointment_time} has been confirmed.</p>
        <p><strong>Details:</strong></p>
        <ul>
            <li>Doctor: Dr. {doctor_name}</li>
            <li>Date: {appointment_date}</li>
            <li>Time: {appointment_time}</li>
            <li>Status: {appointment_status}</li>
        </ul>
        <p>Thank you for choosing our medical service.</p>
        """,
        "appointment_cancellation": """
        <h2>Appointment Cancelled</h2>
        <p>Dear {patient_name},</p>
        <p>Your appointment with Dr. {doctor_name} on {appointment_date} at {appointment_time} has been cancelled.</p>
        <p>Please contact us to reschedule if needed.</p>
        """,
        "appointment_reminder": """
        <h2>Appointment Reminder</h2>
        <p>Dear {patient_name},</p>
        <p>This is a reminder for your appointment with Dr. {doctor_name} on {appointment_date} at {appointment_time}.</p>
        <p>Please arrive 15 minutes before your scheduled time.</p>
        """,
        "appointment_rescheduled": """
        <h2>Appointment Rescheduled</h2>
        <p>Dear {patient_name},</p>
        <p>Your appointment with Dr. {doctor_name} has been rescheduled to {appointment_date} at {appointment_time}.</p>
        <p>If you have any questions, please contact our office.</p>
        """
    }
    return templates.get(template_name, "").format(**context)

@celery.task
def log_notification_to_db(db_session, user_id: int, appointment_id: int, message: str, notification_type: str):
    """Task to log notification to database"""
    try:
        from sqlalchemy.orm import Session
        from models import Notification
        
        # Create new notification record
        notification = Notification(
            user_id=user_id,
            appointment_id=appointment_id,
            message=message,
            type=notification_type,
            status="sent"  # This will be updated when email is actually sent
        )
        
        db_session.add(notification)
        db_session.commit()
        return notification.notification_id
    except Exception as e:
        db_session.rollback()
        raise e