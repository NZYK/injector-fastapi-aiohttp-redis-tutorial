from aiohttp import ClientSession, ClientTimeout


class GiphyClient:
    BASE_URL = "https://api.giphy.com/v1"

    def __init__(self, api_key: str, timeout: float):
        self._api_key = api_key
        self._timeout = ClientTimeout(total=timeout)

    async def search(self, query: str, limit: int):
        url = f"{self.BASE_URL}/gifs/search"
        params = {
            "q": query,
            "api_key": self._api_key,
            "limit": limit,
        }

        async with ClientSession(timeout=self._timeout) as session:
            async with session.get(url, params=params) as response:
                response.raise_for_status()
                return await response.json()
