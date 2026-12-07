# Contributing

Contributions are welcome: bug reports, fixes and new rejection reasons alike.

## Rules

Follow the rules in `USERNAME.md` at the root of the repository — this applies to people and coding
agents alike.

`naas/reasons.json` is the master copy of the original project's list: keep it byte-for-byte unchanged,
duplicates included. New reasons belong in the
[original project](https://github.com/hotheadhacker/no-as-a-service).

## Development

```bash
uv sync
uv run python -m pytest
```

## Changing the gRPC contract

The contract lives in `naas/v1/no_service.proto`. The generated modules next to it are committed;
after editing the `.proto`, regenerate them from the repository root:

```bash
uv run python -m grpc_tools.protoc -I . --python_out=. --pyi_out=. --grpc_python_out=. naas/v1/no_service.proto
```

Keep `grpcio-tools` on the same minor version as `grpcio`: the generated code refuses to import with an
older `grpcio` or `protobuf` runtime than the one it was generated for. When upgrading `grpcio`, upgrade
`grpcio-tools` with it, regenerate, and raise the lower bound of `protobuf` in `pyproject.toml` to the
version named in the header of `no_service_pb2.py`.
