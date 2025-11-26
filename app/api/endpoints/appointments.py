from fastapi import APIRouter, Depends, HTTPException, status
from app.dependencies import get_appointment_service
from app.services.appointment import (
    AppointmentService,
    AppointmentConflictError,
    SlotOutsideWorkingHoursError,
    AppointmentNotFoundError,
)
from app.schemas import (
    AppointmentCreate,
    AppointmentDB,
    AppointmentModify,
    AppointmentStatus,
)
from datetime import date, datetime
from typing import List

router = APIRouter()


# =========================================================================
# 1. APPOINTMENT LOGIC (BOOKING)
# =========================================================================
@router.post(
    "/book",
    response_model=AppointmentDB,
    status_code=status.HTTP_201_CREATED,
    summary="Book a new medical appointment (Includes Overlap Detection)",
)
async def book_new_appointment(
    data: AppointmentCreate,
    service: AppointmentService = Depends(get_appointment_service),
):
    """
    Handles appointment creation. Checks for conflicts and working hours.
    """
    try:
        return await service.book_appointment(data)
    except AppointmentConflictError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))
    except SlotOutsideWorkingHoursError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except AppointmentNotFoundError as e:  # e.g., if the doctor_id is not found
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


# =========================================================================
# 2. AVAILABILITY
# =========================================================================
@router.get(
    "/availability/{doctor_id}/{target_date}",
    response_model=List[datetime],
    summary="Retrieve available time slots for a doctor on a specific date",
)
async def get_doctor_availability(
    doctor_id: int,
    target_date: date,
    service: AppointmentService = Depends(get_appointment_service),
):
    return await service.get_availability(doctor_id, target_date)


# =========================================================================
# 3. CANCEL LOGIC
# =========================================================================
@router.patch(
    "/{appointment_id}/cancel",
    status_code=status.HTTP_200_OK,
    summary="Cancel an existing appointment",
)
async def cancel_appointment(
    appointment_id: int, service: AppointmentService = Depends(get_appointment_service)
):
    try:
        await service.cancel_appointment(appointment_id, AppointmentStatus.CANCELLED)
        return {"message": f"Appointment {appointment_id} cancelled successfully."}
    except AppointmentNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except ValueError as e:  # Catches other potential validation errors
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


# =========================================================================
# 4. MODIFY LOGIC
# =========================================================================
@router.patch(
    "/{appointment_id}/modify",
    response_model=AppointmentDB,
    summary="Modify the time of an existing appointment (Includes Overlap Detection)",
)
async def modify_appointment_time(
    appointment_id: int,
    data: AppointmentModify,
    service: AppointmentService = Depends(get_appointment_service),
):
    try:
        return await service.modify_appointment(appointment_id, data)
    except AppointmentConflictError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))
    except (SlotOutsideWorkingHoursError, ValueError) as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except AppointmentNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
