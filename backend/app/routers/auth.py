from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.entities import User, UserRole
from app.repositories.auth_repository import get_user_by_email
from app.schemas.auth import LoginRequest, RegisterRequest, UserRead
from app.schemas.common import TokenResponse
from app.services.auth_service import authenticate_user, create_access_token, get_current_user, hash_password
from app.services.audit_service import log_action


router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserRead)
def register(payload: RegisterRequest, db: Annotated[Session, Depends(get_db)]) -> User:
    existing = get_user_by_email(db, payload.email)
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="User already exists")

    user = User(email=payload.email, password_hash=hash_password(payload.password), role=payload.role or UserRole.analyst)
    db.add(user)
    log_action(db, user, "auth.register", "User", payload.email)
    db.commit()
    db.refresh(user)
    return user


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Annotated[Session, Depends(get_db)]) -> TokenResponse:
    user = authenticate_user(db, payload.email, payload.password)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")

    token = create_access_token(user.email, user.role.value)
    return TokenResponse(
        access_token=token,
        user={"id": user.id, "email": user.email, "role": user.role.value},
    )


@router.get("/me", response_model=UserRead)
def me(current_user: Annotated[User, Depends(get_current_user)]) -> User:
    return current_user
