# Tasks

## 1. Project setup and dependencies

- [x] 1.1 Make `pyproject.toml` a non-packaged uv project (no build backend or scripts); verify `uv sync` does not install the project and `uv run python -m pytest` imports `naas` from the repository root
- [x] 1.2 Replace runtime dependencies with `grpcio`, `grpcio-reflection`, `protobuf`; add development dependencies `grpcio-tools` (same minor as `grpcio`), `pytest`, `pytest-asyncio`; verify `uv sync` succeeds on Python 3.14 and `uv.lock` is updated
- [x] 1.3 Move `reasons.json` to `naas/reasons.json` byte-for-byte unchanged and remove `main.py`; verify with a checksum comparison against the original file

## 2. Contract

- [x] 2.1 Write `naas/v1/no_service.proto` (package `naas.v1`, `NoService.GetReason`, `GetReasonRequest`, `GetReasonResponse`) per design.md; verify `grpc_tools.protoc` compiles it without warnings
- [x] 2.2 Generate and commit `no_service_pb2.py`, `no_service_pb2.pyi`, `no_service_pb2_grpc.py` with the documented command; verify `python -c "from naas.v1 import no_service_pb2_grpc"` works from the repository root

## 3. Service

- [x] 3.1 Implement `service.py` with the `NoService` servicer, which loads the bundled list via `importlib.resources` and picks with `random.choice`; verify `tests/test_service.py` shows the list is loaded whole and the integration tests in `tests/test_server.py` show `GetReason` returns a reason from it

## 4. Server runtime

- [x] 4.1 Implement `server.py`: build the `grpc.aio` server, register the service and reflection, bind with `add_insecure_port`, report the bound port and let gRPC's bind error propagate; verify integration tests in `tests/test_server.py` on `127.0.0.1:0` for `GetReason`, reflection listing and busy address

## 5. Entry point

- [x] 5.1 Implement the entry point `naas/__main__.py`: no options, server on `[::]:50051`, logging to stderr, SIGTERM/SIGINT handling; verify by hand that a second instance on the busy port fails with gRPC's bind error and a non-zero exit status
- [x] 5.2 Verify shutdown end to end by hand: start `python -m naas`, call `GetReason`, send `SIGTERM` and expect exit status 0
- [x] 5.3 Verify the documented local run: `uv sync`, then `uv run python -m naas` from the repository root and `grpcurl -plaintext localhost:50051 naas.v1.NoService/GetReason` returns a reason

## 6. Container and documentation

- [x] 6.1 Rewrite the Dockerfile per design.md (single locked `uv sync`, only `naas/` copied, unprivileged user, `EXPOSE 50051`, `CMD ["python", "-m", "naas"]`), update the devcontainer port; verify `docker build` succeeds and `grpcurl -plaintext localhost:50051 naas.v1.NoService/GetReason` against the running container returns a reason
- [x] 6.2 Rewrite README for the gRPC service: what it does, the contract, running locally and in Docker, `grpcurl` examples, the plaintext/private-network note and the breaking change relative to the HTTP API; keep credits and remove the HTTP-only sections and relative links; verify every documented command runs as written
- [x] 6.3 Add CONTRIBUTING with the stub regeneration command, the `grpcio-tools`/`grpcio` version rule and the requirement to follow USERNAME.md; verify regenerating stubs with the documented command leaves `git diff` empty

## 7. Integration check

- [x] 7.1 Run the full `pytest` suite from a clean `uv sync` and `openspec validate port-to-grpc --strict`; verify both pass and report the actual results

## Workflow follow-up

- Archive the change after review.
- Add the stub drift check to CI once CI is introduced.
