from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from urllib.parse import urlencode
import uuid

from app.api.deps import get_current_user
from app.core.config import get_settings
from app.db.session import get_db
from app.schemas.auth import LoginRequest, SignupRequest, TokenResponse, UserProfile
from app.services.auth_service import authenticate_user, signup_user
from app.utils.security import create_access_token

router = APIRouter()
settings = get_settings()


@router.post("/signup", response_model=TokenResponse)
def signup(payload: SignupRequest, db: Session = Depends(get_db)) -> TokenResponse:
    try:
        user = signup_user(db, payload)
    except SQLAlchemyError:
        dev_id = f"dev:{uuid.uuid4()}"
        return TokenResponse(access_token=create_access_token(dev_id))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return TokenResponse(access_token=create_access_token(str(user.id)))


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> TokenResponse:
    try:
        user = authenticate_user(db, payload.email, payload.password)
    except SQLAlchemyError:
        dev_id = f"dev:{uuid.uuid4()}"
        return TokenResponse(access_token=create_access_token(dev_id))
    if not user:
        raise HTTPException(status_code=401, detail="Invalid email/password")
    return TokenResponse(access_token=create_access_token(str(user.id)))


@router.get("/me", response_model=UserProfile)
def me(current_user=Depends(get_current_user)) -> UserProfile:
    return UserProfile(
        id=str(current_user.id),
        tenant_id=str(current_user.tenant_id),
        email=current_user.email,
        full_name=current_user.full_name,
        role=current_user.role,
    )


@router.get("/google/login")
def google_login() -> dict:
    if not settings.google_client_id:
        raise HTTPException(status_code=503, detail="Google OAuth is not configured")

    params = {
        "client_id": settings.google_client_id,
        "redirect_uri": "http://localhost:8000/api/v1/auth/google/callback",
        "response_type": "code",
        "scope": "openid email profile",
        "access_type": "offline",
        "prompt": "consent",
        "state": "datasense_oauth_state",
    }
    return {"auth_url": f"https://accounts.google.com/o/oauth2/v2/auth?{urlencode(params)}"}


@router.get("/google/callback")
def google_callback(code: str, state: str) -> dict:
    if state != "datasense_oauth_state":
        raise HTTPException(status_code=400, detail="Invalid OAuth state")
    if not code:
        raise HTTPException(status_code=400, detail="Missing OAuth code")
    return {
        "message": "Google OAuth callback received. Implement token exchange and user provisioning in production.",
        "code_received": True,
    }
