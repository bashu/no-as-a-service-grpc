# Design

## Context

The current service is a single `main.py` (FastAPI + slowapi) reading `reasons.json` next to it, run by
`fastapi run`, with no tests. See proposal.md for motivation and specs/ for the required behaviour.
The project targets Python 3.14 and is managed with uv; `uv.lock` stays in VCS because the service is
deployed from the repository.

## Goals / Non-Goals

**Goals:**
- A small service, run from the repository, whose only runtime dependencies are the grpcio family and protobuf.
- Clear module boundaries: contract, reason source, service, server runtime, CLI.
- Fast tests that exercise a real server in-process, without network beyond loopback.

**Non-Goals:**
- REST, gRPC-Web or Connect compatibility.
- TLS or mTLS in the service; client authentication.
- Kubernetes manifests.
- Setting up CI. No CI exists yet; the stub drift check is added when CI is introduced.
- Command-line options: the address is fixed at `[::]:50051`.

## Decisions

### Not packaged; module layout follows the proto package

The project is not built or installed: no build backend, so uv does not install it, and no
`[project.scripts]`. The owner chose this over the personal standard (src-layout hatchling package with
a console command), because the service is only ever run from the repository and in its container.
It is started with `python -m naas` from the repository root through `naas/__main__.py`, Python's
convention for running a module directory; the owner chose this although the personal standard forbids
`__main__.py`, since that rule targets packages with a console command. Tests run as `python -m pytest` from the root, which puts the root on the import path.

```
naas/
  __init__.py
  __main__.py         # logging setup, runs the server; run as python -m naas
  server.py           # builds and runs grpc.aio server: options, reflection, shutdown
  service.py          # NoService: loads the reasons, answers GetReason
  reasons.json        # master copy, unchanged
  v1/
    __init__.py
    no_service.proto
    no_service_pb2.py, no_service_pb2.pyi, no_service_pb2_grpc.py   # generated, committed
```

`protoc` writes imports from the path of the `.proto` relative to the include root. With
`-I .` and the file at `naas/v1/no_service.proto`, the generated `_grpc.py` imports
`from naas.v1 import no_service_pb2`, which resolves when the repository root is on the import path.
Placing the proto elsewhere yields top-level `import no_service_pb2`, which breaks.
The module directory is therefore `naas`, matching the proto package `naas.v1`.

Alternative: a package named after the distribution (`no_as_a_service_grpc`) with a proto package to
match — rejected as a clumsy proto package name.

### Generated stubs are committed

Stubs are generated with `grpcio-tools` (development dependency only):

```
python -m grpc_tools.protoc -I . --python_out=. --pyi_out=. --grpc_python_out=. naas/v1/no_service.proto
```

The command is documented for contributors. `grpcio-tools` is kept on the same minor version as
`grpcio`, because generated code checks the `grpcio` and `protobuf` runtime versions at import.

Alternatives: generation in a hatchling build hook (puts a heavy native build dependency into every
install, including `uv sync` and Docker); `grpc.protos_and_services()` at runtime (experimental API,
`grpcio-tools` at runtime).

### Contract

```
syntax = "proto3";
package naas.v1;

service NoService {
  rpc GetReason(GetReasonRequest) returns (GetReasonResponse);
}

message GetReasonRequest {}
message GetReasonResponse { string reason = 1; }
```

A dedicated empty request message instead of `google.protobuf.Empty` leaves room for fields without
changing the method signature.

### Reasons

`NoService` reads `reasons.json` through `importlib.resources` when created and answers each call with
`random.choice` over it; no separate module or class holds the list. The file is not validated: it is
the project's own unchanged master copy, not external input. `random.choice` is enough: `secrets` is unnecessary because the choice is not security-relevant. Tests check that a
reason comes from the list, not which one, so randomness needs no substitution.

### Server runtime

`server.py` builds a `grpc.aio` server with gRPC's default limits: a call costs a random pick from a
list in memory, so no own limits on message size, concurrency or streams are set. The only option
turns off `SO_REUSEPORT`, so a busy address is reported instead of silently shared. Reflection uses
`grpc_reflection` for `naas.v1.NoService`. There is no `grpc.health.v1.Health` service: the owner
dropped it, and nothing in scope (no Kubernetes, no container `HEALTHCHECK`) would call it. On `SIGTERM`/`SIGINT` (asyncio signal handlers) the server stops at
once with `server.stop(None)`: calls take microseconds, so no grace period is kept.

Binding uses `add_insecure_port`. A bind failure is not wrapped: gRPC's `RuntimeError` ends the process
with a traceback and exit status 1, and gRPC itself logs the cause (for example `Address already in use`).
The actually bound port is logged.

### Entry point

`__main__.py` runs `main()` when executed as `python -m naas`. It takes no arguments, configures logging to stderr and runs the server on `[::]:50051` until a signal. `NoServer` still accepts an address so
the integration tests can use `127.0.0.1:0`; it is not exposed on the command line.

### Tests

pytest with `pytest-asyncio` (development dependencies). Layout mirrors modules:
`tests/test_service.py`, `tests/test_server.py`.
Integration tests start the real server on `127.0.0.1:0` and call it with a real channel: `GetReason`,
reflection listing, busy address. The command itself always binds
port 50051, so it has no automated tests: a test would depend on that port being free. Its run,
`SIGTERM` exit and busy-port error are checked by hand.

### Container

The Dockerfile installs the locked dependencies with a single `uv sync`, copies only `naas/`, runs as
an unprivileged user, exposes 50051 and starts `python -m naas` from `/app`. `--forwarded-allow-ips` disappears along with
FastAPI. The devcontainer forwards 50051.

## Risks / Trade-offs

- [Plaintext on all interfaces by default] → deploy only on a private network or behind a TLS proxy;
  README states this.
- [Committed stubs drift from the `.proto`] → single documented regeneration command; CI drift check once
  CI exists.
- [grpcio wheels for Python 3.14 on the target platforms (macOS x86_64, Linux)] → verify on first
  `uv sync`; fall back to the newest Python with wheels if missing.
- [Generated code rejects mismatched `protobuf`/`grpcio` runtime] → keep `grpcio-tools` and `grpcio`
  in step; lock file pins the runtime.
- [Breaking change for HTTP clients] → they keep using the FastAPI and Node deployments.

## Migration Plan

No data to migrate. The new service is deployed separately from the HTTP deployments; rollback means
running the previous image.
