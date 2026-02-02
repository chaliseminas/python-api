from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import SQLModel
from app.database.session import engine

from app.core.config import settings
from app.api.v1.auth import auth_router as auth_router
from app.api.v1.user import user_router as user_router
from app.api.v1.friend import friend_router as friend_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)
    yield
    # Shutdown (if needed in the future)


# FastAPI application
app = FastAPI(
    title="Chat App",
    description="A chat application API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    """Root endpoint - API health check"""
    return {
        "message": "SD Chat API is running! 🚀",
        "version": "1.0.0",
        "environment": settings.ENVIRONMENT,
        "google_oauth_ready": bool(settings.GOOGLE_CLIENT_ID),
        "docs": "/docs",
        "redoc": "/redoc"
    }

app.include_router(auth_router)
app.include_router(user_router)
app.include_router(friend_router)