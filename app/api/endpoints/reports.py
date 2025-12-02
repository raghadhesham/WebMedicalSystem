from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from datetime import datetime, timedelta, date
from app.auth_deps import get_current_user, require_admin
from db.models import User
from app.dependencies import get_db
from app.services.report_service import ReportService

router = APIRouter(prefix="/reports", tags=["Reports"])


@router.get("/appointments-per-doctor")
def get_appointments_per_doctor(
    start_date: datetime = Query(
        default_factory=lambda: datetime.now() - timedelta(days=30)
    ),
    end_date: datetime = Query(default_factory=datetime.now),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),  # Only admin can access
):
    service = ReportService(db)
    return service.get_appointments_per_doctor(start_date, end_date)


@router.get("/appointments-per-day")
def get_appointments_per_day(
    target_date: date = Query(default_factory=datetime.now().date),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    service = ReportService(db)
    return service.get_appointments_per_day(target_date)


@router.get("/patient-visit-history/{patient_id}")
def get_patient_visit_history(
    patient_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = ReportService(db)
    return service.get_patient_visit_history(patient_id)


@router.get("/system-stats")
def get_system_stats(
    db: Session = Depends(get_db), current_user: User = Depends(require_admin)
):
    service = ReportService(db)
    return service.get_system_stats()


# the additional reports


@router.get("/doctor-appointment-stats/{doctor_id}")
def get_doctor_appointment_stats(
    doctor_id: int,
    start_date: date = Query(None, description="Start date for filtering"),
    end_date: date = Query(None, description="End date for filtering"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """Get appointment statistics for a specific doctor"""
    service = ReportService(db)
    return service.get_doctor_appointment_stats(doctor_id, start_date, end_date)


@router.get("/patient-demographics")
def get_patient_demographics(
    db: Session = Depends(get_db), current_user: User = Depends(require_admin)
):
    """Get patient demographics statistics"""
    service = ReportService(db)
    return service.get_patient_demographics()


@router.get("/appointment-status-overview")
def get_appointment_status_overview(
    db: Session = Depends(get_db), current_user: User = Depends(require_admin)
):
    """Get overview of appointment statuses"""
    service = ReportService(db)
    return service.get_appointment_status_overview()


# Add a comprehensive report endpoint that combines multiple stats
@router.get("/comprehensive-report")
def get_comprehensive_report(
    start_date: date = Query(
        default_factory=lambda: datetime.now().date() - timedelta(days=30)
    ),
    end_date: date = Query(default_factory=datetime.now().date),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """Get a comprehensive report with multiple statistics"""
    service = ReportService(db)

    return {
        "system_stats": service.get_system_stats(),  # Correct
        "appointments_per_doctor": service.get_appointments_per_doctor(
            start_date, end_date
        ),  # Expects datetime, correct
        "appointment_status_overview": service.get_appointment_status_overview(),  # Correct
        "patient_demographics": service.get_patient_demographics(),  # Correct
        "report_period": {
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
        },
    }
