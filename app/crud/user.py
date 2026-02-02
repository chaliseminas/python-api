from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from datetime import datetime, timezone

from app.auth.jwt import hash_refresh_token, verify_refresh_token, generate_refresh_token
from app.models.user import User

async def get_user_by_google_id(db: AsyncSession, google_id: str) -> User | None:
    statement = select(User).where(User.google_id == google_id)
    result = await db.exec(statement)
    return result.first()

async def create_or_update_user_from_google(
    db: AsyncSession,
    google_id: str,
    email: str,
    full_name: str | None = None,
    picture: str | None = None,
) -> User:
    user = await get_user_by_google_id(db, google_id)
    
    if user:
        if user.deleted_at is None:
            return user
        user.email = email
        user.full_name = full_name
        user.picture = picture
        user.username = email.split("@")[0],
        user.deleted_at = None
        user.created_at = datetime.now(timezone.utc)
        user.updated_at = datetime.now(timezone.utc)
        return user
    else:
        # Create new
        user = User(
            google_id=google_id,
            email=email,
            username=email.split("@")[0],
            full_name=full_name,
            picture=picture,
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc)
        )
        db.add(user)
    
    await db.commit()
    await db.refresh(user)
    return user

async def update_refresh_token(db: AsyncSession, user: User) -> str:
    """Generate new refresh token, hash it, store on user, and return plain token"""
    plain_token = generate_refresh_token()
    hashed = hash_refresh_token(plain_token)
    
    user.hashed_refresh_token = hashed
    await db.commit()
    await db.refresh(user)
    
    return plain_token

async def validate_refresh_token(db: AsyncSession, plain_token: str, user_id: int) -> User | None:
    user = await db.get(User, user_id)
    if not user or not user.hashed_refresh_token:
        return None
    
    if verify_refresh_token(plain_token, user.hashed_refresh_token):
        return user
    return None