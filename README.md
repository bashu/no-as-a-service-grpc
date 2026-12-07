# ❌ No-as-a-Service (gRPC)

Ever needed a graceful way to say “no”?
This tiny gRPC microservice returns random, generic, creative, and sometimes hilarious rejection reasons —
perfectly suited for any scenario: personal, professional, student life, dev life, or just because.

It is a gRPC port of the original Node/Express [no-as-a-service](https://github.com/hotheadhacker/no-as-a-service)
by hotheadhacker, made for other services that want their “no” over a typed contract instead of HTTP/JSON.
If you need the plain HTTP API (`GET /no`), use the original service or its
[FastAPI port](https://github.com/bashu/no-as-a-service-fastapi) — this one does not speak HTTP/JSON.

## 🚀 API

```proto
package naas.v1;

service NoService {
  rpc GetReason(GetReasonRequest) returns (GetReasonResponse);
}

message GetReasonRequest {}
message GetReasonResponse { string reason = 1; }
```

The server also provides server reflection, so tools like [grpcurl](https://github.com/fullstorydev/grpcurl) work without the `.proto` file:

```bash
grpcurl -plaintext localhost:50051 naas.v1.NoService/GetReason
```

```json
{
  "reason": "This feels like something Future Me would yell at Present Me for agreeing to."
}
```

## 🛠️ Running it

You need [uv](https://docs.astral.sh/uv/). From the root of a clone of this repository:

```bash
uv sync
uv run python -m naas
```

The server listens on port 50051 on all interfaces. `SIGTERM` or `Ctrl+C` stops it.

### 🐳 Docker

```bash
docker build -t naas-grpc .
docker run --rm -p 50051:50051 naas-grpc
```

### 🔒 Before exposing it

The service speaks plaintext gRPC and has no rate limiting. Run it on a private network, or put a gateway
in front of it that terminates TLS and limits request rates.

## 🤝 Contributing

See [CONTRIBUTING.md](https://github.com/bashu/no-as-a-service-grpc/blob/main/CONTRIBUTING.md).

## 👤 Author

Created with creative stubbornness by [hotheadhacker](https://github.com/hotheadhacker)

gRPC port by [bashu](https://github.com/bashu)

## 📄 License

MIT — do whatever, just don’t say yes when you should say no.

## 🐧 Testimonials

> "I tried to integrate No-as-a-Service into the Linux kernel to reject bad patches automatically, but it started rejecting my own commits. 10/10, absolutely ruthless."
>
> — **Linus Torvalds** (probably)
