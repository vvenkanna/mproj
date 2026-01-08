from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from app.core.db import get_db
from app.pg.services.embeddings import generate_embedding

router = APIRouter(prefix="/search", tags=["Universal Search"])
def build_jsonb_filters(filters: dict):
    clauses = []
    params = {}

    idx = 0
    for key, value in filters.items():
        idx += 1
        param_key = f"val_{idx}"

        # price.monthly.max → description_data->'pricing'->'monthly'->>'price'
        path = key.split(".")
        json_path = "description_data"
        for p in path[:-1]:
            json_path += f"->'{p}'"

        json_path += f"->>'{path[-1]}'"

        if isinstance(value, bool):
            clauses.append(f"({json_path})::boolean = :{param_key}")
        elif isinstance(value, (int, float)):
            clauses.append(f"({json_path})::numeric <= :{param_key}")
        else:
            clauses.append(f"{json_path} ILIKE :{param_key}")

        params[param_key] = value if value is not None else ""

    return clauses, params
@router.post("")
async def universal_search(payload: dict, db: AsyncSession = Depends(get_db)):
    try:
        service = payload["service"]
        location = payload["location"]
        filters = payload.get("filters", {})
        query_text = payload.get("query", "").strip()
        limit = int(payload.get("limit", 10))
    except KeyError as e:
        raise HTTPException(400, f"Missing key: {e}")

    # --------------------------------------------------
    # 1️⃣ Embedding (ONLY if query text exists)
    # --------------------------------------------------
    query_vector = None
    if query_text:
        query_vector = await generate_embedding(query_text)

    # --------------------------------------------------
    # 2️⃣ Dynamic JSONB Filters
    # --------------------------------------------------
    filter_clauses, filter_params = build_jsonb_filters(filters)
    filter_sql = " AND ".join(filter_clauses)

    # --------------------------------------------------
    # 3️⃣ Final SQL
    # --------------------------------------------------
    sql = f"""
    WITH geo_properties AS (
        SELECT id
        FROM properties
        WHERE ST_DWithin(
            location,
            ST_SetSRID(ST_MakePoint(:lng, :lat), 4326),
            :radius_m
        )
    ),

    candidates AS (
        SELECT
            r.id AS unit_id,
            r.description_data,
            fe.embedding AS floor_embedding,
            ue.embedding AS unit_embedding
        FROM geo_properties gp
        JOIN floors f ON f.property_id = gp.id
        JOIN rooms r ON r.floor_id = f.id

        LEFT JOIN entity_embeddings fe
            ON fe.entity_type = 'floor'
            AND fe.entity_id = f.id
            AND fe.scope = 'locality'

        LEFT JOIN entity_embeddings ue
            ON ue.entity_type IN ('room', 'resource')
            AND ue.entity_id = r.id
            AND ue.scope = 'search'

        WHERE 1=1
        {f"AND {filter_sql}" if filter_sql else ""}
    )

    SELECT *,
        CASE
            WHEN :query_vector IS NULL THEN 0
            ELSE (
                COALESCE((unit_embedding <=> :query_vector), 1) * 0.7 +
                COALESCE((floor_embedding <=> :query_vector), 1) * 0.3
            )
        END AS score
    FROM candidates
    ORDER BY score ASC
    LIMIT :limit
    """

    params = {
        "lat": location["lat"],
        "lng": location["lng"],
        "radius_m": location["radius_km"] * 1000,
        "query_vector": query_vector,
        "limit": limit,
        **filter_params,
    }

    res = await db.execute(text(sql), params)
    rows = res.mappings().all()

    return {
        "count": len(rows),
        "results": rows,
    }

