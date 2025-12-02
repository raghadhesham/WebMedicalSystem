from fastapi import FastAPI
from app.api.endpoints import appointments, reports, medical_records


app = FastAPI(
    title="Medical Appointment Core Logic API",
    description="API for appointment booking, conflict checking, and availability.",
)

# API Routers
app.include_router(
    appointments.router, prefix="/api/v1/appointments", tags=["Appointments"]
)
app.include_router(
    medical_records.router,
    prefix="/api/v1",  # The prefix is already in the router
    tags=["Medical Records"],
)
app.include_router(reports.router, prefix="/api/v1", tags=["Reports"])

# You can run this file using: uvicorn main:app --reload
