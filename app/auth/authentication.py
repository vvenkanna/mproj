from fastapi import Request, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from jose import jwt, JWTError
import httpx

from app.core.config import get_settings
from app.core.db import get_db
from app.users.models import User, UserIdentity

settings = get_settings()

_jwks_cache = None


async def get_jwks():
    global _jwks_cache
    if _jwks_cache:
        return _jwks_cache

    async with httpx.AsyncClient(timeout=10) as client:
        resp = await client.get(
            f"{settings.JWT_ISSUER}/.well-known/jwks.json"
        )
    resp.raise_for_status()
    _jwks_cache = resp.json()
    return _jwks_cache

async def get_current_user(
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> User:
    token = request.cookies.get("access_token")
    if not token:
        raise HTTPException(401, "Not authenticated")

    try:
        jwks = await get_jwks()
        claims = jwt.decode(
            token,
            jwks,
            algorithms=["RS256"],
            audience=settings.COGNITO_CLIENT_ID,
            issuer=settings.JWT_ISSUER,
        )

    except JWTError:
        raise HTTPException(401, "Invalid token")

    provider = claims.get("provider", "cognito").lower()
    provider_user_id = claims.get("sub")

    result = await db.execute(
        select(User)
        .join(UserIdentity)
        .where(
            UserIdentity.provider == provider,
            UserIdentity.provider_user_id == provider_user_id,
            User.is_active.is_(True),
            User.deleted_at.is_(None),
        )
    )

    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(401, "User not found")

    return user

