from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select,delete
import uuid

from app.users.models import UserRole


async def assign_user_role(
    db: AsyncSession,
    *,
    user_id: uuid.UUID,
    role_code: str,
    resource_type: str | None = None,
    resource_id: uuid.UUID | None = None,
) -> bool:
    """
    Assigns a role to a user if not already present.
    """

    res = await db.execute(
        select(UserRole).where(
            UserRole.user_id == user_id,
            UserRole.role_code == role_code,
            UserRole.resource_type == resource_type,
            UserRole.resource_id == resource_id,
        )
    )

    if res.scalar_one_or_none():
        return False

    db.add(
        UserRole(
            id=uuid.uuid4(),
            user_id=user_id,
            role_code=role_code,
            resource_type=resource_type,
            resource_id=resource_id,
        )
    )

    await db.commit()
    return True


async def remove_user_role(
    db: AsyncSession,
    *,
    user_id: uuid.UUID,
    role_code: str,
    resource_type: str | None = None,
    resource_id: uuid.UUID | None = None,
) -> bool:
    """
    Removes a role from a user if present.

    Returns:
        True  -> role was removed
        False -> role did not exist
    """

    # 1️⃣ Check if the role exists
    res = await db.execute(
        select(UserRole.id).where(
            UserRole.user_id == user_id,
            UserRole.role_code == role_code,
            UserRole.resource_type == resource_type,
            UserRole.resource_id == resource_id,
        )
    )
    role_id = res.scalar_one_or_none()

    if not role_id:
        return False  # nothing to remove

    # 2️⃣ Delete the role
    await db.execute(
        delete(UserRole).where(UserRole.id == role_id)
    )
    await db.commit()

    return True

