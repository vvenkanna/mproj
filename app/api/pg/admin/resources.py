from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.db import get_db
from app.pg.models.resource import Resource

router = APIRouter()

@router.patch("/resources/{resource_id}")
async def update_resource_identifier(
    resource_id: str,
    payload: dict,
    db: AsyncSession = Depends(get_db),
):
    res = await db.get(Resource, resource_id)
    if not res:
        return {"error": "Not found"}

    res.display_identifier = payload.get("display_identifier")
    await db.commit()

    return {"status": "ok"}

