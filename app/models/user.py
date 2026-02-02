from sqlmodel import SQLModel, Field, Relationship
from typing import Optional
from datetime import datetime, timezone

from app.models.friend import FriendRequest
    
class UserBase(SQLModel):
    id: Optional[int] = Field(default=None, primary_key=True)
    email: str = Field(unique=True, index=True, nullable=False)
    google_id: str = Field(unique=True, index=True, nullable=False)
    username: Optional[str] = Field(default=None)
    full_name: Optional[str] = Field(default=None)
    picture: Optional[str] = Field(default=None)

class User(UserBase, table=True):
    hashed_refresh_token: Optional[str] = Field(default=None)
    created_at: datetime = Field(default_factory=datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=datetime.now(timezone.utc))
    deleted_at: Optional[datetime] = Field(default=None, nullable=True)

    sent_requests: list["FriendRequest"] = Relationship(back_populates="sender", sa_relationship_kwargs={"foreign_keys": "[FriendRequest.sender_id]"})
    received_requests: list["FriendRequest"] = Relationship(back_populates="receiver", sa_relationship_kwargs={"foreign_keys": "[FriendRequest.receiver_id]"})
    
    @property
    async def friend(self):
        pass

class UserCreate(UserBase):
    pass

class UserRead(UserBase):
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True