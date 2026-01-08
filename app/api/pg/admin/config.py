from fastapi import APIRouter, Depends, Request, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import update

from app.core.db import get_db
from app.pg.models.resource import Resource
from app.pg.models.structure import Structure
from app.pg.services.embeddings import _generate_embedding, _hash_content
from app.pg.repositories.resource_embedding_repo import (
    get_embedding,
    upsert_embedding,
)

router = APIRouter()
def resolve_entity_and_scope(scope_key: str) -> tuple[str, str]:
    """
    Maps frontend scope_key to:
    - entity_type  (DB-level, strict)
    - scope        (semantic meaning of embedding)
    """

    if scope_key == "property":
        return "property", "search"

    if scope_key == "floor":
        # Floor text is always about locality / surroundings
        return "floor", "locality"

    if scope_key == "room":
        # Room-level description
        return "room", "description"

    if scope_key in ("bed", "seat", "desk"):
        # Lowest resource level
        return "resource", "description"

    raise ValueError(f"Invalid scope_key: {scope_key}")


@router.patch("/config")
async def save_config(request: Request, db: AsyncSession = Depends(get_db)):
    payload = await request.json()
    changes: dict = payload.get("changes", {})

    if not isinstance(changes, dict):
        raise HTTPException(status_code=400, detail="Invalid changes payload")

    for key, data in changes.items():
        try:
            scope_key, entity_id = key.split(":")
        except ValueError:
            continue  # malformed key, skip safely

        # -------------------------------
        # 1️⃣ UPDATE JSONB (floor / unit)
        # -------------------------------
        if scope_key == "floor":
            await db.execute(
                update(Structure)
                .where(Structure.id == entity_id)
                .values(
                    description_data=Structure.description_data.op("||")(data)
                )
            )

        elif scope_key in ("room", "bed", "desk", "seat", "flat"):
            await db.execute(
                update(Resource)
                .where(Resource.id == entity_id)
                .values(
                    description_data=Resource.description_data.op("||")(data)
                )
            )
        else:
            continue  # unknown scope

        # -------------------------------
        # 2️⃣ EMBEDDINGS (NOT pricing/facilities)
        # -------------------------------
        notes = (data.get("notes") or "").strip()
        if not notes:
            continue

        if scope_key == "floor":
            embed_scope = "floor"
            embedding_text = f"Location and surroundings: {notes}"

        else:
            embed_scope = "unit"
            embedding_text = f"Unit details: {notes}"

        content_hash = _hash_content(embedding_text)
        existing = await get_embedding(db, entity_id, embed_scope)

        # 🚀 skip regeneration if nothing changed
        if existing and existing.content_hash == content_hash:
            continue

        vector = await _generate_embedding(embedding_text)
        entity_type, embed_scope = resolve_entity_and_scope(scope_key)
        await upsert_embedding(
        db,
        entity_id=entity_id,
        entity_type=entity_type,
        scope=embed_scope,
        embedding=vector,
        content_hash=content_hash,
        )
    await db.commit()
    return {"status": "ok"}

