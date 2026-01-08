async def get_user_profile(access_token_claims: dict):
    """
    Build profile from token claims.
    (Later you can fetch DB user here.)
    """
    return {
        "user_id": access_token_claims.get("sub"),
        "email": access_token_claims.get("email"),
        "username": access_token_claims.get("username"),
        "scope": access_token_claims.get("scope"),
    }

