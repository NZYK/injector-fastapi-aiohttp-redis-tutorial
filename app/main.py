import logging

import redis.asyncio as redis
from fastapi import FastAPI
from injector import Injector

from .di_modules import AiohttpModule, GifSearchModule, RedisModule, SettingsModule
from .routes import router
from .services import AiohttpSessionResource

# logging.basicConfig(level=logging.DEBUG)
# logging.getLogger("injector").setLevel(logging.DEBUG)


def create_app_injector() -> Injector:
    app_injector = Injector(
        [
            SettingsModule(),
            RedisModule(),
            AiohttpModule(),
            GifSearchModule(),
        ]
    )
    return app_injector


async def lifespan(app: FastAPI):
    app_injector: Injector = app.state.injector

    redis_client = app_injector.get(redis.Redis)
    redis_connection_pool = app_injector.get(redis.ConnectionPool)
    aiohttp_client_session_resource = app_injector.get(AiohttpSessionResource)

    await redis_client.ping()
    await aiohttp_client_session_resource.start()

    yield

    await aiohttp_client_session_resource.close()
    await redis_connection_pool.disconnect()


def create_app() -> FastAPI:
    app = FastAPI(lifespan=lifespan)
    app.include_router(router)
    app.state.injector = create_app_injector()  # app.stateにInjectorを保存
    return app


app = create_app()
