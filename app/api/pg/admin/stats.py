from datetime import date
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_
from sqlalchemy.orm import aliased

from app.core.db import get_db
from app.auth.dependencies import get_current_user
from app.users.models import User

from app.pg.models.structure import Structure
from app.pg.models.resource import Resource
from app.pg.models.booking import Booking
from app.pg.models.payment import Payment,PaymentStatusEnum

router = APIRouter()

def month_range(ref: date):
    start = ref.replace(day=1)
    if start.month == 12:
        end = start.replace(year=start.year + 1, month=1)
    else:
        end = start.replace(month=start.month + 1)
    return start, end
@router.get("/{pg_id}/stats")
async def pg_floor_stats(
    pg_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    today = date.today()
    cur_start, cur_end = month_range(today)

    last_month_ref = (
        today.replace(day=1) - date.resolution
    )
    last_start, last_end = month_range(last_month_ref)

    # ==================================================
    # 1️⃣ FLOORS (THIS PG ONLY)
    # ==================================================
    floors_res = await db.execute(
        select(Structure)
        .where(
            Structure.property_id == pg_id,
            Structure.level == "floor",
            Structure.deleted_at.is_(None),
        )
    )
    floors = floors_res.scalars().all()

    if not floors:
        return {"floors": {}, "pg_summary": {}}

    floor_ids = [f.id for f in floors]

    # ==================================================
    # 2️⃣ ORM ALIASES
    # ==================================================
    Floor = aliased(Structure)
    Room = aliased(Structure)

    # ==================================================
    # 3️⃣ ALL BEDS PER FLOOR
    # ==================================================
    beds_res = await db.execute(
        select(
            Resource.id.label("bed_id"),
            Floor.id.label("floor_id"),
        )
        .select_from(Resource)
        .join(Room, Resource.structure_id == Room.id)
        .join(Floor, Room.parent_id == Floor.id)
        .where(
            Resource.deleted_at.is_(None),
            Floor.id.in_(floor_ids),
        )
    )
    beds = beds_res.fetchall()

    # ==================================================
    # 4️⃣ ACTIVE BOOKINGS (OCCUPIED)
    # ==================================================
    occupied_res = await db.execute(
        select(
            Booking.id,
            Booking.committed_price,
            Floor.id.label("floor_id"),
        )
        .select_from(Booking)
        .join(Resource, Booking.resource_id == Resource.id)
        .join(Room, Resource.structure_id == Room.id)
        .join(Floor, Room.parent_id == Floor.id)
        .where(
            Booking.deleted_at.is_(None),
            or_(
                Booking.end_time.is_(None),
                Booking.end_time >= today,
            ),
            Floor.id.in_(floor_ids),
        )
    )
    active_bookings = occupied_res.fetchall()
    async def collected_between(start, end):
        res = await db.execute(
            select(
                Floor.id.label("floor_id"),
                func.coalesce(func.sum(Payment.amount), 0),
            )
            .select_from(Payment)
            .join(Booking, Payment.booking_id == Booking.id)
            .join(Resource, Booking.resource_id == Resource.id)
            .join(Room, Resource.structure_id == Room.id)
            .join(Floor, Room.parent_id == Floor.id)
            .where(
                Payment.status == "success",
                Payment.created_at >= start,
                Payment.created_at < end,
                Floor.id.in_(floor_ids),
            )
            .group_by(Floor.id)
        )
        return {r[0]: float(r[1]) for r in res.fetchall()}

    collected_current = await collected_between(cur_start, cur_end)
    collected_last = await collected_between(last_start, last_end)
    floor_stats = {}

    pg_cur_expected = pg_cur_collected = 0
    pg_last_expected = pg_last_collected = 0
    agtotal=0
    agoccupied=0
    agfree=0
    for floor in floors:
        floor_beds = [b for b in beds if b.floor_id == floor.id]
        floor_active = [
            b for b in active_bookings if b.floor_id == floor.id
        ]

        total = len(floor_beds)
        occupied = len(floor_active)
        free = total - occupied
        agtotal+=total
        agoccupied+=occupied
        agfree+=free

        cur_expected = sum(b.committed_price for b in floor_active)
        cur_collected = collected_current.get(floor.id, 0)
        cur_pending = cur_expected - cur_collected

        last_expected = cur_expected  # same tenants assumption
        last_collected = collected_last.get(floor.id, 0)
        last_pending = last_expected - last_collected

        cur_eff = (
            round((cur_collected / cur_expected) * 100, 1)
            if cur_expected > 0
            else 100
        )
        last_eff = (
            round((last_collected / last_expected) * 100, 1)
            if last_expected > 0
            else 100
        )

        pg_cur_expected += cur_expected
        pg_cur_collected += cur_collected
        pg_last_expected += last_expected
        pg_last_collected += last_collected

        floor_stats[str(floor.id)] = {
            "beds": {
                "total": total,
                "occupied": occupied,
                "free": free,
            },
            "current_month": {
                "expected": cur_expected,
                "collected": cur_collected,
                "pending": cur_pending,
                "efficiency_percent": cur_eff,
            },
            "last_month": {
                "expected": last_expected,
                "collected": last_collected,
                "pending": last_pending,
                "efficiency_percent": last_eff,
            },
        }
    return {
        "floors": floor_stats,
        "pg_summary": {
            "beds": {
                "total": agtotal,
                "occupied": agoccupied,
                "free": agfree,
            },
            "current_month": {
                "expected": pg_cur_expected,
                "collected": pg_cur_collected,
                "pending": pg_cur_expected - pg_cur_collected,
                "efficiency_percent": (
                    round((pg_cur_collected / pg_cur_expected) * 100, 1)
                    if pg_cur_expected > 0
                    else 100
                ),
            },
            "last_month": {
                "expected": pg_last_expected,
                "collected": pg_last_collected,
                "pending": pg_last_expected - pg_last_collected,
                "efficiency_percent": (
                    round((pg_last_collected / pg_last_expected) * 100, 1)
                    if pg_last_expected > 0
                    else 100
                ),
            },
        },
    }

