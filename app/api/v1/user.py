from fastapi import APIRouter, HTTPException, Depends
from datetime import datetime, timezone

from app.api.deps import get_active_user, token_payload, DBSession
from app.models.user import User, UserRead
from app.schemas.user import UserUpdate

user_router = APIRouter(
    prefix="/api/v1",
    tags=["protected"],
    dependencies=[Depends(token_payload)]
)

@user_router.get("/user/details/profile", response_model=UserRead)
async def get_user_details(user = Depends(get_active_user)):
    return user

@user_router.patch("/user/details/profile/{userId}", response_model=UserRead)
async def update_user_details(userId: int, update_data: UserUpdate, db: DBSession, user: User = Depends(get_active_user)):
    if (user.id != userId):
        raise HTTPException(status_code=204)

    update_dict = update_data.model_dump(exclude_unset=True)    
    for key, value in update_dict.items():
        setattr(user, key, value)
    user.updated_at = datetime.now(timezone.utc)
    db.add(user)
    await db.commit()
    await db.refresh(user)

    return user

@user_router.delete("/user/details/profile/{userId}")
async def delete_user(userId: int, db: DBSession, user: User = Depends(get_active_user)):
    if (user.id != userId):
        raise HTTPException(status_code=204, detail="User not found")
    user.deleted_at = datetime.now(timezone.utc)
    user.updated_at = datetime.now(timezone.utc)
    db.add(user)
    await db.commit()
    return {
        "details": "User has been deleted successfully."
    }