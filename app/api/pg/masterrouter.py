"""
PG Domain Master Router

This file is the single entry point for ALL PG-related APIs.
It groups routes by ROLE and RESPONSIBILITY.

Routing hierarchy:
    /pg
      ├── /admin   -> PG owners / admins
      ├── /staff   -> PG managers / staff
      └── /public  -> End users / customers

This router is mounted once in app/api/router.py
"""

from fastapi import APIRouter

# Admin routes (PG owners)
from app.api.pg.admin.organization import router as admin_org_router
from app.api.pg.admin.pg import router as admin_pg_router
from app.api.pg.admin.dashboard import router as admin_dashboard_router
from app.api.pg.admin.floors import router as floors_router
from app.api.pg.admin.rooms import router as rooms_router
from app.api.pg.admin.pg_root import router as pg_root_router
from app.api.pg.admin.tree import router as tree_router
from app.api.pg.admin.tenants import router as tenant_router
from app.api.pg.admin.stats import router as stats_router
from app.api.pg.admin.resources import router as resource_router
from app.api.pg.admin.config import router as config_router


# Staff routes (future use)
# from app.api.pg.staff.bookings import router as staff_booking_router
# from app.api.pg.staff.resources import router as staff_resource_router

# Public routes (future use)
# from app.api.pg.public.search import router as public_search_router
# from app.api.pg.public.booking import router as public_booking_router


# -------------------------------
# PG MASTER ROUTER
# -------------------------------


router = APIRouter(
    prefix="/{service}",
    tags=["Service"],
)

# -------------------------------
# ADMIN ROUTES
# -------------------------------

router.include_router(
    admin_org_router,
    prefix="/admin",
    tags=["PG Admin - Organization"],
)

router.include_router(
    admin_pg_router,
    prefix="/admin",
    tags=["PG Admin - PG"],
)
router.include_router(
    pg_root_router,
    prefix="/admin",
    tags=["PG Admin - PG"],
)


router.include_router(
    admin_dashboard_router,
    prefix="/admin",
    tags=["PG Admin - Dashboard"],
)

router.include_router(
    floors_router,
    prefix="/admin",
    tags=["PG Admin - Floors"],
)
router.include_router(
    rooms_router,
    prefix="/admin",
    tags=["PG Floor Rooms- Rooms"],
)

router.include_router(
    tree_router,
    prefix="/admin",
    tags=["PG Floor Rooms- Rooms"],
)

router.include_router(
    tenant_router,
    prefix="/admin",
    tags=["PG Tenants - Tenants"],
)

router.include_router(
    stats_router,
    prefix="/admin",
    tags=["PG Master- Stats"],
)

router.include_router(
    resource_router,
    prefix="/admin",
    tags=["PG Admin - Resources"],
)
router.include_router(
    config_router,
    prefix="/admin",
    tags=["PG Admin - Resources"],
)

# -------------------------------
# STAFF ROUTES (PLACEHOLDER)
# -------------------------------

# router.include_router(
#     staff_booking_router,
#     prefix="/staff",
#     tags=["PG Staff"],
# )


# -------------------------------
# PUBLIC ROUTES (PLACEHOLDER)
# -------------------------------

# router.include_router(
#     public_search_router,
#     prefix="/public",
#     tags=["PG Public"],
# )

