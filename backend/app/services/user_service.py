from fastapi import HTTPException

from app.core.security import (
    create_access_token,
    hash_password,
    verify_password,
)

from app.repositories.user_repository import (
    create_user,
    find_user_by_email,
)

from app.services.account_service import create_initial_account


def register_user(
    name: str,
    email: str,
    password: str,
):
    existing_user = find_user_by_email(email)

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email already registered",
        )

    password_hash = hash_password(password)

    user = create_user(
        name=name,
        email=email,
        password_hash=password_hash,
    )

    create_initial_account(user["id"])

    return user


def login_user(
    email: str,
    password: str,
):
    user = find_user_by_email(email)

    if not user:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
        )

    if not verify_password(
        password,
        user["password_hash"],
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
        )

    token = create_access_token(
        str(user["_id"])
    )

    return {
        "access_token": token,
        "token_type": "bearer",
    }