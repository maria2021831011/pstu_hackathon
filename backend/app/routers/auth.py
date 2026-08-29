from fastapi import APIRouter, HTTPException, Request, status

from app.schemas.user import (
    TokenResponse,
    UserLogin,
    UserRegister,
    UserResponse,
)

from app.services.user_service import (
    login_user,
    register_user,
)
from app.services.audit_service import log_event


router = APIRouter(
    prefix="/api/v1/auth",
    tags=["Authentication"],
)


@router.post(
    "/register",
    response_model=UserResponse,
)
def register(data: UserRegister, request: Request):

    result = register_user(
        name=data.name,
        email=data.email,
        password=data.password,
    )
    user_id = None
    try:
        user_id = str(getattr(result, "id", "") or "")
    except Exception:
        user_id = None
    log_event(
        user_id=user_id,
        action="user.register",
        request=request,
        resource="user",
        resource_id=user_id,
        metadata={"email": data.email},
    )
    return result


@router.post(
    "/login",
    response_model=TokenResponse,
)
def login(data: UserLogin, request: Request):
    try:
        result = login_user(
            email=data.email,
            password=data.password,
        )
    except HTTPException as exc:
        log_event(
            user_id=None,
            action="user.login",
            request=request,
            status="failure",
            metadata={"email": data.email, "reason": str(exc.detail)},
        )
        raise
    user_id = None
    try:
        user_id = str(getattr(result, "user_id", "") or getattr(result, "id", "") or "")
    except Exception:
        user_id = None
    log_event(
        user_id=user_id,
        action="user.login",
        request=request,
        resource="user",
        resource_id=user_id,
        metadata={"email": data.email},
    )
    return result