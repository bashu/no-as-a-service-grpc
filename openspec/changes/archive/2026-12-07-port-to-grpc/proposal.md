# Proposal

## Why

No-as-a-Service currently exists only as a public HTTP/JSON API (FastAPI port of the original
Node/Express service). This repository turns it into a gRPC microservice so other services can
consume random rejection reasons through a typed, versionable contract, with gRPC server reflection.

## What Changes

- **BREAKING**: Replace the HTTP API (`GET /no`, JSON body `{"reason": ...}`) with a gRPC service
  `naas.v1.NoService/GetReason` returning a random reason from the bundled list.
- **BREAKING**: Remove per-IP rate limiting (slowapi), CORS and the trust in `cf-connecting-ip` and
  `X-Forwarded-For` headers. Rate limiting for public exposure is delegated to a gateway in front of
  the service.
- Add gRPC server reflection.
- Restructure the code as the module directory `naas/` at the repository root, run from the
  repository with `python -m naas` (not packaged or installed); `main.py` is removed and `reasons.json`
  moves into `naas/`
  (content unchanged: it is the master copy of the original list, duplicates included).
- Use standard `logging` for diagnostics.
- Update the Dockerfile, devcontainer and README for the gRPC service; remove FastAPI and slowapi
  dependencies and add `grpcio`, `grpcio-reflection` and `protobuf`.
- Add a pytest suite: unit tests and integration tests against a real in-process server on a local
  ephemeral port.

## Capabilities

### New Capabilities
- `reason-service`: the `naas.v1.NoService` gRPC contract — returning a random rejection reason from
  the bundled list.
- `grpc-server`: running the service — fixed listening address, plaintext transport,
  reflection, startup and shutdown behaviour.

### Modified Capabilities

None (no existing specs).

## Impact

- Code: `main.py` replaced by the `naas/` modules at the repository root; new `.proto` contract and generated stubs.
- API: all existing HTTP clients (`GET /no`) stop working against this service; they should keep
  using the FastAPI/Node deployments.
- Dependencies: FastAPI and slowapi removed; grpcio family and protobuf added; `grpcio-tools` and
  pytest as development dependencies.
- Deployment: container exposes a gRPC port (HTTP/2) instead of HTTP on 8000; Kubernetes is out of scope.
