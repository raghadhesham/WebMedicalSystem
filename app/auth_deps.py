from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from db.models import User, Role
from app.dependencies import get_db
import secrets

security = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
):
    """
    Simple token-based authentication using user ID from token
    Token format: "user_{id}" (e.g., "user_123")
    """
    try:
        # Extract user ID from token
        token = credentials.credentials
        if not token.startswith("user_"):
            raise ValueError("Invalid token format")

        user_id = int(token[5:])  # Remove "user_" prefix

        user = db.query(User).filter(User.user_id == user_id).first()

        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found"
            )
        return user

    except (ValueError, IndexError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token",
        )


def require_role(required_role_name: str):
    """
    Role checker that matches the Role model structure.
    In your models, Role has 'role_name' column, not an Enum.
    """

    def role_checker(current_user: User = Depends(get_current_user)):
        # Check if user's role matches the required role name
        if not current_user.role or not secrets.compare_digest(
            current_user.role.role_name, required_role_name
        ):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Requires {required_role_name} role",
            )
        return current_user

    return role_checker


# Specific role dependencies - using string role names that match your Role model
require_patient = require_role("PATIENT")
require_doctor = require_role("DOCTOR")
require_admin = require_role("ADMIN")

## Alternative approach if you want to use role IDs instead of names:
# def require_role_id(required_role_id: int):
#     """
#     Role checker using role_id instead of role_name.
#     This might be more efficient for database queries.
#     """
#     def role_checker(current_user: User = Depends(get_current_user)):
#         if not current_user.role or current_user.role.role_id != required_role_id:
#             raise HTTPException(
#                 status_code=status.HTTP_403_FORBIDDEN,
#                 detail=f"Requires role ID {required_role_id}"
#             )
#         return current_user
#     return role_checker

## If using role IDs, you would define them like this:
# require_patient = require_role_id(1)  ## assuming PATIENT has role_id = 1
# require_doctor = require_role_id(2)   ## assuming DOCTOR has role_id = 2
# require_admin = require_role_id(3)    ## assuming ADMIN has role_id = 3
