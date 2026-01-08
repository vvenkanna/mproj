from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache

class Settings(BaseSettings):
    APP_ENV: str 
    #MPE_REGION: str

    # Cognito
    COGNITO_USER_POOL_ID: str
    COGNITO_CLIENT_ID: str
    COGNITO_CLIENT_SECRET: str
    COGNITO_DOMAIN: str
    COGNITO_DOMAIN_WEB: str
    COGNITO_REDIRECT_URI: str
    FRONTEND_SUCCESS_URL: str
    JWT_ISSUER: str
    JWT_AUDIENCE: str
    DATABASE_URL: str

    # Endpoints
    #S3_ENDPOINT_URL: str | None = None
    #LOCALSTACK_ENDPOINT: str | None = None

    # Credentials (local only)
    #MPE_ACCESS_KEY_ID: str | None = None
    #MPE_SECRET_ACCESS_KEY: str | None = None

    model_config = SettingsConfigDict(env_file=".env")

@lru_cache
def get_settings():
    return Settings()
def validate_settings() -> None:
    """
    Fail fast if required environment variables are missing.
    """
    s = get_settings()

    required = [
        "COGNITO_USER_POOL_ID",
        "COGNITO_CLIENT_ID",
        "COGNITO_CLIENT_SECRET",
        "COGNITO_DOMAIN",
        "COGNITO_REDIRECT_URI",
        "JWT_ISSUER",
        "JWT_AUDIENCE",
        "DATABASE_URL"
    ]

    for key in required:
        if not getattr(s, key, None):
            raise RuntimeError(f"Missing required environment variable: {key}")
