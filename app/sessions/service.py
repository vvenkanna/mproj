from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.sessions.models import RefreshToken
from app.utils.hashing import hash_refresh_token

async def store_refresh_token(
    db,
    user_id,
    refresh_token,
    user_agent=None,
    ip_address=None,
):
    token_hash = hash_refresh_token(refresh_token)
    now = datetime.utcnow()
    expires_at = now + timedelta(days=30)

    result = await db.execute(
        select(RefreshToken).where(RefreshToken.user_id == user_id)
    )
    token = result.scalar_one_or_none()

    if token:
        # 🔁 Rotate refresh token
        token.token_hash = token_hash
        token.issued_at = now
        token.expires_at = expires_at
        token.revoked_at = None
        token.user_agent = user_agent
        token.ip_address = ip_address
    else:
        # 🆕 First login
        db.add(
            RefreshToken(
                user_id=user_id,
                token_hash=token_hash,
                issued_at=now,
                expires_at=expires_at,
                user_agent=user_agent,
                ip_address=ip_address,
            )
        )

    await db.commit()

async def store_refresh_token_old(db, user_id, refresh_token):
    print("SOTRE:",refresh_token)
    token = RefreshToken(
        user_id=user_id,
        token_hash=hash_refresh_token(refresh_token),
        expires_at=datetime.utcnow() + timedelta(days=30),
    )
    db.add(token)
    await db.commit()

async def validate_refresh_token(db, refresh_token):
    token_hash = hash_refresh_token(refresh_token)
    res = await db.execute(
        select(RefreshToken).where(
            RefreshToken.token_hash == token_hash,
            RefreshToken.revoked_at.is_(None),
            RefreshToken.expires_at > datetime.utcnow(),
        )
    )
    return res.scalar_one_or_none()

async def revoke_refresh_token(db, refresh_token):
    token_hash = hash_refresh_token(refresh_token)
    print(RefreshToken.token_hash,token_hash)
    res = await db.execute(
        select(RefreshToken).where(RefreshToken.token_hash == token_hash)
    )
    token = res.scalar_one_or_none()
    if token:
        token.revoked_at = datetime.utcnow()
        await db.commit()

