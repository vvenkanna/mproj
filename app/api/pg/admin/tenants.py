from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.db import get_db
from app.auth.dependencies import get_current_user
from app.users.models import User
from app.pg.models.booking import Booking
from app.pg.models.payment import Payment

router = APIRouter()
@router.get("/beds/{bed_id}/tenant")
async def get_bed_tenant(
    bed_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Active booking
    result = await db.execute(
        select(Booking)
        .where(
            Booking.resource_id == bed_id,
            Booking.end_time.is_(None),
            Booking.deleted_at.is_(None),
        )
        .limit(1)
    )
    booking = result.scalars().first()

    if not booking:
        return {"booking": None, "payments": []}

    user = await db.get(User, booking.user_id)

    payments_result = await db.execute(
        select(Payment)
        .where(Payment.booking_id == booking.id)
        .order_by(Payment.created_at.asc())
    )
    payments = payments_result.scalars().all()

    return {
        "booking": {
            "id": str(booking.id),
            "start_time": booking.start_time,
            "end_time": booking.end_time,
            "committed_price": float(booking.committed_price),
            "user": {
                "id": str(user.id),
                "full_name": user.full_name,
                "phone": user.phone,
            },
        },
        "payments": [
            {
                "id": str(p.id),
                "date": p.created_at.date(),
                "amount": float(p.amount),
                "currency": p.currency,
                "status": p.status,
            }
            for p in payments
        ],
    }

