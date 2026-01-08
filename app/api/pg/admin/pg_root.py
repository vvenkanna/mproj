# app/api/pg/admin/pg_root.py

from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db
from app.auth.dependencies import get_current_user
from app.users.models import User
from app.pg.models.property import Property


router = APIRouter()


@router.get("/{pg_id}")
async def pg_admin_root(
    pg_id: UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """
    PG Admin Root
    Returns PG (Property) details for setup & configuration UI
    """

    pg = await db.get(Property, pg_id)

    if not pg or pg.deleted_at is not None:
        raise HTTPException(status_code=404, detail="PG not found")

    # OPTIONAL (recommended later):
    # validate that user belongs to the same organization
    # if pg.organization_id != user.organization_id:
    #     raise HTTPException(status_code=403, detail="Access denied")

    pg_d = {
        "id": pg.id,
        "name": pg.name,
        "organization_id": pg.organization_id,
        "description_data": pg.description_data or {},
        "created_at": pg.created_at,
    }
    return pg_d

