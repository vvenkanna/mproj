from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from mangum import Mangum

from app.auth.router import router as auth_router
from app.api.router import router as protected_router
from app.core.config import validate_settings

app = FastAPI()

validate_settings()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://message.pe",
        #"http://localhost:5173",
        #"https://bbb.blackboardlive.com",
        #"https://dev.indexeducare.com"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(protected_router)
#for r in app.routes:
#    print('ROUTES:',r.path)
# 🔥 REQUIRED FOR LAMBDA
handler = Mangum(app)

