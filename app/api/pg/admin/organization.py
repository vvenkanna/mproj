"""
PG Admin - Organization Routes

Responsibility:
- Check whether the logged-in user already owns an organization
- Allow first-time PG admin to create exactly ONE organization

This file:
- Contains ONLY route definitions
- Performs auth & role validation
- Delegates business logic to services
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db
from app.auth.dependencies import get_current_user
#from app.auth.Roles import Roles

from app.pg.services.organization_service import OrganizationService


# --------------------------------------
# ROUTER SETUP
# --------------------------------------

router = APIRouter(
    prefix="/organization",
    tags=["PG Admin - Organization"],
)


# --------------------------------------
# GET /pg/admin/organization
# --------------------------------------
@router.get("")
async def check_organization(
    db: AsyncSession = Depends(get_db),
    user=Depends(get_current_user),
):
    """
    Check if the current user already owns an organization.

    Used on:
    - PG Admin landing page
    - First login decision logic

    Returns:
    {
        "exists": false
    }

    OR

    {
        "exists": true,
        "organization": {
            "id": "...",
            "name": "...",
            "type": "pg"
        }
    }
    """

    return await OrganizationService.check_for_user(
        db=db,
        user=user,
    )


# --------------------------------------
# POST /pg/admin/organization
# --------------------------------------
@router.post("", status_code=status.HTTP_201_CREATED)
async def create_organization(
    payload: dict,
    db: AsyncSession = Depends(get_db),
    user=Depends(get_current_user),
):
    """
    Create a PG organization for the logged-in user.

    Rules enforced:
    - One user can own ONLY ONE organization
    - Organization type is ALWAYS 'pg'
    - Creator becomes ADMIN automatically

    Request body:
    {
        "name": "My PG Group"
    }
    """

    name = payload.get("name")
    service = payload.get("service")

    if not name or not name.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Organization name is required",
        )

    return await OrganizationService.create_pg_organization(
        db=db,
        user=user,
        name=name.strip(),
        service_type=service.strip(),
    )

