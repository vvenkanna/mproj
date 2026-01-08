from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, insert, update
from app.pg.models.entity_embedding import EntityEmbedding


async def get_embedding(
    db: AsyncSession,
    entity_id,
    scope: str,
):
    result = await db.execute(
        select(EntityEmbedding).where(
            EntityEmbedding.entity_id == entity_id,
            EntityEmbedding.scope == scope,
        )
    )
    return result.scalar_one_or_none()


async def upsert_embedding(
    db: AsyncSession,
    entity_id,
    entity_type:str,
    scope: str,
    embedding,
    content_hash: str,
):
    existing = await get_embedding(db, entity_id, scope)

    if existing:
        await db.execute(
            update(EntityEmbedding)
            .where(EntityEmbedding.id == existing.id)
            .values(
                entity_type=entity_type,
                embedding=embedding,
                content_hash=content_hash,
            )
        )
    else:
        await db.execute(
            insert(EntityEmbedding).values(
                entity_id=entity_id,
                entity_type=entity_type,
                scope=scope,
                embedding=embedding,
                content_hash=content_hash,
            )
        )

