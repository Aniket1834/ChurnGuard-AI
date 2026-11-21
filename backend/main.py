
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from backend.database.dependencies import get_db

# Import API routers
from backend.routes.customer import router as customer_router
from backend.routes.auth import router as auth_router
from backend.routes.access import router as access_router
from backend.routes.users import router as users_router
from backend.routes.prediction import router as prediction_router


# Initialize FastAPI application
app = FastAPI(
    title="ChurnGuard AI API",
    description="Customer Churn Intelligence and Prediction Platform",
    version="1.0.0"
)


# Register API routers
app.include_router(customer_router)
app.include_router(auth_router)
app.include_router(access_router)
app.include_router(users_router)
app.include_router(prediction_router)


# HOME ENDPOINT
@app.get("/", tags=["General"])
def home():
    return {
        "message": "Welcome to ChurnGuard AI API",
        "status": "running"
    }


# APPLICATION HEALTH CHECK
@app.get("/health", tags=["General"])
def health_check():
    return {
        "status": "healthy",
        "application": "ChurnGuard AI"
    }


# DATABASE HEALTH CHECK
@app.get("/health/database", tags=["General"])
def database_health(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))

        return {
            "status": "connected",
            "database": "churnguard_ai",
            "message": "MySQL connection successful!"
        }

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Database connection failed"
        )
