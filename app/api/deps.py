from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, ExpiredSignatureError
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Annotated

from app.auth.jwt import decode_access_token
from app.database.session import get_db
from app.models.user import User

DBSession = Annotated[AsyncSession, Depends(get_db)]

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

async def token_payload(token: str = Depends(oauth2_scheme)):
    token_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Unauthorized"
    )
    try:
        if (token is None):
            raise token_exception
        payload = decode_access_token(token)
        if (payload is None):
            raise token_exception
        return payload
    
    except ExpiredSignatureError:
        raise token_exception
    
    except JWTError:
        raise token_exception
    
async def get_active_user(db: DBSession, user_payload: dict = Depends(token_payload)) -> User:
    try:
        user_id = user_payload.get("params").get("id")
        if not user_id:
            raise HTTPException(
                status_code=401,
                detail="User not found."
            )
        user = await db.get(User, user_id)
        if not user:
            raise HTTPException(
                status_code=401,
                detail="User not found."
            )
        if user.deleted_at is not None:
            raise HTTPException(
                status_code=401,
                detail="User not found."
            )
        return user
    except HTTPException as ex:
        raise ex