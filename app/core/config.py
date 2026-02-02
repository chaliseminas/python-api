from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import AnyUrl, Field, ValidationError

class MySQLUrl(AnyUrl):
    """Custom URL type to allow MySQL schemes"""
    allowed_schemes = {
        "mysql",
        "mysql+aiomysql",
        "mysql+pymysql",
        "postgresql",
        "postgresql+asyncpg",
        "postgresql+psycopg2",
        # Add more if needed later
    }

class Settings(BaseSettings):
    # Model Config: Automatically load from .env files
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="forbid"
    )

    # Database
    DATABASE_URL: MySQLUrl = Field(..., env="DATABASE_URL", description="Database connection URL")

    # Google Auth
    GOOGLE_CLIENT_ID: str = Field(..., env="GOOGLE_CLIENT_ID", description="Google OAuth Client ID")
    GOOGLE_CLIENT_SECRET: str = Field(..., env="GOOGLE_CLIENT_SECRET", description="Google OAuth Client Secret")
    GOOGLE_REDIRECT_URI: str = Field(..., env="GOOGLE_REDIRECT_URI", description="Google OAuth Redirect URI")
    GOOGLE_AUTH_URI: str = Field(..., env="GOOGLE_AUTH_URI", description="Google OAuth AUTH URI")
    GOOGLE_TOKEN_URI: str = Field(..., env="GOOGLE_TOKEN_URI", description="Google OAuth TOKEN URI")

    # JWT
    JWT_SECRET_KEY: str = Field(..., env="JWT_SECRET_KEY", description="Secret key for JWT encoding and decoding")
    JWT_ALGORITHM: str = Field(default="HS256", env="JWT_ALGORITHM", description="Algorithm used for JWT")
    JWT_ACCESS_TOKEN_EXPIRE_IN_SECONDS: int = Field(default=2592000, env="JWT_ACCESS_TOKEN_EXPIRE_IN_SECONDS", description="Access token expiration time in seconds")
    REFRESH_TOKEN_EXPIRE_IN_DAYS: int = Field(default=90, env="REFRESH_TOKEN_EXPIRE_IN_DAYS")

    # Environment
    ENVIRONMENT: str = Field(default="dev", env="ENVIRONMENT", description="Application environment")

    @property
    def is_development(self) -> bool:
        return self.ENVIRONMENT.lower() == "dev"
    
    @property
    def is_production(self) -> bool:
        return self.ENVIRONMENT.lower() == "prod"
    
# Singleton instance for Settings
settings = Settings()

try:
    settings.model_validate(settings.model_dump())
except ValidationError as e:
    raise RuntimeError(f"Configuration validation error: {e}") from e