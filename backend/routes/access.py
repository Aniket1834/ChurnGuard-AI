
from fastapi import APIRouter, Depends

from backend.core.dependencies import require_roles
from backend.models.user import User, UserRole

router = APIRouter(
    prefix="/api/access",
    tags=["Role-Based Access Control"]
)


# ADMIN ONLY
@router.get("/admin")
def admin_dashboard(
    current_user: User = Depends(
        require_roles(UserRole.ADMIN)
    )
):
    return {
        "message": "Admin access granted",
        "user": current_user.full_name,
        "role": current_user.role.value
    }


# DATA SCIENTIST ONLY
@router.get("/data-scientist")
def data_scientist_dashboard(
    current_user: User = Depends(
        require_roles(UserRole.DATA_SCIENTIST)
    )
):
    return {
        "message": "Data Scientist access granted",
        "user": current_user.full_name,
        "role": current_user.role.value
    }


# RETENTION MANAGER ONLY
@router.get("/retention-manager")
def retention_dashboard(
    current_user: User = Depends(
        require_roles(UserRole.RETENTION_MANAGER)
    )
):
    return {
        "message": "Retention Manager access granted",
        "user": current_user.full_name,
        "role": current_user.role.value
    }
