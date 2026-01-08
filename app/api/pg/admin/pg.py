"""
PG Admin - PG (Property) Routes

Responsibility:
- Create PGs (properties) under an organization
- List PGs for the logged-in PG admin

This file:
- Defines HTTP routes only
- Does NOT contain business logic
- Delegates all logic to PgService
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db
from app.auth.dependencies import get_current_user

from app.pg.services.pg_service import PgService
from app.pg.services.organization_service import OrganizationService


# --------------------------------------
# ROUTER SETUP
# --------------------------------------

router = APIRouter(
    prefix="/pg",
    tags=["PG Admin - PG"],
)


# --------------------------------------
# GET /pg/admin/pg
# --------------------------------------
@router.get("")
async def list_pgs(
    db: AsyncSession = Depends(get_db),
    user=Depends(get_current_user),
):
    """
    List all PGs (properties) for the logged-in PG admin.

    Used by:
    - PG Admin Dashboard

    Response:
    [
        {
            "id": "...",
            "name": "Sri Sai PG",
            "total_beds": 120,
            "occupied_beds": 90,
            "vacant_beds": 30
        }
    ]
    """

    # Ensure user has an organization (admin-only context)
    organization = await OrganizationService.require_for_user(
        db=db,
        user=user,
    )

    return await PgService.list_pgs(
        db=db,
        organization=organization,
    )


# --------------------------------------
# POST /pg/admin/pg
# --------------------------------------
@router.post("", status_code=status.HTTP_201_CREATED)
async def create_pg(
    payload: dict,
    db: AsyncSession = Depends(get_db),
    user=Depends(get_current_user),
):
    """
    Create a new PG (property) under the user's organization.

    Rules:
    - Organization MUST exist
    - Only PG admins can create PGs

    Request body:
    {
        "name": "Sri Sai PG - Madhapur"
    }
    """

    name = payload.get("name")

    if not name or not name.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Name is required",
        )

    organization = await OrganizationService.require_for_user(
        db=db,
        user=user,
    )

    return await PgService.create_pg(
        db=db,
        organization=organization,
        name=name.strip(),
    )

