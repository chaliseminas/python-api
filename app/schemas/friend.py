from pydantic import BaseModel
from typing import Optional
from datetime import datetime, timezone

from app.models.user import UserRead

class FriendRequestCreate(BaseModel):
    receiver_id: int

class FriendReqeuestRead(BaseModel):
    id: int
    sender: UserRead
    receiver: UserRead
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class FriendRequestUpdate(BaseModel):
    status: str