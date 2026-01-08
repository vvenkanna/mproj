from app.auth.Roles import ROLE_REDIRECT_MAP,ALLOWED_ROLES

def get_redirect_path(role,user, base_path: str) -> str:
    """
    Returns landing path based on highest-priority approved role.
    """

    roles = getattr(user, "roles_payload", [])

    # filter only approved roles
    approved_roles = {
        r["role"]
        for r in roles
        if r.get("status") != "rejected"
    }
    
    if role in approved_roles:
            return f"{base_path}/{ROLE_REDIRECT_MAP[role]}"
    user.role=role
    # fallback
    return base_path

