import socket

import pytest
from grpc_reflection.v1alpha import reflection_pb2, reflection_pb2_grpc

from naas.server import NoServer
from naas.service import NoService
from naas.v1 import no_service_pb2, no_service_pb2_grpc


async def test_get_reason_returns_bundled_reason(start_server, open_channel):
    server = await start_server()
    stub = no_service_pb2_grpc.NoServiceStub(open_channel(server))

    response = await stub.GetReason(no_service_pb2.GetReasonRequest())

    assert response.reason in NoService().reasons


async def test_reflection_lists_services(start_server, open_channel):
    server = await start_server()
    stub = reflection_pb2_grpc.ServerReflectionStub(open_channel(server))

    call = stub.ServerReflectionInfo(
        iter([reflection_pb2.ServerReflectionRequest(list_services="")])
    )
    responses = [response async for response in call]

    names = {service.name for service in responses[0].list_services_response.service}
    assert "naas.v1.NoService" in names


async def test_busy_address_fails_to_start():

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen()
        address = f"127.0.0.1:{listener.getsockname()[1]}"

        with pytest.raises(RuntimeError, match=f"Failed to bind to address {address}"):
            await NoServer(address=address).start()
