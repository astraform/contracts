<a id="remote-domain-protocol-v1"></a>

# Domain provider protocol (`remote-domain.v1`)

This guide defines the versioned HTTP/JSON boundary through which Astraform calls
partner-owned domain services. Banking and Marketing Ops reference providers are
available in [Astraform Samples](https://github.com/astraform/samples).

A domain provider owns business behavior and its inspection projections in a
separate service. It may run on the same machine as Astraform or another host.
Cloud deployment is optional. The protocol identifier, routes, media
types and schema IDs retain their existing `remote-domain.v1` names.

See the [domain provider guide](https://astraform.ai/docs/domain-provider/)
for help connecting your service to Astraform.

## V1 Scope

A v1 provider is a synchronous HTTP/JSON service. Register it with the host
before use. The host calls the provider to validate inputs, update domain
state and obtain domain-specific projections.

## Host Ownership Boundaries

The host controls logical time, replay, registration, lifecycle events and
scheduling. It stores the canonical runtime state, manages memory scope and
operator visibility, and decides which MCP tools and A2A agents are allowed.
The provider implements business rules for the requests it receives.

## Domain provider responsibilities

A provider can supply the following features.

- persona validation and normalization
- runtime identity suggestion
- opaque domain-state initialization
- opaque domain-state evolution during host-driven work cycles
- domain-specific status projection
- domain-specific inspection projection
- domain-specific schedule shaping expressed through generic host contracts
- creator-only UI metadata through `uiProfile`

Use the supplied state and operation fields. Providers cannot access host
storage directly, control retry order or deadlines, or invoke MCP or A2A
through this protocol.

## Creator UI Metadata

`remote-domain.v1` allows a domain provider to publish optional `uiProfile`
metadata in its manifest.

The dashboard renders setup fields for supported profile kinds and writes
the values into `domainConfig`. Providers supply metadata only. The dashboard
does not load executable code from a provider.

## Manifest Capabilities

The host uses manifest capabilities to determine which inputs and operations
are available for the domain.

- Set `supportsInitialAccounts` only if `prepare` accepts the platform's
  `initialAccounts` persona shape.
- Set `supportsScheduledWork` only if you publish supported `scheduledWorkKinds`.
- Set `supportsDomainSystemWorkWindow` only if your service can evaluate and
  execute institution-side work over a simulated time window. List the
  supported kinds in `domainSystemWorkKinds`.
- `supportsControlActions` and `controlActions` describe the operator actions
  the provider accepts through `control-action`.
- The host sends calls to declared `tools` through `execute-work` as `TOOL_CALL`
  work items. The optional [opportunity-worker profile](./opportunity-worker-conformance-profile.md)
  requires separate tool effect classification outside the manifest. For
  native read-only tools, follow the [native tool descriptor requirements](../profiles/native-state-transform/README.md).

Advertise only capabilities your service can handle.

## Protocol Versioning

Use `remote-domain.v1` as the protocol identifier.

Breaking changes require a new major protocol identifier such as
`remote-domain.v2`.

An optional field is compatible with `remote-domain.v1` under these conditions.

- existing required fields remain unchanged
- existing field semantics do not change
- old clients can safely ignore the new fields

The recommended media type is `application/vnd.astraform.remote-domain.v1+json`.
The body must still carry `protocolVersion` explicitly.

## Lifecycle

The host fetches the [manifest](../samples/manifest.response.json) to discover
capabilities and endpoints. Its `operations` object requires `prepare`,
`executeWork`, `status` and `inspection`. It can also advertise
`domainSystemWorkWindow`, `controlAction` and `shutdown`. See the
[OpenAPI definition](../openapi/remote-domain.yaml) for the HTTP paths and
the [JSON schemas](../schemas/remote-domain.schema.json) for payload validation.

| Operation | Purpose | Returns `nextState` |
| --- | --- | --- |
| `prepare` | Validate persona input and return initial state | Yes |
| `execute-work` | Apply work supplied through `payload.turnContext` | Yes |
| `domain-system-work-window` | Evaluate or apply institution-side work in a simulated time window | Yes |
| `control-action` | Apply an authorized operator action to the specified target | Yes |
| `status` | Return a status summary | No |
| `inspection` | Return detailed inspection information | No |
| `shutdown` | Acknowledge an advisory shutdown notification | No |

If the manifest sets
`supportsDomainSystemWorkWindow=true`, the operation descriptor must be present
and the service must accept the request shape published in the contract samples.
If a domain does not own institution-side time progression, keep the flag false.

### Customer decision triggers

In a `domain-system-work-window` response, `result.domainSystemWork.decisionTriggers`
contains sanitized domain facts that may create customer decision opportunities. A
trigger is never a prompt, model response, or chain-of-thought container. The
field names `prompt`, `systemPrompt`, `rawProviderText`, and `chainOfThought`
are prohibited recursively through every nested object and array.

Use `CRITICAL`, `HIGH`, `NORMAL` or `LOW` for the optional `schedulingPriority`
field. Invalid values, including aliases, cause the trigger to be rejected for
reconciliation. The required `priority` string remains a deprecated
compatibility hint. Legacy `URGENT` normalizes to `CRITICAL`. Other known values
retain their meaning, and every unknown value maps to `NORMAL`. Put any
domain-specific severity in the fact payload.

The platform applies these admission limits without changing the
`remote-domain.v1` JSON schema.

| Item | Limit |
| --- | --- |
| Triggers per work window | 1,000 |
| Identifiers | 255 Unicode code points |
| Reason text | 1,024 code points |
| Evidence references | 64 references of up to 512 code points each |
| Scheduled times | `0001-01-01T00:00:00Z` through `9999-12-31T23:59:59.999Z` |
| Payload | Non-empty, at most 64 KiB of encoded JSON, 12 levels and 4,096 nodes |
| Objects and arrays | 256 entries each |
| Property names and strings | 255 code points per property name and 4,096 per string |

All text must be a valid Unicode scalar sequence. U+0000 and unpaired UTF-16
surrogates are rejected. Numeric payload values must survive RFC 8785/ECMAScript
binary64 canonicalization exactly, remain finite and
non-underflowing, and must not become integers outside
`-9007199254740991..9007199254740991`. Domain facts requiring greater decimal
precision use a declared canonical string encoding, such as
`canonical_decimal_string.v1`, rather than a JSON number.
Provider responses must contain exactly one JSON value and unique property
names at every object level. Duplicate properties and trailing JSON values are
rejected before contract or admission validation.
The host records wire-valid triggers that exceed these limits for reconciliation.
It rejects an invalid entry independently without rolling back valid entries.

## Request Envelope

After manifest discovery, the host sends a request envelope for each operation.
This example shows the mutating `execute-work` envelope.

```json
{
  "protocolVersion": "remote-domain.v1",
  "requestId": "1e2c2d27-8a25-4f74-b9ea-9c2f7d5bf8d1",
  "operation": "execute-work",
  "idempotencyKey": "agent-42:execute-work:request:22222222-2222-4222-8222-222222222222",
  "sentAtEpochMs": 1776175200000,
  "deadlineEpochMs": 1776175204000,
  "host": {
    "service": "agent-runtime",
    "instanceId": "agent-runtime-7f9c5",
    "platformVersion": "0.1.1"
  },
  "domain": {
    "domainId": "marketing-ops"
  },
  "agent": {
    "agentId": "agent-42",
    "conversationId": "conv-42",
    "runtimeIdentity": "campaign-approver-42",
    "personaName": "Campaign Approver",
    "agentType": "Operator",
    "traits": [
      "risk-aware",
      "approval-gated"
    ],
    "interactionMode": "HYBRID"
  },
  "replay": {
    "seed": 20260414,
    "simulationStartEpochMs": 1776171600000,
    "playback": {
      "rate": 60,
      "paused": false
    },
    "deterministic": {
      "enabled": true,
      "resetStateOnClockRewind": true,
      "strictClock": true
    },
    "contractVersion": 7,
    "updatedAtEpochMs": 1776175199000
  },
  "state": {
    "schemaVersion": "marketing-ops.state.v1",
    "data": {
      "pendingApprovals": [
        {
          "approvalId": "apr-100"
        }
      ]
    }
  },
  "payload": {
    "turnContext": {
      "timeWindow": {
        "previousTimeEpochMs": 1776175140000,
        "currentTimeEpochMs": 1776175200000
      },
      "dueWork": [
        {
          "workId": "work-100",
          "workType": "SCHEDULED_ACTION",
          "occurrenceKey": "campaign-review|2026-04-14T14:00:00Z",
          "scheduledForEpochMs": 1776175200000,
          "attemptNumber": 1,
          "description": "Campaign review reminder",
          "payload": {
            "actionType": "REVIEW_CAMPAIGN",
            "campaignId": "cmp-901"
          }
        }
      ]
    }
  }
}
```

## Success Envelope

Mutating operations return `result`, `nextState` and `warnings`. The read-only
`status` and `inspection` responses omit `nextState`. The `shutdown` response
uses `acknowledged`. This example shows a successful `execute-work` response.

```json
{
  "protocolVersion": "remote-domain.v1",
  "requestId": "1e2c2d27-8a25-4f74-b9ea-9c2f7d5bf8d1",
  "operation": "execute-work",
  "result": {
    "runtimeIdentity": "campaign-approver-42",
    "projection": {
      "runtimeMetadata": {
        "queueDepth": 3,
        "approvalState": "REVIEWING"
      },
      "lifecycleSchedule": [
        {
          "description": "Campaign review reminder",
          "type": "SCHEDULED_ACTION",
          "frequency": "DAILY",
          "amount": null
        }
      ],
      "inspectionSchedule": [
        {
          "description": "Campaign review reminder",
          "type": "SCHEDULED_ACTION",
          "nextExecution": "2026-04-15T14:00:00Z",
          "amount": null
        }
      ],
      "statusView": {
        "pendingApprovals": 1,
        "lastDecision": "ESCALATED"
      },
      "inspectionView": {
        "pendingApprovals": [
          {
            "approvalId": "apr-100",
            "campaignId": "cmp-901",
            "state": "ESCALATED"
          }
        ]
      }
    },
    "evidenceEvents": [
      {
        "eventId": "evt-domain-apr-100-escalated",
        "category": "domain",
        "eventType": "approval-escalated",
        "severity": "WARN",
        "outcome": "ESCALATED",
        "payload": {
          "approvalId": "apr-100",
          "reason": "capacity threshold exceeded"
        }
      }
    ]
  },
  "nextState": {
    "schemaVersion": "marketing-ops.state.v1",
    "data": {
      "pendingApprovals": [
        {
          "approvalId": "apr-100",
          "state": "ESCALATED"
        }
      ]
    }
  },
  "warnings": []
}
```

`result.evidenceEvents[]` is optional and additive within `remote-domain.v1`.
The host captures request/response metadata and state checkpoints even when the
domain emits no evidence events. Use `evidenceEvents[]` for provider-owned
activity that the platform cannot observe directly, such as internal policy
checks, private third-party calls, or writes to a domain-owned system.

## Error Envelope

All non-success responses must return JSON with the same top-level structure.

```json
{
  "protocolVersion": "remote-domain.v1",
  "requestId": "1e2c2d27-8a25-4f74-b9ea-9c2f7d5bf8d1",
  "operation": "prepare",
  "error": {
    "code": "UNSUPPORTED_PERSONA_CONFIGURATION",
    "category": "domain_rejected",
    "message": "marketing-ops personas require a campaign approval queue seed",
    "retryable": false,
    "details": {
      "field": "payload.personaConfiguration.approvalQueue"
    }
  }
}
```

## Operation Semantics

### `prepare`

Validate the persona, normalize `payload.personaConfiguration` and return
initial state. You can suggest a runtime identity and initial projections.

- the host sends persona context plus any domain-specific configuration payload
- the domain provider returns the first `nextState`
- the host saves the initial state and runtime record atomically on success
- the host assigns the final identity and publishes lifecycle events

### `execute-work`

Apply the supplied work to the current state and return the next state and
updated projections.

- the host owns scheduling order and due-work selection
- the domain provider must treat `payload.turnContext.dueWork` as the authoritative work set for that call
- the domain provider must not assume it can reorder or reschedule host work by side effect
- the domain provider may propose updated generic schedule projections in the response, but the host remains the scheduler of record

### `domain-system-work-window`

Evaluate or execute the requested work for the supplied time window. See the
[scheduling contract](#scheduling-contract) for request and response fields.

### `control-action`

Validate `payload.actionId`, `payload.target` and `payload.inputs` against the
advertised action. The host reuses `payload.operationId` only for retries of
the same action with the same target and inputs. See the [example request](../samples/control-action.request.json).

### `status`

Return the domain status for display.

- this operation is read-only
- the host decorates the domain fragment with host-owned fields such as `agentId`, `domainId`, replay metadata, and runtime timestamps
- the response should be cheap enough for operator-facing read surfaces

### `inspection`

Return detailed domain information for inspection.

- this operation is read-only
- the host may call this more sparingly than `status`
- the response may be richer than `statusView`, but it must still be bounded and serializable

### `shutdown`

The host may send an advisory notification when a session ends. Acknowledge it
with `acknowledged`. The notification may never arrive, so do not defer state
updates or other required work until shutdown.

## Opaque Domain State

The provider defines the contents of `state.data` and `nextState.data`. The host
stores this JSON without merging or interpreting domain fields. It may record
the size, schema version and checksum.

Use `schemaVersion` to identify your state format. Keep the state within the
advertised `capabilities.maxOpaqueStateBytes`. The v1 target is at most 256 KiB
per agent unless the deployment justifies a larger budget.

## Idempotency

The opt-in [native reference-state profile](../profiles/native-reference-state/README.md)
is the explicit exception to the baseline host-canonical business-state and
optional provider receipt-store rules below. It keeps authoritative business state in the partner
database, returns reference-only checkpoints and requires transactional effects
with durable exact-response replay. Its profile schema also defines guarded
customer reads. Providers must advertise that profile. Never advertise mutable
backend work as `PURE_STATE_TRANSFORM`.

The following rules apply to baseline v1.

- every `prepare`, `execute-work`, `domain-system-work-window` and `control-action` request must carry `idempotencyKey`
- an exact transport retry must reuse the same `idempotencyKey` and request body
- changing any part of the body requires a new `idempotencyKey`
- the domain provider must treat repeated delivery of the same mutating request as safe
- the domain provider must not require its own durable idempotency store for correctness

Opportunity-worker execution adds stronger transport/effect guarantees through
an explicit out-of-band profile. Those guarantees do not change baseline v1
conformance. See
[Opportunity Worker Conformance Profile](./opportunity-worker-conformance-profile.md).

For `execute-work`, a mutating due-work item carries a stable `workId`. The host
keeps that `workId` stable across retries of the same business command, even
when a later worker attempt uses a new request body and transport
`idempotencyKey`. The domain provider must consult the supplied canonical state
and return an idempotent replay result when that `workId` has already been
applied. That replay must not append another business mutation or emit a second
effect-applied evidence event.

A conforming replay includes all three of the following.

- `result.toolResult.idempotentReplay: true`
- one `result.evidenceEvents[]` item with
  `eventType: remote_domain_tool_effect_replayed`, `outcome: NOOP`, and the
  stable `workId`
- `nextState` canonically equal to the replay request's supplied `state`

Distinct commands can occur at the same simulated instant. Use the supplied
command identity to distinguish them.

For baseline v1, compute the response from the request envelope, supplied
opaque state, due work and replay context. The host commits `nextState` only
after a successful response. After a committed update, a retry can receive
the updated state. Use that state to recognize an already applied `workId`.

Each business transition must be atomic inside the response. Validate and stage
all legs before changing `nextState`. A rejected multi-leg command must not
return a partial mutation, and replaying that rejected `workId` must not compound
an earlier partial effect.

Baseline providers may cache responses by idempotency key for efficiency.
Correctness must not depend on the cache.

## Timeout And Deadline Semantics

For the native reference-state profile, a previously committed exact operation
receipt remains retrievable by replaying its original request after the deadline.
The provider checks for that receipt before rejecting a request for expiration
or a version mismatch. An expired request without a matching receipt must not
initiate a new mutation. The native pure-state profile retains its documented
deterministic historical replay rule.

The host sets the request deadline.

- every request carries `deadlineEpochMs`
- the domain provider must stop work once the deadline is no longer satisfiable
- the domain provider must not continue background mutation after the deadline
- the host treats local transport timeout as an unknown outcome and may retry
  that same immutable request with the same body and `idempotencyKey`
- a new worker attempt with a changed body uses a new transport key

The following values are recommended starting budgets for synchronous calls.

- `prepare`: `10s`
- `execute-work`: `5s`
- `status`: `2s`
- `inspection`: `3s`
- `shutdown`: `2s`

Use the deadline supplied with each request. Providers must complete work
synchronously within the available time.

## Error Contract

| Category | Meaning | Typical HTTP status | Retryable |
| --- | --- | --- | --- |
| `invalid_request` | Envelope malformed, required fields missing, bad JSON | `400` | No |
| `unsupported_protocol_version` | Host and remote do not agree on protocol | `400` or `426` | No |
| `domain_rejected` | Persona/config/state rejected by domain semantics | `422` | No |
| `deadline_exceeded` | Remote saw the deadline and could not complete in time | `408` or `504` | Usually yes |
| `transient_failure` | Temporary downstream or capacity problem | `429` or `503` | Yes |
| `internal_error` | Unexpected remote failure | `500` | Usually yes |

- every error must include machine-readable `code`
- every error must explicitly declare `retryable`
- the host must decide retry policy from both HTTP status and the error body
- domain validation failures must not masquerade as transport failures

## Scheduling Contract

The host decides when customer or persona work is due and supplies it in
`payload.turnContext.dueWork` on `execute-work`. A provider can suggest
schedule changes through its projections.

For institution-side rules such as interest accrual, statement close, fees,
SLA expiry or policy refresh, advertise `supportsDomainSystemWorkWindow` and
`domainSystemWorkKinds`. Process the supplied `payload.timeWindow` on
`domain-system-work-window`. Respect the requested `workKinds`, `maxWorkItems`
and `executionMode`. With `EVALUATE_ONLY`, evaluate due work without applying it.

When returning `result.domainSystemWork`, include the window boundaries and
counts of evaluated and executed items. Optional fields include `workResults`,
`stateDeltas`, `checkpointRefs`, `nextDueHints` and `decisionTriggers`. See the
[window request](../samples/domain-system-work-window.request.json) and
[response](../samples/domain-system-work-window.response.json).

## Read Surface Contract

The host supplies public identifiers such as `agentId`, `domainId` and
`runtimeIdentity`, along with replay metadata and lifecycle timestamps.
Use the following fields for provider data.

| Field | Provider use |
| --- | --- |
| `domain.domainId` | Identify the provider in the manifest and requests. |
| `result.runtimeIdentity` | Suggest a runtime identity during preparation. |
| `nextState` | Return the initial or updated opaque state for a mutating request. |
| `result.projection.lifecycleSchedule` | Propose domain schedule entries. |
| `result.projection.inspectionSchedule` | Describe scheduled work for inspection. |
| `result.projection.runtimeMetadata` | Attach domain-specific metadata. |
| `result.projection.statusView` | Provide a concise status summary. |
| `result.projection.inspectionView` | Provide bounded inspection details. |

## Non-Goals For V1

The provider protocol does not support asynchronous callbacks, webhooks,
long-running server jobs or transactions across domain services. The host
controls replay, scheduling and MCP or A2A routing. The optional `uiProfile`
describes setup fields only. Providers cannot supply executable dashboard code.
