from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool

from app.core.config import get_settings

settings = get_settings()

# -----------------------------
# ENGINE (Lambda-safe)
# -----------------------------
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=False,
    poolclass=NullPool,   # 🔥 REQUIRED for Lambda + asyncpg
)

# -----------------------------
# SESSION FACTORY
# -----------------------------
SessionLocal = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
    autocommit=False,
)

# -----------------------------
# DEPENDENCY (PER REQUEST)
# -----------------------------
async def get_db():
    async with SessionLocal() as db:
        try:
            yield db
        finally:
            # Explicit close helps in warm Lambda containers
            await db.close()

