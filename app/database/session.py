from sqlalchemy.ext.asyncio import create_async_engine
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlmodel import SQLModel
from typing import AsyncGenerator, Annotated
from fastapi import Depends

from app.core.config import settings

# Database URL
DATABASE_URL_STR = str(settings.DATABASE_URL)

# Async Database Engine - (MYSQL)
engine = create_async_engine(
    DATABASE_URL_STR,
    echo=True, # Enable SQL query logging, Remove for production
    pool_pre_ping=True,
    pool_recycle=300,
)

# Async Session Factory
async_session_maker = sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False
)

async def create_db_and_tables():
    """Create tables if they don't exist"""
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)

# Dependency to create db session in endpoints
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with async_session_maker() as session:
        yield session
