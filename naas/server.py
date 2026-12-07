"""gRPC server hosting NoService together with reflection."""

import asyncio
import logging
import signal

import grpc
from grpc_reflection.v1alpha import reflection

from .service import SERVICE_NAME, NoService
from .v1 import no_service_pb2_grpc

logger = logging.getLogger(__name__)

DEFAULT_ADDRESS = "[::]:50051"


class NoServer:
    """Runs NoService and reflection on one plaintext gRPC server.

    Creating the object only stores settings; the server is built and bound in `start()`.
    """

    def __init__(self, *, address: str = DEFAULT_ADDRESS) -> None:
        self._address = address
        self._server: grpc.aio.Server | None = None
        # Port actually bound, known after start(); differs from the address when port 0 is requested.
        self.port: int | None = None

    async def start(self) -> None:
        """Bind the address and start accepting calls.

        gRPC raises RuntimeError if the address cannot be bound.
        """
        # Without SO_REUSEPORT off a second server could silently share the port.
        server = grpc.aio.server(options=[("grpc.so_reuseport", 0)])
        no_service_pb2_grpc.add_NoServiceServicer_to_server(NoService(), server)
        reflection.enable_server_reflection(
            [SERVICE_NAME, reflection.SERVICE_NAME], server
        )

        port = server.add_insecure_port(self._address)

        await server.start()
        self._server = server
        self.port = port
        logger.info("Listening on %s, port %d (plaintext)", self._address, port)

    async def stop(self) -> None:
        """Stop the server at once, cancelling calls in progress, and release the address."""

        if self._server is None:
            return

        await self._server.stop(None)
        self._server = None
        logger.info("Server stopped")

    async def serve_until_signal(self) -> None:
        """Start the server, wait for SIGTERM or SIGINT and stop it."""
        stop_requested = asyncio.Event()
        loop = asyncio.get_running_loop()

        for signal_number in (signal.SIGTERM, signal.SIGINT):
            loop.add_signal_handler(signal_number, stop_requested.set)

        try:
            await self.start()
            await stop_requested.wait()

        finally:
            for signal_number in (signal.SIGTERM, signal.SIGINT):
                loop.remove_signal_handler(signal_number)

            await self.stop()
