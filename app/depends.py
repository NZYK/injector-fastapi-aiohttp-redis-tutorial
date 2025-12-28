from typing import Annotated

import redis.asyncio as redis
from fastapi import APIRouter, Depends, Request
from injector import Injector

from .services import GifSearchService

router = APIRouter()


def get_injector(request: Request) -> Injector:
    return request.app.state.injector


def get_redis_client(injector: Annotated[Injector, Depends(get_injector)]) -> redis.Redis:
    return injector.get(redis.Redis)


def get_gif_search_service(injector: Annotated[Injector, Depends(get_injector)]) -> GifSearchService:
    return injector.get(GifSearchService)
