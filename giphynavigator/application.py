from aiohttp import web

from . import handlers
from .containers import Container


def create_app() -> web.Application:
    container = Container()
    container.config.giphy.api_key.from_env("GIPHY_API_KEY")

    app = web.Application()
    app.container = container

    app.add_routes(
        [
            web.get("/", handlers.index),
        ]
    )

    return app


if __name__ == "__main__":
    app = create_app()
    web.run_app(app)
