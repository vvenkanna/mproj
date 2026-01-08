ALLOWED_ROLES = [
    "pg_admin",
    "library_admin",
    "coworking_admin",
    "society_admin",
    "apartment_admin",
    "lawyer",
]

ROLE_REDIRECT_MAP = {
    "pg_admin": "pg/admin",
    "library_admin": "library/admin",
    "coworking_admin": "coworking/admin",
    "society_admin": "society/admin",
    "apartment_admin": "apartment/admin",
    "lawyer": "lawyer/dashboard",
}

