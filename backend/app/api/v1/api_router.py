"""Main API router."""
from fastapi import APIRouter

from app.api.v1.auth.router import router as auth_router
from app.api.v1.users.router import router as users_router
from app.api.v1.patients.router import router as patients_router
from app.api.v1.doctors.router import router as doctors_router
from app.api.v1.nurses.router import router as nurses_router
from app.api.v1.appointments.router import router as appointments_router
from app.api.v1.ai.router import router as ai_router
from app.api.v1.admin.router import router as admin_router

api_router = APIRouter()

# Include all routers
api_router.include_router(auth_router)
api_router.include_router(users_router, prefix="/users", tags=["Users"])
api_router.include_router(patients_router, prefix="/patients", tags=["Patients"])
api_router.include_router(doctors_router, prefix="/doctors", tags=["Doctors"])
api_router.include_router(nurses_router, prefix="/nurses", tags=["Nurses"])
api_router.include_router(appointments_router, prefix="/appointments", tags=["Appointments"])
api_router.include_router(ai_router, prefix="/ai", tags=["AI/ML"])
api_router.include_router(admin_router, prefix="/admin", tags=["Admin"])
