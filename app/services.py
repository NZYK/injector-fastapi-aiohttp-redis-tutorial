import asyncio
import json
import logging
from typing import NewType, TypedDict

import aiohttp
import redis.asyncio as redis
from aiohttp import ClientTimeout

logger = logging.getLogger(__name__)


class AiohttpSessionResource:
    """ClientSessionの生成と破棄を管理するラッパークラス。

    sessionを使用するイベントループ内でstart()およびclose()を呼び出す必要があります。
    """

    def __init__(self, timeout: float):
        self._session: aiohttp.ClientSession = None
        self._timeout = ClientTimeout(total=timeout)

    async def start(self):
        self._session = aiohttp.ClientSession(timeout=self._timeout)

    async def close(self):
        if self._session:
            await self._session.close()
            self._session = None

    @property
    def session(self) -> aiohttp.ClientSession:
        if self._session is None:
            raise RuntimeError("AiohttpSessionWrapper is not initialized. call start() first.")
        return self._session


class GiphyClient:
    """Giphy APIとの通信を担当するクラス"""

    BASE_URL = "https://api.giphy.com/v1"
    Semaphore = NewType("Semaphore", asyncio.Semaphore)

    def __init__(self, api_key: str, client_session: aiohttp.ClientSession, semaphore: Semaphore):
        self._api_key = api_key
        self._client_session = client_session
        self._semaphore = semaphore

    async def search(self, query: str, limit: int) -> dict:
        url = f"{self.BASE_URL}/gifs/search"
        params = {
            "q": query,
            "api_key": self._api_key,
            "limit": limit,
        }

        async with self._semaphore:
            async with self._client_session.get(url, params=params) as response:
                response.raise_for_status()
                return await response.json()


class GifSearchService:
    class GifSearchResponse(TypedDict):
        url: str
        title: str

    def __init__(self, client: GiphyClient, redis_client: redis.Redis, cache_ttl: int):
        self._client = client
        self._redis = redis_client
        self._ttl = cache_ttl

    async def search(self, query: str, limit: int) -> list[GifSearchResponse]:
        if not query:
            return []

        # 1. キャッシュキーを生成
        cache_key = self._cache_key(query, limit)

        # 2. キャッシュを確認。存在すればそれを返す
        if (cached_data := await self._fetch_cache(cache_key)) is not None:  # 空配列でもキャッシュなので通す
            logger.info(f"Cache hit for key: {cache_key}")
            return cached_data

        logger.info(f"Cache miss for key: {cache_key}")

        # 3. キャッシュがなければ Giphy API を呼び出す
        result = await self._client.search(query, limit)
        gifs: list[GifSearchService.GifSearchResponse] = [
            {"url": item["url"], "title": item["title"]} for item in result.get("data", [])
        ]

        # 4. 結果をキャッシュに保存
        await self._set_cache(cache_key, gifs)
        logger.info(f"Cached data for key: {cache_key}")

        return gifs

    def _cache_key(self, query: str, limit: int = 10) -> str:
        return f"giphy:search:{query}:{limit}"

    async def _fetch_cache(self, cache_key: str) -> list[GifSearchResponse] | None:
        if cached_data := await self._redis.get(cache_key):
            return json.loads(cached_data)

        return None

    async def _set_cache(self, cache_key: str, data: list[GifSearchResponse]) -> None:
        await self._redis.setex(cache_key, self._ttl, json.dumps(data))
