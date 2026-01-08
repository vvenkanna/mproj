from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.db import get_db
from app.auth.dependencies import get_current_user
from app.users.models import User
from app.pg.models.structure import Structure
from app.pg.services.embeddings import upsert_entity_embedding


router = APIRouter(
    prefix="/{pg_id}",
    tags=["PG Admin - Floors"],
)

# -------------------------
# LIST FLOORS
# -------------------------
@router.get("/floors")
async def list_floors(
    pg_id: UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    res = await db.execute(
        select(Structure)
        .where(
            Structure.property_id == pg_id,
            Structure.level == "floor",
            Structure.deleted_at.is_(None),
        )
        .order_by(Structure.created_at)
    )
    return res.scalars().all()


# -------------------------
# CREATE FLOOR
# -------------------------
@router.post("/floors")
async def create_floor(
    pg_id: UUID,
    payload: dict,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    name = payload.get("name")
    if not name:
        raise HTTPException(status_code=400, detail="Floor name required")

    comments = payload.get("comments", "").strip()

    floor = Structure(
        property_id=pg_id,
        parent_id=None,
        level="floor",
        name=name,
        position=payload.get("position", {}),
        description_data={"comments": comments},  # ✅ store raw text
    )

    db.add(floor)

    # 1️⃣ Flush to generate floor.id
    await db.flush()

    # 2️⃣ Commit DB state FIRST (safe)
    await db.commit()
    await db.refresh(floor)

    # 3️⃣ Generate embedding AFTER commit (non-blocking DB)
    if comments:
        try:
            await upsert_entity_embedding(
                db,
                entity_type="floor",
                entity_id=floor.id,      # ✅ now guaranteed
                scope="locality",
                text=comments,
            )
            await db.commit()
        except Exception as e:
            # 🚫 Do NOT fail floor creation because embeddings failed
            print("Embedding failed:", e)

    return floor

