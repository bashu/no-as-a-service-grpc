from collections.abc import AsyncIterator, Awaitable, Callable

import grpc
import pytest

from naas.server import NoServer


@pytest.fixture
async def start_server() -> AsyncIterator[Callable[[], Awaitable[NoServer]]]:
    """Start NoServer on a free loopback port; servers are stopped after the test."""
    servers = []

    async def start() -> NoServer:
        server = NoServer(address="127.0.0.1:0")
        await server.start()
        servers.append(server)
        return server

    yield start

    for server in servers:
        await server.stop()


@pytest.fixture
async def open_channel() -> AsyncIterator[Callable[[NoServer], grpc.aio.Channel]]:
    """Open plaintext channels to started servers; channels are closed after the test."""
    channels = []

    def open_(server: NoServer) -> grpc.aio.Channel:
        channel = grpc.aio.insecure_channel(f"127.0.0.1:{server.port}")
        channels.append(channel)
        return channel

    yield open_

    for channel in channels:
        await channel.close()
