from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from src.auth.auth import (
    register_user,
    login_user,
    authenticate_token,
    logout_user
)


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


# =========================================================
# REQUEST MODELS
# =========================================================

class RegisterRequest(BaseModel):
    name: str
    email: str
    password: str


class LoginRequest(BaseModel):
    email: str
    password: str


class LogoutRequest(BaseModel):
    token: str


class MeRequest(BaseModel):
    token: str


# =========================================================
# SIMPLE EMAIL VALIDATION
# =========================================================

def validate_email(email: str):

    email = email.strip()

    if not email:
        return False

    if "@" not in email:
        return False

    if "." not in email.split("@")[-1]:
        return False

    if " " in email:
        return False

    return True


# =========================================================
# REGISTER
# =========================================================

@router.post("/register")
def register(request: RegisterRequest):

    if not validate_email(request.email):

        raise HTTPException(
            status_code=400,
            detail="Enter a valid email address."
        )

    success, result = register_user(
        name=request.name,
        email=request.email,
        password=request.password
    )

    if not success:

        raise HTTPException(
            status_code=400,
            detail=result
        )

    return {
        "success": True,
        "message": "Account created successfully.",
        "user": result
    }


# =========================================================
# LOGIN
# =========================================================

@router.post("/login")
def login(request: LoginRequest):

    if not validate_email(request.email):

        raise HTTPException(
            status_code=400,
            detail="Enter a valid email address."
        )

    success, result = login_user(
        email=request.email,
        password=request.password
    )

    if not success:

        raise HTTPException(
            status_code=401,
            detail=result
        )

    return {
        "success": True,
        "message": "Login successful.",
        "token": result["token"],
        "user": result["user"]
    }


# =========================================================
# LOGOUT
# =========================================================

@router.post("/logout")
def logout(request: LogoutRequest):

    logout_user(
        request.token
    )

    return {
        "success": True,
        "message": "Logged out successfully."
    }


# =========================================================
# CURRENT USER
# =========================================================

@router.post("/me")
def current_user(request: MeRequest):

    user = authenticate_token(
        request.token
    )

    if not user:

        raise HTTPException(
            status_code=401,
            detail="Invalid or expired session."
        )

    return {
        "success": True,
        "user": {
            "id": user["id"],
            "name": user["name"],
            "email": user["email"]
        }
    }