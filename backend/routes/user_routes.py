
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database.database import get_db
from backend.schemas import UserRegistration, UserLogin

from backend.services.user_service import (
    register_user,
    authenticate_user
)


router = APIRouter(
    prefix="/users",
    tags=["User Module"]
)


@router.post("/register")
def register_user_endpoint(
    request: UserRegistration,
    db: Session = Depends(get_db)
):
    try:
        user = register_user(db, request)

        return {
            "message": "User registered successfully",
            "username": user.username,
            "user_type": user.user_type
        }

    except ValueError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error)
        )


@router.post("/login")
def login_user_endpoint(
    request: UserLogin,
    db: Session = Depends(get_db)
):
    try:
        user = authenticate_user(
            db,
            request.username,
            request.password
        )

        return {
            "message": "Login successful",
            "username": user.username,
            "user_type": user.user_type
        }

    except ValueError:
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password."
        )
