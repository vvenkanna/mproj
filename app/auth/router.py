from fastapi import APIRouter, Depends,Query, Request, Response, HTTPException,status
from fastapi.responses import RedirectResponse
from urllib.parse import urlencode
from sqlalchemy.ext.asyncio import AsyncSession
from jose import jwt
import httpx
import base64
from app.core.db import get_db
from app.core.security import exchange_code_for_tokens
from app.users.services.user_service import get_or_create_user
from app.auth.Roles import ROLE_REDIRECT_MAP,ALLOWED_ROLES
from app.users.schemas.user_schema import dump_user
from app.utils.role_utils import get_redirect_path
from app.sessions.service import (
    store_refresh_token,
    validate_refresh_token,
    revoke_refresh_token,
)
from app.core.config import get_settings

router = APIRouter(prefix="/auth", tags=["auth"])

settings=get_settings()
@router.get("/callback")
async def callback(
    code: str = Query(...),
    state: str | None = Query(default=None),
    db: AsyncSession = Depends(get_db),
):
    try:
        tokens = await exchange_code_for_tokens(code)
    except Exception as e:
        print("COGNITO ERROR:", repr(e))
        raise HTTPException(400, "OAuth exchange failed")

    claims = jwt.get_unverified_claims(tokens["id_token"])

    role = state if state in ALLOWED_ROLES else "client"

    user = await get_or_create_user(
        db,
        email=claims.get("email"),
        email_verified=claims.get("email_verified", False),
        role=role,
        provider="cognito",
        provider_user_id=claims.get("sub"),
    )

    await store_refresh_token(db, user.id, tokens["refresh_token"])
    await db.commit()   # 🔥 ENSURE COMMIT

    response = Response(status_code=302)

    response.set_cookie(
        "access_token",
        tokens["access_token"],
        httponly=True,
        secure=True,
        samesite="none",
        path="/",
        max_age=15 * 60,
    )
    response.set_cookie(
        "refresh_token",
        tokens["refresh_token"],
        httponly=True,
        secure=True,
        samesite="none",
        path="/",
    )

    response.headers["Location"] = get_redirect_path(
        role=role,
        user=user,
        base_path=settings.FRONTEND_SUCCESS_URL.rstrip("/"),
    )

    return response

@router.post("/refresh")
async def refresh(
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db),
):
    refresh_token = request.cookies.get("refresh_token")
    if not refresh_token:
        print('NO REFRES')
        raise HTTPException(status_code=401, detail="Missing refresh token")

    # 1️⃣ Validate refresh token in YOUR DB
    if not await validate_refresh_token(db, refresh_token):
        print('REFRESH DB VALIDTION FAIL')
        raise HTTPException(status_code=401, detail="Refresh token revoked")

    # 2️⃣ Exchange refresh token with Cognito (mint new access token)
    async with httpx.AsyncClient(http2=False, timeout=10) as client:
        resp = await client.post(
            f"{settings.COGNITO_DOMAIN}/oauth2/token",  # ✅ OAuth domain
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
            },
            auth=(  # ✅ HTTP Basic Auth (correct way)
                settings.COGNITO_CLIENT_ID,
                settings.COGNITO_CLIENT_SECRET,
            ),
            data={
                "grant_type": "refresh_token",
                "refresh_token": refresh_token,
            },
        )
    if resp.status_code != 200:
        raise HTTPException(status_code=401, detail="Cognito refresh failed")

    tokens = resp.json()
    access_token = tokens["access_token"]

    # 3️⃣ Set NEW access token cookie
    response.set_cookie(
        "access_token",
        access_token,
        httponly=True,
        secure=True,
        samesite="none",
        path="/",
        max_age=15 * 60,   # match access token lifetime
    )

    return {"status": "ok"}


@router.post("/logout")
async def logout(
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db),
):
    refresh_token = request.cookies.get("refresh_token")

    # 1️⃣ Revoke refresh token in DB
    if refresh_token:
        await revoke_refresh_token(db, refresh_token)

    # 2️⃣ DELETE COOKIES (same response!)
    response.delete_cookie(
        key="access_token",
        path="/",
        secure=True,
        samesite="none",
    )
    response.delete_cookie(
        key="refresh_token",
        path="/",
        secure=True,
        samesite="none",
    )
    response.delete_cookie(
        key="refresh_token",
        path="/auth/refresh",
        secure=True,
        samesite="none",
    )

    return {"status": "logged_out"}

@router.get("/login")
async def login(request: Request):
    params = {
        "client_id": settings.COGNITO_CLIENT_ID,
        "response_type": "code",
        "scope": "openid email phone",
        "redirect_uri": settings.COGNITO_REDIRECT_URI,
    }

    # Pass-through optional `service` param
    service = request.query_params.get("service")
    #print("RAW QUERY PARAMS:", dict(request.query_params))
    #print("RAW URL:", request.url)
    #print('Service:',service)
    if service:
        params["state"] = service

    login_url = f"{settings.COGNITO_DOMAIN_WEB}/login?{urlencode(params)}"

    return RedirectResponse(
        url=login_url,
        status_code=302,
    )

@router.post("/debug/clear-cookies")
async def clear(response: Response):
    response.delete_cookie("refresh_token", path="/")
    response.delete_cookie("refresh_token", path="/auth/refresh")
    response.delete_cookie("access_token", path="/")
    return {"cleared": True}

