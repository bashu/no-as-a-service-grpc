# grpc-server Specification

## Purpose

Runs the No-as-a-Service gRPC service as a standalone process: where it listens, server reflection,
and stopping on a signal.

## Requirements

### Requirement: Listening address
The server SHALL listen on `[::]:50051`, port 50051 on all interfaces; the address is not configurable.
In a container the host port is chosen with Docker's port mapping. Once listening, the server SHALL log
the address it listens on.

#### Scenario: Server listens on port 50051
- **WHEN** the server is started
- **THEN** it accepts calls on port 50051 on all interfaces and logs `[::]:50051`

### Requirement: Server reflection
The server SHALL implement gRPC server reflection for `naas.v1.NoService`, so generic clients can
discover and call it without the `.proto` files.

#### Scenario: Discovery without proto files
- **WHEN** a reflection client lists the server's services
- **THEN** the list contains `naas.v1.NoService`

### Requirement: Stop on signal
On `SIGTERM` or `SIGINT` the server SHALL stop at once, release its listening socket and exit with
status 0. Calls in progress are cancelled.

#### Scenario: SIGTERM
- **GIVEN** the server is running
- **WHEN** it receives `SIGTERM`
- **THEN** the process exits with status 0
