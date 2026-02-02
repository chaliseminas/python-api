from fastapi import APIRouter, Depends, Body
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession
from google.oauth2 import id_token
from google.auth.transport import requests
import httpx

from app.core.config import settings
from app.database.session import get_db
from app.auth.jwt import create_access_token, decode_access_token
from app.crud.user import get_user_by_google_id, create_or_update_user_from_google, update_refresh_token, validate_refresh_token
from app.core.exceptions import AuthException, ValidationException, ServerException
from app.auth.google import get_google_flow, get_google_user_info

auth_router = APIRouter(prefix="/api/v1/auth", tags=["auth"])

# For mobile apps
@auth_router.post("/google/login")
async def google_login_mobile(
    google_token: str = Body(..., embed=True),
    db: AsyncSession = Depends(get_db)
):
    try:
        id_info = id_token.verify_oauth2_token(
            google_token,
            requests.Request(),
            settings.GOOGLE_CLIENT_ID
        )

        if id_info["aud"] != settings.GOOGLE_CLIENT_ID:
            raise ValueError("Invalid user.")

        google_id = id_info["sub"]
        email = id_info["email"]
        full_name = id_info.get("name")
        picture = id_info.get("picture")

        user = await create_or_update_user_from_google(
            db, google_id=google_id, email=email, full_name=full_name, picture=picture
        )

        # Generate new refresh token (overwrites old one)
        refresh_token = await update_refresh_token(db, user)

        # Generate access token
        access_token = create_access_token(user)

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "expires_in": settings.JWT_ACCESS_TOKEN_EXPIRE_IN_SECONDS
        }

    except ValueError as e:
        raise ValidationException(detail=f"Login failed: {str(e)}")
    except Exception as e:
        raise ServerException(detail=f"Login failed: {str(e)}")

#Refresh Token Logic
@auth_router.post("/refresh-token")
async def refresh_token(refresh_token: str = Body(...), db: AsyncSession = Depends(get_db)):
    try:
        # Decode to get user google_id (assuming sub is google_id)
        payload = decode_access_token(refresh_token)
        if not payload:
            raise AuthException("Invalid refresh token format")

        google_id = payload.get("sub")
        if not google_id:
            raise AuthException("Invalid refresh token data")

        user = await get_user_by_google_id(db, google_id)
        if not user:
            raise AuthException("User not found")

        is_valid = await validate_refresh_token(db, refresh_token, user.id)  # Validates against stored hash
        if not is_valid:
            raise AuthException("Refresh token invalid or expired")

        # Generate new access token
        new_access_token = create_access_token(user)

        return {
            "access_token": new_access_token,
            "token_type": "bearer",
            "expires_in": settings.JWT_ACCESS_TOKEN_EXPIRE_IN_SECONDS
        }

    except AuthException as e:
        raise e
    except ValueError as e:
        raise ValidationException(detail=str(e))
    except Exception as e:
        raise ServerException(detail=str(e))


# For web Versions
@auth_router.get("/google/login/web")
async def google_login():
    """Generate google auth url and redirect url"""
    flow = get_google_flow()
    authorization_url = flow.authorization_url(
        access_typr = "offline",
        include_granted_scopes = "true",
        prompt="consent"
    )
    return RedirectResponse(authorization_url)


@auth_router.get("/google/callback")
async def google_callback(code: str, db: AsyncSession = Depends(get_db)):
    """Handle User create or login"""
    try:
        flow = get_google_flow()
        flow.fetch_token(code=code)
        credentials = flow.credentials
        user_info = await get_google_user_info(credentials.token)

        google_id = user_info["sub"]
        email = user_info["email"]
        full_name = user_info.get("name")
        picture = user_info.get("picture")

        user = await create_or_update_user_from_google(
            db, google_id=google_id, email=email, full_name=full_name, picture=picture
        )

        # Generate new refresh token (overwrites old one)
        refresh_token = await update_refresh_token(db, user)

        # Generate access token
        access_token = create_access_token({"sub": user.google_id})

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "expires_in": settings.JWT_ACCESS_TOKEN_EXPIRE_IN_SECONDS
        }

    except ValueError as e:
        raise ValidationException(detail=str(e))
    except httpx.HTTPStatusError as e:
        raise AuthException(detail=str(e))
    except Exception as e:
        raise ServerException(detail=str(e))