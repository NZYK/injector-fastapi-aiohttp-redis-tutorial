from typing import Annotated

import redis.asyncio as redis
from fastapi import APIRouter, Depends, Query

from .depends import get_gif_search_service, get_redis_client
from .services import GifSearchService

router = APIRouter()


@router.get("/search")
async def search(
    service: Annotated[GifSearchService, Depends(get_gif_search_service)],
    q: str = Query(..., description="Search query"),
    limit: int = Query(10, le=50),
):
    return await service.search(q, limit)


@router.get("/ping_redis")
async def ping_redis(
    redis_client: Annotated[redis.Redis, Depends(get_redis_client)],
):
    try:
        redis_client_id = id(redis_client)
        connection_pool_id = id(redis_client.connection_pool)
        pong = await redis_client.ping()
        return {"redis_pong": pong, "redis_client_id": redis_client_id, "connection_pool_id": connection_pool_id}
    except redis.RedisError as e:
        return {"error": str(e)}
