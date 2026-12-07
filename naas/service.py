"""Implementation of the naas.v1.NoService gRPC service."""

import json
import random
from importlib import resources

import grpc

from .v1 import no_service_pb2, no_service_pb2_grpc

SERVICE_NAME = no_service_pb2.DESCRIPTOR.services_by_name["NoService"].full_name


class NoService(no_service_pb2_grpc.NoServiceServicer):
    """Answers every request with a random reason from the bundled list."""

    def __init__(self) -> None:
        text = (
            resources.files(__package__)
            .joinpath("reasons.json")
            .read_text(encoding="utf-8")
        )
        self.reasons: tuple[str, ...] = tuple(json.loads(text))

    async def GetReason(
        self,
        request: no_service_pb2.GetReasonRequest,
        context: grpc.aio.ServicerContext,
    ) -> no_service_pb2.GetReasonResponse:
        """Return one reason chosen at random."""
        return no_service_pb2.GetReasonResponse(reason=random.choice(self.reasons))
