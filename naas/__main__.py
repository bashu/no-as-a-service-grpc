"""Entry point: `python -m naas`."""

import asyncio
import logging

from .server import NoServer


def main() -> None:
    """Serve on [::]:50051 until SIGTERM or SIGINT."""
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s"
    )
    asyncio.run(NoServer().serve_until_signal())


if __name__ == "__main__":
    main()
