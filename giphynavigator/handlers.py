from aiohttp import web
from dependency_injector.wiring import Provide, inject

from .containers import Container
from .services import SearchService


@inject
async def index(
    request: web.Request, search_service: SearchService = Provide[Container.search_service]
) -> web.Response:
    query = request.query.get("query", "Dependency Injector")
    limit = int(request.query.get("limit", 10))

    gifs = await search_service.search(query, limit)

    return web.json_response(
        {
            "query": query,
            "limit": limit,
            "gifs": gifs,
        }
    )
