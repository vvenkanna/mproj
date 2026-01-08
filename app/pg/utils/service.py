# app/pg/utils/service.py

from uuid import UUID
from datetime import datetime
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.pg.models.resource import Resource
from app.pg.models.service import Service

SERVICE_PREFIX_MAP = {
    "pg": "B",          # Bed
    "library": "S",     # Seat
    "coworking": "D",   # Desk
    "hotel": "R",       # Room
    "apartment": "F",   # Flat
    "society": "F",     # Flat
}

async def sync_room_beds(
    *,
    db: AsyncSession,
    room_id: UUID,
    capacity: int,
    service_id: UUID,
):
    """
    Ensure exactly `capacity` beds exist for a room.
    - Creates missing beds
    - Soft-deletes extra beds
    """

    if not service_id:
        raise RuntimeError("service_id is required for bed creation")
    result = await db.execute(
        select(Service.type).where(Service.id == service_id)
    )
    service_type = result.scalar_one_or_none()
    if not service_type:
        raise ValueError(f"Invalid service_id: {service_id}")
    prefix = SERVICE_PREFIX_MAP.get(service_type)

    if not prefix:
        raise ValueError(f"No identifier prefix configured for service type: {service_type}")

    # 1️⃣ Load existing (active) beds
    res = await db.execute(
        select(Resource)
        .where(
            Resource.structure_id == room_id,
            Resource.type == "bed",
            Resource.deleted_at.is_(None),
        )
        .order_by(Resource.identifier)   # ✅ valid column
    )
    beds = res.scalars().all()

    existing_count = len(beds)

    # 2️⃣ Create missing beds
    for i in range(existing_count + 1, capacity + 1):
        bed = Resource(
            service_id=service_id,
            structure_id=room_id,
            type="bed",
            identifier=f"{prefix}{i}",
            display_identifier=f"{prefix}{i}",
            status="available",
        )
        db.add(bed)

    # 3️⃣ Soft-delete extra beds
    if existing_count > capacity:
        for bed in beds[capacity:]:
            bed.deleted_at = datetime.utcnow()

    # 4️⃣ FORCE flush to surface FK / NOT NULL errors
    await db.flush()

