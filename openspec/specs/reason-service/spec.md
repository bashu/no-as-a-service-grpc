# reason-service Specification

## Purpose

Provides random rejection reasons to other services through the `naas.v1.NoService` gRPC contract,
so callers get a ready-made polite (or witty) "no".

## Requirements

### Requirement: Random reason on request
The service SHALL expose the unary method `naas.v1.NoService/GetReason`. It takes an empty request
message and SHALL return a response whose `reason` field holds one reason chosen at random from the
bundled list.

#### Scenario: Reason is returned
- **WHEN** a client calls `GetReason`
- **THEN** the call completes with status `OK`
- **AND** the response `reason` is a non-empty string from the bundled list

### Requirement: Bundled reason list
The service SHALL serve reasons from the list shipped with the service, unchanged from the master copy
of the original project, including repeated entries. The list SHALL be loaded before the service starts
accepting calls.

#### Scenario: Reasons come from the bundled list
- **WHEN** the service starts with the bundled list
- **THEN** it accepts calls and every returned reason is an entry of that list
