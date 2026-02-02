from sqlmodel import select
from sqlalchemy.ext.asyncio.session import AsyncSession
from datetime import datetime, timezone

from app.models.friend import FriendRequest, FriendStatus
from app.models.user import User

async def create_friend_request(db: AsyncSession, sender_id: int, receiver_id: int) -> FriendRequest:
    request = FriendRequest(sender_id=sender_id, receiver_id=receiver_id)
    db.add(request)
    await db.commit()
    await db.refresh(request)
    return request

async def get_friend_request(db: AsyncSession, request_id: int) -> FriendRequest | None:
    return await db.get(FriendRequest, request_id)

async def update_friend_request_status(db: AsyncSession, request: FriendRequest, status: FriendStatus) -> FriendRequest:
    request.status = status
    request.updated_at = datetime.now(timezone.utc)
    db.add(request)
    await db.commit()
    await db.refresh(request)
    return request

async def get_incoming_friend_requests(db: AsyncSession, user_id: int) -> list[FriendRequest]:
    statement = select(FriendRequest).where(FriendRequest.receiver_id == user_id)
    result = await db.execute(statement)
    return result.all()

async def get_outgoing_friend_requests(db: AsyncSession, user_id: int) -> list[FriendRequest]:
    statement = select(FriendRequest).where(FriendRequest.sender_id == user_id)
    result = await db.execute(statement)
    return result.all()

async def get_friends(db: AsyncSession, user_id: int) -> list[User]:
    statement = select(User).where(
        (FriendRequest.receiver_id == user_id) 
        | (FriendRequest.sender_id == user_id), 
        FriendRequest.status == FriendStatus.ACCEPTED).join(
            FriendRequest, (User.id == FriendRequest.receiver_id) | (User.id == FriendRequest.sender_id))
    result = await db.execute(statement)
    return result.all()