import httpx
from app.core.config import get_settings

async def exchange_code_for_tokens(code: str):
    async with httpx.AsyncClient() as client:
        settings=get_settings()
        resp = await client.post(
            f"{settings.COGNITO_DOMAIN}/oauth2/token",
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            data={
                "grant_type": "authorization_code",
                "client_id": settings.COGNITO_CLIENT_ID,
                "client_secret": settings.COGNITO_CLIENT_SECRET,
                "redirect_uri": settings.COGNITO_REDIRECT_URI,
                "code": code,
            },
        )
    resp.raise_for_status()
    return resp.json()

