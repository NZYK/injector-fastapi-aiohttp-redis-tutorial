import asyncio

import aiohttp
import redis.asyncio as redis
from injector import InstanceProvider, Module, provider, singleton

from .core import Settings
from .services import AiohttpSessionResource, GifSearchService, GiphyClient


class SettingsModule(Module):
    def configure(self, binder):
        binder.bind(Settings, to=InstanceProvider(Settings()), scope=singleton)


class RedisModule(Module):
    @singleton
    @provider  # コネクションプールはsingletonで提供
    def singleton_redis_connection_pool(self, settings: Settings) -> redis.ConnectionPool:
        return redis.ConnectionPool.from_url(settings.REDIS_URL, decode_responses=True)

    @provider
    def redis(self, connection_pool: redis.ConnectionPool) -> redis.Redis:
        return redis.Redis(connection_pool=connection_pool)


class AiohttpModule(Module):
    @singleton
    @provider
    def singleton_aiohttp_session_resource(self, settings: Settings) -> AiohttpSessionResource:
        return AiohttpSessionResource(settings.aiohttp_request_timeout)

    @provider
    def aiohttp_client_session(self, resource: AiohttpSessionResource) -> aiohttp.ClientSession:
        return resource.session


class GifSearchModule(Module):
    @singleton
    @provider
    def singleton_semaphore(self, settings: Settings) -> GiphyClient.Semaphore:
        return asyncio.Semaphore(settings.giphy_api_concurrency_limit)

    @provider
    def giphy_client(
        self, settings: Settings, client_session: aiohttp.ClientSession, semaphore: GiphyClient.Semaphore
    ) -> GiphyClient:
        return GiphyClient(api_key=settings.GIPHY_API_KEY, client_session=client_session, semaphore=semaphore)

    @provider
    def gif_search_service(
        self,
        giphy_client: GiphyClient,
        redis_client: redis.Redis,
        settings: Settings,
    ) -> GifSearchService:
        return GifSearchService(
            client=giphy_client,
            redis_client=redis_client,
            cache_ttl=settings.giphy_cache_ttl,
        )
