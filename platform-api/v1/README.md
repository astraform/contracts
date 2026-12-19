# Astraform Platform API Contract

Canonical partner-facing APIs for configuring customer agents, discovering domain
and MCP capabilities, launching simulations, and retrieving their results and
evidence. The same document includes experiment registry and Scenario Lab APIs;
individual deployments determine which routes their gateway exposes.

- Entry point: `openapi/platform/experiment/experiments.yaml`.
- Shared request/response schemas: `openapi/core/common.yaml`.
- Evaluation APIs: `openapi/platform/experiment/evaluation.yaml`.
- Tool and MCP server management APIs: `openapi/core/mcp-management.yaml`.
- Governed connection registry APIs:
  `openapi/platform/experiment/domain-connections.yaml`, referenced by the
  Experiment entry point in 1.2.3.

Supporting SDKs generate the Experiment entry point and evaluation APIs;
including other public API documents does not expand their operation surface.

The `platform-api.zip` archive contains a top-level `platform-api/` directory.
Read its `VERSION` file to identify the shared release. Both bundles ship
together. Verify the ZIP against the matching SHA-256 file on the
[contract release page](https://github.com/astraform/contracts/releases).

Partner applications and authorized operators call these Astraform-hosted APIs.
Astraform calls partner-hosted providers through the separate `remote-domain.v1`
protocol. When generating a client, keep the entry point and its relative schema
references together.

Check which contract version your SDK supports. When building from source,
verify the published archive against the SHA-256 checksum for the selected
tag. Use a local ZIP only for development.

## Optional journey evaluation

Contracts 1.3.0 adds Journey Evaluations to the Experiment entry point.
Use a Platform deployment and SDK that support these operations. Omit
`evaluationBinding` to launch without these checks. A null or partial
binding is invalid.

1. With permission to use the installed profile and each source, call
   `GET /api/journey-evaluations/{bindingRef}`. Compare the whole response with
   the approved scenario, profile, digest and binding reference before creating
   any customer records.
2. Supply that exact object in `evaluationBinding` on `POST /api/agent-journeys`.
   Keep the same request ID and complete launch body when retrying. The launch
   response confirms acceptance and retains its existing v2 shape. Use the
   returned lowercase UUID as `runId` in every evaluation path and observation.
3. Where a mapping requires a partner record, use a separate authorised reader
   to submit an `observation.v1` to `POST /api/agent-journeys/{runId}/observations`.
   Link it to the original event, receipt, subject and entity. Send only mapped
   fields from that record. The UTF-8 JSON body can be at most 16 KiB.
   A retry must preserve its ID, timestamp and content.
   Send `coverage.revision` as a positive decimal string of up to 18 digits
   without leading zeros. For a correction, choose a new `observationId`, set
   `supersedes` to the previous ID and increase the revision, e.g. `"9"` to `"10"`.
4. Read `GET /api/agent-journeys/{runId}/evaluation`. Check `state` before
   reading findings. A bound run requires read access to the profile and its
   sources. An unbound run returns only its run ID and `not_configured`.
   When the state is `ready`, check each finding's `coverage`. Only
   `assessed` findings carry a `pass` or `fail` verdict. If
   `comparison.state` is `available`, use `expected`, `relation` and `actual`
   to explain the result. Amounts in minor units and times in milliseconds
   are decimal strings.
5. An authorised operator can request reassessment of the original binding with
   `POST /api/agent-journeys/{runId}/reassess` and a fresh UUID `requestId`.
   Keep the UTF-8 JSON body within 1 KiB. Replay that same request ID if
   the response is lost. Reassessment uses the original binding and saved
   evidence without running the simulation again.

Both write operations return `202` on acceptance. Read the saved
assessment separately to see the result.

Use an operator bearer token for each privileged operation. Keep it outside
customer instructions, business records, profiles and saved request bodies.
Evaluation errors return `code` and `message`. Check the request for
`EVALUATION_INVALID` (400), permissions for `EVALUATION_DENIED` (403), and the
previous record for `EVALUATION_CONFLICT` (409). For `EVALUATION_LIMIT` (413),
check request size and applicable limits before retrying.

## Experiment admission errors (1.2.4)

Published contract 1.2.4 defines `ExperimentIngressError` with required string
fields `code` and `message`, and no additional properties. It documents
admission failures for write APIs under `/api/experiments`,
`/api/experiment-runs`, `/api/simulation-runs`, `/api/evaluations` and
`/api/calibration-observations`, including descendant routes:

| HTTP status | Code | Client action |
| --- | --- | --- |
| `400` | `INVALID_EXPERIMENT_REQUEST` | Correct malformed JSON. Other business-validation errors retain their existing shapes. |
| `413` | `EXPERIMENT_PAYLOAD_TOO_LARGE` | Reduce request bytes, JSON complexity, batch count or record size. |
| `415` | `EXPERIMENT_CONTENT_ENCODING_UNSUPPORTED` | Send uncompressed JSON with no content coding or `identity`. |

Branch on the status and code; messages describe the breached limit. Actual
request bytes are bounded even without a declared length or with chunked
transfer encoding. The default request limit is 16 MiB, with maximum JSON depth
64 and 100,000 tokens. Evidence batches default to 1,000 raw records; each
serialized UTF-8 record defaults to 1 MiB. The configured record limit cannot
exceed the request limit.

Operators can configure `EXPERIMENT_INGRESS_MAX_REQUEST_BYTES` from 1 to
67,108,864 bytes, `EXPERIMENT_INGRESS_MAX_BATCH_RECORDS` from 1 to 10,000 records,
and `EXPERIMENT_INGRESS_MAX_RECORD_BYTES` from 1 to 16,777,216 bytes. The schemas'
`maxItems: 10000` is the maximum configurable batch count; a deployment's lower
configured count still applies. Split larger submissions into admitted batches.
An admission rejection leaves the entire batch unwritten. Other failures can
leave partial results. Check the existing records before retrying.

These definitions require a platform release containing the admission controls;
publishing the contract or setting variables does not upgrade an older image.
Regenerate supporting native SDK clients from the new published tag and checksum
to obtain its error models. Existing installed clients and immutable earlier
archives are unchanged. When combining the Experiment and evaluation APIs,
use one model for the identical `ExperimentIngressError` definitions.

## Typed completion updates

Published contract 1.2.1 includes optional `runId`, `operationId`, `inputDigest`
and `providerRevision` string fields on `SimulationRunUpdateRequest`. They
preserve lifecycle completion correlation through native SDK clients and remain
optional for ordinary status/metadata updates. The endpoint path selects the run;
these fields do not create a new execution or publication authority.

Use a client generated from contract 1.2.1 or newer. It must preserve configured
correlation fields before sending an update; do not inject serialized JSON or
bypass the SDK. Keep pending same-operation notifications when recovering an
uncertain completion request.

## Strict customer completion

`AgentJourneyGoalCompletionPolicy.requireCustomerFinish` is an optional non-null
Boolean with no wire default. Omission or false preserves receipt-qualified
stopping; true requires accepted customer FINISH plus matching receipt evidence.
Explicit null, strings and numbers are invalid and must not be omitted or coerced
by SDK binding. Existing safety limits and retained-participation semantics remain.
This field is included in published contract 1.2.1. Use a client generated from
contract 1.2.1 or newer that preserves omitted, false and true values.

<a id="authoritative-request-metadata-122-candidate"></a>

## Authoritative request metadata

Published contract 1.2.2 adds optional `completionPolicy.requestFactBindingMode` with
`VALIDATE` and `RESOLVE_TRUSTED`. Omission preserves existing equality validation;
there is no wire default, and null or an unknown value is invalid. Existing
accepted runs keep their frozen behavior. This field must survive native SDK
serialization before a launcher performs any writes. Use a supporting platform
and a native SDK generated from contract 1.2.2 or newer; changing an archive pin
alone does not update an installed client. Do not bypass the SDK with raw
platform HTTP or serialized JSON injection.

With `RESOLVE_TRUSTED`, configured bound fields are platform-owned request
metadata, separate from the model's decision, instruction and unbound facts.
The platform resolves every binding from admitted authoritative observations,
ignores duplicate model values at those exact targets and retains the original
proposal. Retries use the same validated request.
Missing/null sources, reserved or overlapping target paths, incompatible
containers and request limits fail closed. No partner reply is repaired, and
this mode does not select a business action or prescribe a customer question.
Resolution can change what a partner receives and consequently its response;
it does not guarantee identical model decisions.

<a id="governed-connection-registry-123-prepared"></a>

## Governed connection registry (1.2.3)

Published contract 1.2.3 adds the
[Domain Connection Registry API](openapi/platform/experiment/domain-connections.yaml)
for owner-scoped immutable `A2A`, `NATIVE_DOMAIN` and `CUSTOMER_MCP` revisions.
It requires a matching platform implementation and Java/Python SDKs containing
`DomainConnectionsApi` and registered-selection launch models. Published contract
1.2.2, Java SDK 0.4.4 and Python SDK 0.3.4 do not contain these operations.
Choose an SDK generated from both contract bundles at 1.2.3 or newer.
Verify that it includes these operations before installation. Use native
clients and request models in applications and samples.

### Configure authority before registration

This is trusted deployment-operator access. Operator bearer tokens map to
server-configured owner scopes, independent operation permissions, permitted
origins and credential references. Clients cannot choose an owner in a request
or header. Dashboard roles do not supply this authority; department self-service
identity and enterprise RBAC are not provided by this contract.

Enable the registry in Experiment Service (`domain.connections.enabled`)
and Runtime (`simulation.event.runtime.connections.enabled`). Configure operator
tokens and grants in Experiment Service. Configure approved origins and
credential references in Runtime and ensure it can resolve registered
connections. Enable A2A transport for A2A execution.

Keep the management origin private and use HTTPS for operator traffic.
Use separate credentials for operators, providers and service authentication.
For A2A, supply an authorized `credentialRef` in place of the secret.
Other connection kinds do not accept credential references.

Hot registration is bounded by preapproved deployment policy. Both the operator
and Runtime must permit the destination's exact scheme, host and effective port.
Adding an unapproved origin, secret reference, model or embedding binding still
requires deployment configuration. Endpoints cannot contain URL credentials,
queries or fragments; native-domain endpoints contain only an origin. Execution
grants must explicitly permit the connection keys and Catalog agent IDs used by
the launcher. Registration and discovery grant no customer tools or backend access.

### Register and activate an exact revision

Use the generated `DomainConnectionsApi` operations with the appropriate operator
bearer credential. Supply a caller-owned UUID `requestId` and nonnegative
`expectedVersion` for every mutation: zero for a new connection, otherwise the
latest returned `stateVersion`. Save the response before the next operation.

| Operation | Required permission | Effect |
| --- | --- | --- |
| List/read | `READ` | Inspect owner-scoped connections and retained revisions. |
| Register | `REGISTER` | Store immutable deployment-permitted material without contacting the provider. |
| Probe | `PROBE` | Discover an A2A Agent Card, native manifest or MCP tools; no business execution or model inference. |
| Approve | `APPROVE` | Approve the current successful probe using its exact `expectedProbeDigest`. |
| Activate | `ACTIVATE` | Select the approved revision for future `REGISTERED` launches. |
| Capabilities | `EXECUTE` | Inspect the active approved revision permitted to the launcher. |
| Retire | `RETIRE` | Prevent new selection while retaining the revision for accepted runs. |
| Revoke | `REVOKE` | Prevent new selection and subsequent governed dispatch using the revision. |

Changed material requires a new `bindingRevision`; a connection's kind is
immutable. A changed probe invalidates approval. Retirement and revocation clear
approval and any active pointer; those revisions cannot be probed, approved or
reactivated. Historical records remain available, with no hard-delete operation.
If a mutation response is uncertain, retry with the same request ID and identical
body, including `expectedVersion`; completed requests replay the saved result.
For a genuine version conflict, read the latest state before deciding on a new
operation. Follow returned keyset cursors when listing further pages.

### Launch and recover with frozen revisions

Set `AgentJourneyLaunchRequest.connectionSelection` to `REGISTERED` and supply a
configured launcher bearer with `EXECUTE` permission. Use the existing selectors:
`partnerTargetAgentKey` for A2A, `domain.bindingKey` for native-domain work and
`toolContexts[].bindingKey` for customer MCP. The server derives ownership and
exact revision pins; do not submit endpoints, credentials, owner fields or pins.
Explicit null and unknown selection modes are invalid; omission retains existing
startup-configured binding selection.

Admission selects approved active revisions and checks matching published Catalog
tool/schema grants. A concurrent lifecycle or activation change causes a conflict
rather than silently changing selection. Accepted runs freeze the exact revisions,
including across restart; activating another revision affects new launches.
Retry an uncertain launch with the same request ID and identical body under the
same configured launcher identity. Replay retains the saved selection and still
requires current authentication and Catalog execution authority. A 202 response
confirms durable acceptance, not successful provider preparation or goal completion.

Retired revisions remain usable by accepted runs under current execution policy.
Revocation blocks subsequent governed provider requests, but cannot cancel an
already authorized in-flight request or establish its remote outcome. Preserve
durable intents and receipts for reconciliation; consuming a committed A2A receipt
during recovery does not resend the operation. Runtime rechecks current authority
before outbound requests and fails closed when exact-revision resolution is
unavailable; it does not fall back to a startup binding with the same key.

Registry controls apply to `REGISTERED` runs. Startup-selected runs retain their
original path; stopping all access to a destination also requires deployment
network and credential controls. Contract publication alone neither enables this
registry in a deployment nor updates installed SDKs.
