import hashlib
from typing import List
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from openai import AsyncOpenAI

from app.core.settings import OPENAI_API_KEY,OPENAI_EMBEDDING_MODEL
from app.pg.models.entity_embedding import EntityEmbedding


# ---------------------------------------
# OPENAI CLIENT
# ---------------------------------------

openai_client = AsyncOpenAI(
    api_key=OPENAI_API_KEY
)


# ---------------------------------------
# INTERNAL: HASH
# ---------------------------------------

def _hash_content(text: str) -> str:
    return hashlib.sha256(text.strip().encode("utf-8")).hexdigest()


# ---------------------------------------
# INTERNAL: OPENAI EMBEDDING CALL
# ---------------------------------------

async def _generate_embedding(text: str) -> List[float]:
    response = await openai_client.embeddings.create(
        model=OPENAI_EMBEDDING_MODEL,
        input=text,
    )
    return response.data[0].embedding


# ---------------------------------------
# PUBLIC: UPSERT ENTITY EMBEDDING
# ---------------------------------------

async def upsert_entity_embedding(
    db: AsyncSession,
    *,
    entity_type: str,   # property | floor | room | resource
    entity_id: UUID,
    scope: str,         # search | locality | description
    text: str,
) -> bool:
    """
    Returns:
        True  -> inserted
        False -> skipped (already exists)
    """

    content_hash = _hash_content(text)

    # 1️⃣ Dedup check
    exists = await db.scalar(
        select(EntityEmbedding.id).where(
            EntityEmbedding.entity_type == entity_type,
            EntityEmbedding.entity_id == entity_id,
            EntityEmbedding.scope == scope,
            EntityEmbedding.content_hash == content_hash,
        )
    )

    if exists:
        return False

    # 2️⃣ Generate embedding (ONLY if needed)
    embedding = await _generate_embedding(text)

    # 3️⃣ Persist
    db.add(
        EntityEmbedding(
            entity_type=entity_type,
            entity_id=entity_id,
            scope=scope,
            embedding=embedding,
            content_hash=content_hash,
        )
    )

    return True

