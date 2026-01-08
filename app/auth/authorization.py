from fastapi import Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.db import get_db
from app.users.models import User, UserRole
from app.auth.authentication import get_current_user


async def get_current_roles(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list[str]:
    result = await db.execute(
        select(UserRole.role_code)
        .where(UserRole.user_id == user.id)
    )
    return [row[0] for row in result.all()]


def require_roles(*allowed_roles: str):
    async def checker(
        roles: list[str] = Depends(get_current_roles),
    ):
        if not set(roles).intersection(allowed_roles):
            raise HTTPException(403, "Forbidden")
    return checker

