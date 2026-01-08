from fastapi import APIRouter, Depends

from app.auth.dependencies import get_current_user
from app.users.models import User

# Domain routers
from app.api.pg.masterrouter import router as pg_router

# ------------------------------------------------
# PROTECTED API ROOT
# ------------------------------------------------

router = APIRouter(
    prefix="/api",
    tags=["protected"],
)

# ------------------------------------------------
# CORE PROTECTED ENDPOINTS
# ------------------------------------------------

@router.get("/me")
async def my_profile(
    current_user: User = Depends(get_current_user),
):
    return current_user

# ------------------------------------------------
# DOMAIN ROUTERS (PROTECTED)
# ------------------------------------------------

# PG domain
router.include_router(
    pg_router,
)

