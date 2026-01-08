# app/api/pg/admin/rooms.py

from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.core.db import get_db
from app.auth.dependencies import get_current_user
from app.users.models import User

from app.pg.models.structure import Structure
from app.pg.models.resource import Resource
from app.pg.utils.service import sync_room_beds
from app.pg.models.service import Service
from app.pg.models.property import Property
from app.pg.models.organization import Organization



router = APIRouter(
    prefix="/{property_id}/floors/{floor_id}",
    tags=["PG Admin - Rooms"],
)

# -------------------------------------------------
# GET ROOMS + BEDS (UI READY)
# -------------------------------------------------
@router.get("/rooms")
async def list_rooms(
    property_id: UUID,
    floor_id: UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    # 1️⃣ Validate floor
    floor = await db.get(Structure, floor_id)
    if not floor or floor.property_id != property_id or floor.level != "floor":
        raise HTTPException(404, "Invalid floor")

    # 2️⃣ Fetch rooms
    rooms = (
        await db.execute(
            select(Structure)
            .where(
                Structure.parent_id == floor_id,
                Structure.level == "room",
                Structure.deleted_at.is_(None),
            )
            .order_by(Structure.created_at)
        )
    ).scalars().all()

    if not rooms:
        return []

    room_ids = [r.id for r in rooms]

    # 3️⃣ Fetch beds for all rooms in ONE query
    beds = (
        await db.execute(
            select(Resource)
            .where(
                Resource.structure_id.in_(room_ids),
                Resource.type == "bed",
                Resource.deleted_at.is_(None),
            )
            .order_by(Resource.identifier)
        )
    ).scalars().all()

    # 4️⃣ Group beds by room
    beds_by_room: dict[UUID, list[Resource]] = {}
    for bed in beds:
        beds_by_room.setdefault(bed.structure_id, []).append(bed)

    # 5️⃣ Build UI response
    response = []
    for room in rooms:
        room_beds = beds_by_room.get(room.id, [])

        response.append({
            "id": room.id,
            "name": room.name,
            "bed_count": len(room_beds),
            "beds": [
                {
                    "id": bed.id,
                    "identifier": bed.identifier,
                    "display_identifier": bed.display_identifier,
                }
                for bed in room_beds
            ],
        })

    return response


# -------------------------------------------------
# POST ROOM + AUTO CREATE BEDS
# -------------------------------------------------
@router.post("/rooms")
async def create_room(
    property_id: UUID,
    floor_id: UUID,
    payload: dict,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    name = payload.get("name")
    capacity = payload.get("capacity")

    if not name or not capacity or capacity < 1:
        raise HTTPException(400, "name and capacity required")

    # 1️⃣ Validate property
    property_obj = await db.get(Property, property_id)
    if not property_obj:
        raise HTTPException(404, "Property not found")

    # 2️⃣ Validate floor
    floor = await db.get(Structure, floor_id)
    if not floor or floor.property_id != property_id or floor.level != "floor":
        raise HTTPException(404, "Invalid floor")

    # 3️⃣ Resolve PG service
    service = await db.scalar(
        select(Service)
        .where(
            Service.organization_id == property_obj.organization_id,
            #Service.type == Organization.type,
            Service.deleted_at.is_(None),
        )
    )
    if not service:
        raise HTTPException(
            500,
            "PG service not configured for this organization"
        )

    # 4️⃣ Create room
    room = Structure(
        property_id=property_id,
        parent_id=floor_id,
        level="room",
        name=name,
    )
    db.add(room)
    await db.flush()

    # 5️⃣ Auto-create beds
    await sync_room_beds(
        db=db,
        room_id=room.id,
        capacity=capacity,
        service_id=service.id,
    )

    await db.commit()

    return {
        "id": room.id,
        "name": room.name,
        "bed_count": capacity,
    }

