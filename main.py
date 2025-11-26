from fastapi import FastAPI
from app.api.endpoints import appointments

app = FastAPI(
    title="Medical Appointment Core Logic API",
    description="API for appointment booking, conflict checking, and availability."
)

# Include your appointments router
app.include_router(appointments.router, prefix="/api/v1/appointments", tags=["Appointments"])

# You can run this file using: uvicorn main:app --reload