from fastapi import APIRouter, HTTPException, status, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select
from datetime import datetime, timezone

from app.api.deps import get_active_user, DBSession, token_payload
from app.models.user import User, UserRead
from app.models.friend import FriendRequest, FriendStatus, FirendRequestAction
from app.crud.friend import create_friend_request, update_friend_request_status, get_friend_request, get_incoming_friend_requests, get_outgoing_friend_requests

friend_router = APIRouter(
    prefix="/api/v1",
    tags=["protected"],
    dependencies=[Depends(token_payload)]
)

@friend_router.get("/users/{user_id}/friend/search", response_model=list[UserRead])
async def search_user(db: DBSession, user_id: int, query: str = Query(..., min_length=1)):
    statement = select(User).where(
        (User.username.ilike(f"%{query}%")) |
        (User.email.ilike(f"%{query}%")) |
        (User.full_name.ilike(f"%{query}%")),
        User.deleted_at.is_(None),
        User.id != user_id
    )
    result = await db.execute(statement)
    users = result.scalars().all()
    return users

@friend_router.post("/users/{user_id}/friend/requests/{receiver_id}", status_code=status.HTTP_200_OK)
async def send_friend_request(
    user_id: int,
    receiver_id: int,
    db: DBSession
) : 
    receiver = await db.get(User, receiver_id)
    if receiver.deleted_at is not None:
        raise HTTPException(204, None)
    
    if user_id == receiver_id:
        raise HTTPException(204)
    
    statement = select(FriendRequest).where(
        FriendRequest.sender_id == user_id,
        FriendRequest.receiver_id == receiver_id
    )

    existing = await db.execute(statement)
    if existing.first() is not None:
        raise HTTPException(400, "Request already sent")
    
    await create_friend_request(db, user_id, receiver_id)
    return {"message": "Friend request has been sent."}

@friend_router.patch("/users/{user_id}/friend/requests/{request_id}", status_code=status.HTTP_200_OK)
async def handle_friend_request(
    user_id: int,
    request_id: int,
    action_data: FirendRequestAction,
    db: DBSession
):
    request = await get_friend_request(db, request_id)
    if not request:
        raise HTTPException(status_code=204)
    
    if user_id == request.sender_id:
        raise HTTPException(status_code=204)
    
    if action_data.action == "accept":
        status = FriendStatus.ACCEPTED
    elif action_data.action == "reject":
        status = FriendStatus.REJECTED
    else:
        raise HTTPException(status_code=400, detail="Invalid action.")
    
    await update_friend_request_status(db, request, status)

    return {
        "message": f"Friend request has been {action_data.action}ed."
    }

@friend_router.get("/users/{user_id}/friend/requests/incoming")
async def get_incoming_requests(user_id: int, db: DBSession):
    return await get_incoming_friend_requests(db, user_id)

@friend_router.get("/users/{user_id}/friend/requests/outgoing")
async def get_outgoing_requests(user_id: int, db: DBSession):
    return await get_outgoing_friend_requests(db, user_id)

@friend_router.get("/users/{user_id}/friends")
async def get_friends(userId: int, db: DBSession):
    return await get_friends(db, userId)
