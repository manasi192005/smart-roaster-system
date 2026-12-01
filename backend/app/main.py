from app.db.database import Base, engine
from app.db import models
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api.routes.employees import router as employee_router
from app.api.routes.brands import router as brand_router
from app.api.routes.processes import router as process_router
from app.api.routes.assignments import router as assignment_router
from app.api.routes.pods import router as pod_router
from app.api.routes.availability import router as availability_router
from app.api.routes.leaves import router as leave_router
from app.api.routes.weekly_offs import router as weekly_off_router
from app.api.routes.calendar import router as calendar_router
from app.api.routes.validation import router as validation_router
from app.api.routes.roster import router as roster_router
from app.api.routes.crud import router as crud_router
from app.api.routes.roster_edit import router as roster_edit_router
from app.db.seed import seed_database


Base.metadata.create_all(bind=engine)
# Auto-seed on startup if empty
try:
    seed_database()
except Exception as e:
    print("Auto-seed notice:", e)

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Smart Roster Management API",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(employee_router)
app.include_router(brand_router)
app.include_router(process_router)
app.include_router(assignment_router)
app.include_router(pod_router)
app.include_router(availability_router)
app.include_router(leave_router)
app.include_router(weekly_off_router)
app.include_router(calendar_router)
app.include_router(validation_router)
app.include_router(roster_router)

app.include_router(crud_router)
app.include_router(roster_edit_router)


@app.get("/")
def home():
    return {
        "message": "Smart Roster Management API is running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "Smart Roster Management System"
    }


@app.post("/seed")
def trigger_seed():
    seed_database()
    return {"message": "Database seeded successfully with 32 employees, 5 pods, and 12 brands"}
