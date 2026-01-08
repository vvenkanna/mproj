from app.users.models import User


def dump_user(user: User) -> dict:
    """
    Converts User ORM object into a clean serializable dict.
    Safe for API responses and logging.
    """
    return {
        "id": str(user.id),
        "email": user.email,
        "phone": user.phone,
        "email_verified": user.email_verified,
        "phone_verified": user.phone_verified,
        "is_active": user.is_active,
        "role":user.role,
        "onboarding_completed": user.onboarding_completed,
        "roles": getattr(user, "roles_payload", []),
    }

