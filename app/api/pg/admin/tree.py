# app/api/pg/admin/tree.py

from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.db import get_db
from app.auth.dependencies import get_current_user
from app.users.models import User

from app.pg.models.property import Property
from app.pg.models.structure import Structure
from app.pg.models.resource import Resource


router = APIRouter(
    prefix="/{pg_id}",
    tags=["PG Admin - Tree"],
)


@router.get("/tree")
async def get_pg_tree(
    pg_id: UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """
    Returns full PG hierarchy:
    PG -> Floors -> Rooms -> Beds

    Uses ONLY existing tables.
    No DB schema changes.
    """

    # -------------------------------------------------
    # 1️⃣ Fetch PG (Property)
    # -------------------------------------------------
    pg = await db.get(Property, pg_id)
    if not pg or pg.deleted_at is not None:
        raise HTTPException(status_code=404, detail="PG not found")

    # -------------------------------------------------
    # 2️⃣ Fetch Floors
    # -------------------------------------------------
    floors = (
        await db.execute(
            select(Structure)
            .where(
                Structure.property_id == pg_id,
                Structure.level == "floor",
                Structure.deleted_at.is_(None),
            )
            .order_by(Structure.created_at)
        )
    ).scalars().all()

    if not floors:
        return {
            "pg": {
                "id": pg.id,
                "name": pg.name,
                "description_data": pg.description_data or {},
            },
            "floors": [],
        }

    floor_ids = [f.id for f in floors]

    # -------------------------------------------------
    # 3️⃣ Fetch Rooms (all floors in ONE query)
    # -------------------------------------------------
    rooms = (
        await db.execute(
            select(Structure)
            .where(
                Structure.parent_id.in_(floor_ids),
                Structure.level == "room",
                Structure.deleted_at.is_(None),
            )
            .order_by(Structure.created_at)
        )
    ).scalars().all()

    rooms_by_floor: dict[UUID, list[Structure]] = {}
    for room in rooms:
        rooms_by_floor.setdefault(room.parent_id, []).append(room)

    room_ids = [r.id for r in rooms]

    # -------------------------------------------------
    # 4️⃣ Fetch Beds (all rooms in ONE query)
    # -------------------------------------------------
    beds = []
    if room_ids:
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

    beds_by_room: dict[UUID, list[Resource]] = {}
    for bed in beds:
        beds_by_room.setdefault(bed.structure_id, []).append(bed)

    # -------------------------------------------------
    # 5️⃣ Build Tree Response
    # -------------------------------------------------
    tree_floors = []

    for floor in floors:
        floor_rooms = rooms_by_floor.get(floor.id, [])

        tree_rooms = []
        for room in floor_rooms:
            room_beds = beds_by_room.get(room.id, [])

            tree_rooms.append({
                "id": room.id,
                "name": room.name,
                "description_data": room.description_data or {},
                "beds": [
                    {
                        "id": bed.id,
                        "identifier": bed.identifier,
                        "description_data": bed.description_data or {},
                        "display_identifier": bed.display_identifier,
                    }
                    for bed in room_beds
                ],
            })

        tree_floors.append({
            "id": floor.id,
            "name": floor.name,
            "description_data": floor.description_data or {},
            "rooms": tree_rooms,
        })

    ftree= {
        "pg": {
            "id": pg.id,
            "name": pg.name,
            "description_data": pg.description_data or {},
        },
        "floors": tree_floors,
    }
    return ftree

