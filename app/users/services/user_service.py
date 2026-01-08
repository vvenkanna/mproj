from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_
from datetime import datetime, timezone

from app.users.models import User, UserIdentity, UserRole


AUTO_APPROVED_ROLES = {"client"}


async def get_or_create_user(
    db: AsyncSession,
    *,
    provider: str,                 # "cognito" | "google" | "whatsapp"
    provider_user_id: str,          # sub / google_id / whatsapp_id
    email: str | None,
    email_verified: bool,
    phone: str | None = None,
    phone_verified: bool = False,
    role: str = "client",
):
    """
    Idempotent user + identity resolver.
    Also ensures requested role exists in user_roles.
    Attaches all user roles (with status) to the returned user object.
    """

    # 1️⃣ Normalize
    if email:
        email = email.lower().strip()

    # 2️⃣ Find existing user (email OR phone)
    user = None
    if email or phone:
        res = await db.execute(
            select(User).where(
                User.deleted_at.is_(None),
                or_(
                    User.email == email if email else False,
                    User.phone == phone if phone else False,
                )
            )
        )
        user = res.scalar_one_or_none()

    # 3️⃣ Create user if missing
    if not user:
        user = User(
            email=email,
            email_verified=email_verified if email else False,
            phone=phone,
            phone_verified=phone_verified if phone else False,
            is_active=True,
        )
        db.add(user)
        await db.flush()  # ensure user.id exists

    # 4️⃣ Ensure identity exists
    res = await db.execute(
        select(UserIdentity).where(
            UserIdentity.provider == provider,
            UserIdentity.provider_user_id == provider_user_id,
        )
    )
    if not res.scalar_one_or_none():
        db.add(
            UserIdentity(
                user_id=user.id,
                provider=provider,
                provider_user_id=provider_user_id,
            )
        )

    # 5️⃣ Ensure role exists in user_roles
    res = await db.execute(
        select(UserRole).where(
            UserRole.user_id == user.id,
            UserRole.role_code == role,
            UserRole.resource_type.is_(None),
            UserRole.resource_id.is_(None),
        )
    )
    existing_role = res.scalar_one_or_none()

    if not existing_role:
        status = (
            "approved"
            if role in AUTO_APPROVED_ROLES
            else "pending"
        )

        db.add(
            UserRole(
                user_id=user.id,
                role_code=role,
                status=status,
            )
        )

    # 6️⃣ Update activity timestamp
    user.updated_at = datetime.now(timezone.utc)
    user.role=role

    await db.commit()

    # 7️⃣ Fetch ALL roles for the user
    res = await db.execute(
        select(
            UserRole.role_code,
            UserRole.status,
            UserRole.resource_type,
            UserRole.resource_id,
        ).where(UserRole.user_id == user.id)
    )

    roles_payload = [
        {
            "role": r.role_code,
            "status": r.status,
            "resource_type": r.resource_type,
            "resource_id": str(r.resource_id) if r.resource_id else None,
        }
        for r in res.all()
    ]

    # 8️⃣ Attach roles to user object (API convenience only)
    user.roles_payload = roles_payload

    await db.refresh(user)
    return user

