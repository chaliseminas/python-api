import secrets, base64
from datetime import datetime, timedelta, timezone
from jose import JWTError, jwt
from passlib.context import CryptContext
import hashlib

from app.core.config import settings
from app.models.user import User

pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")

def generate_refresh_token() -> str:
    """
    Generate a long, beautiful, base64url-encoded refresh token.
    Uses SHA-256 to keep hashed version fixed & short for bcrypt.
    """
    raw_bytes = secrets.token_bytes(128)
    digest_hex = hashlib.sha256(raw_bytes).hexdigest()
    token = base64.urlsafe_b64encode(digest_hex.encode('utf-8')).decode('utf-8').rstrip('=')
    return token

def hash_refresh_token(token: str) -> str:
    """
    Hash the refresh token for storage.
    Input is always ~64 hex chars → safely under bcrypt 72-byte limit.
    """
    return pwd_context.hash(token)

def verify_refresh_token(plain_token: str, hashed_token: str) -> bool:
    """
    Verify refresh token against stored hash.
    """
    return pwd_context.verify(plain_token, hashed_token)

def create_access_token(user: User) -> str:
    expire = datetime.now(timezone.utc) + timedelta(seconds=settings.JWT_ACCESS_TOKEN_EXPIRE_IN_SECONDS)
    payload = {
        "sub": str(user.id),
        "exp": expire,
        "params": {
            "id": user.id,
            "google_id": user.google_id,
            "email": user.email,
            "username": user.username,
            "full_name": user.full_name,
            "picture": user.picture
        }
    }
    return jwt.encode(
        payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM
    )

def decode_access_token(token: str) -> dict | None:
    try:
        payload = jwt.decode(
            token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM]
        )
        return payload
    except JWTError as e:
        return None