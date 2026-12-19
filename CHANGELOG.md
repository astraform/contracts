# Changelog

New [release notes](docs/releases/) group changes under the applicable [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) headings in this order — **Added**, **Changed**, **Deprecated**, **Removed**, **Fixed** and **Security**. When relevant, **Compatibility** and **Upgrade instructions** follow.

Since 1.2.0, the provider and platform API bundles ship together under one contract version. The wire protocol, native profiles, platform application and SDKs have separate versions. Pin your dependencies to a published contract release.

## [1.3.0](docs/releases/v1.3.0.md)

### Added

- Optional `evaluationBinding` on Agent Journey launches to select an
  installed evaluation profile and keep that selection across retries.
- [Journey Evaluations](platform-api/v1/README.md#optional-journey-evaluation)
  operations to retrieve a binding, submit a source observation, read saved
  findings and request reassessment. Findings include evidence coverage and,
  when available, expected and actual values.

### Changed

- The provider API descriptions and schema titles now use “domain provider”.
  Archive names, schema IDs and operation IDs stay the same.

### Compatibility

Existing launches can omit the binding. Journey Evaluations require a
supporting Platform deployment and client. Provider operations and the
`remote-domain.v1` protocol are unchanged.

## [1.2.6](docs/releases/v1.2.6.md)

- Corrected the version and download guidance in both bundled READMEs. The
  guides now point to [`astraform/contracts`](https://github.com/astraform/contracts/releases)
  and explain how to verify each archive.
- Use `scripts/package-contract.sh` to build either bundle from source. Update
  build scripts that call the former packaging command.
- API shapes, operations, limits and the `remote-domain.v1` protocol are
  unchanged from 1.2.5. Each 1.2.6 archive has a new SHA-256 checksum.

## [1.2.5](docs/releases/v1.2.5.md) — Published

- Clarified platform API descriptions without changing the wire format.
- Contract archives include only the files matched by `partnerContents` in each
  manifest. Both bundles keep their existing archive names and root directories.
- See [release notes by version](docs/releases/) for upgrade instructions.

## [1.2.4](docs/releases/v1.2.4.md)

### Added

- `ExperimentIngressError` in the Experiment and evaluation API definitions,
  with required `code` and `message` strings and no additional properties.
  Write operations document `400` for malformed JSON, `413` for exceeded
  admission limits and `415` for unsupported request content coding. Other
  business-validation errors retain their existing shapes.
- Experiment requests have byte, JSON depth and token limits. Admission
  checks cover the complete evidence batch before any records are written.
  Agent, event and checkpoint batch schemas declare
  `maxItems: 10000`; deployments may enforce lower configured limits.

### Compatibility and upgrade

- A supporting platform release enforces these controls. Requests exceeding the
  deployment's byte, structure, batch or record limits are rejected; split large
  submissions into admitted batches and send uncompressed JSON. Admission
  rejection writes no part of the rejected batch. Other failures may leave
  partial results.
- Verify each ZIP against its own SHA-256 checksum and regenerate clients
  that need the new error models. Installed SDKs are unchanged.
- Provider routes and payloads, `remote-domain.v1`, native profile identifiers,
  operation IDs and archive roots are unchanged. Published 1.2.3 and earlier
  assets remain immutable.

## [1.2.3](docs/releases/v1.2.3.md) — Published

Published as [`v1.2.3`](https://github.com/astraform/contracts/releases/tag/v1.2.3)
with both contract ZIP assets and their SHA-256 checksums.

### Added

- Owner-scoped domain connection registry operations for immutable A2A,
  native-domain and customer MCP revisions, bounded listings, capability probes,
  approval, activation, retirement and revocation. Mutations retain request replay
  identity and use expected versions for concurrency control.
- Deployment-operator bearer authorization with separate lifecycle permissions.
  The server derives registry ownership; permitted origins and credential
  references remain deployment policy and credentials stay out of registration.
- `getDomainConnectionCapabilities` for approved active revisions, returning the
  connection head, exact revision and sanitized capability metadata through
  generated native clients.
- Optional non-null `AgentJourneyLaunchRequest.connectionSelection: REGISTERED`
  without a wire default, conditional `EXECUTE` authorization and typed launch
  `401`/`403` responses. Registered launches select permitted active approved
  revisions and retain exact accepted identities. Existing Catalog tool grants
  must match selected binding/provider/descriptor identities.

### Compatibility

- Omitting registered selection preserves startup bindings and launch identity.
  Accepted runs retain their revisions after activation changes; replay retains
  run identity and selection while operational status may advance. A supporting
  platform can consume new approved bindings without restarting Runtime.
- Retirement blocks new selection while permitting accepted work; revocation
  blocks subsequent governed dispatch. In-flight effects can remain uncertain.
  Committed A2A receipts preserve recovery identity without another send, including
  when authority is denied or unavailable. Startup-selected bindings remain a
  separate deployment path.
- This surface requires a supporting platform and regenerated SDK. It does not
  provide department identity, enterprise isolation, arbitrary hot destination or
  secret changes, or model/embedding hot swapping. Existing provider protocol and
  profile identifiers, discovery signatures and historical assets remain unchanged.

## [1.2.2](docs/releases/v1.2.2.md) — Published 2026-10-18

Published as [`v1.2.2`](https://github.com/astraform/contracts/releases/tag/v1.2.2)
with both contract ZIP assets and their SHA-256 checksums.

### Added

- Explicit optional launch `domainId`, frozen with the run identity, and
  cross-domain run discovery with name/ID, domain/classification, status and
  creation-time filters, opaque cursor pagination and optional exact totals.
- Paginated deployment-configured customer MCP binding discovery, domain
  eligibility allowlists and frozen domain identity on restricted tool grants.
  Inventory reads do not contact MCP endpoints or expose URLs/credentials.
- `domain_assessment.v1` and typed suite/scenario schemas for domain-owned
  assessments, including evaluator/rubric/configuration and decoded-evidence
  identity, native results, references and arbitrary metrics.
- `evaluation.v2` report states including `NOT_ASSESSED` and `ERROR`, nullable
  scores, coverage counts and explicit comparison status/reasons. Compatible
  qualitative results need no numeric score; missing or incompatible metrics
  retain explanations without fabricated deltas. Historical v1 report fields
  and legacy dimension definitions remain available.
- Optional `astraform.result-presentation.v1` annotations for captured A2A/MCP
  results, with bounded same-result labels/pointers, text/currency/date formats,
  a provider guide and banking/marketing examples. Presentation preserves source
  values and has no execution, permission or outcome authority.
- Opt-in `completionPolicy.requestFactBindingMode: RESOLVE_TRUSTED` for
  authoritative outgoing metadata, preserving original model proposals,
  customer-selected actions and unbound facts while freezing validated resolved
  requests for transport and retries. Omission/`VALIDATE` retains prior behavior;
  explicit null is invalid and no wire default is introduced.

### Changed and compatibility

- Omitting `experimentId` when listing runs now selects all experiments. Supply
  an explicit experiment ID to retain the former scope. Cursor continuation
  retains a creation-time boundary; updates to existing runs remain live.
- New assessment states and nullable scores/deltas require supporting readers.
  The six evaluation routes already existed; their payloads are extended.
  Evidence digests identify decoded canonical JSON rather than original bytes;
  encode exact values beyond binary64 precision as strings.
- Domain classification/MCP eligibility does not establish organizational or
  tenant authorization. Submitted assessments do not establish authenticated
  evaluator provenance or immutable native evidence. New annotations can appear
  in model-visible replies and do not guarantee identical later decisions.
- Provider protocol and profile identifiers, archive roots and earlier downloads
  remain unchanged. Regenerate clients from the contract version you select.

## [1.2.1](docs/releases/v1.2.1.md) — Published 2026-10-14

Published as [`v1.2.1`](https://github.com/astraform/contracts/releases/tag/v1.2.1)
with both contract ZIP assets and their SHA-256 checksums.

- Packages the existing optional non-null `requireCustomerFinish` Boolean without
  a wire default; omission/false retain legacy completion and true requires
  customer FINISH plus configured receipt evidence. Null/non-Boolean values are
  invalid and must not be silently omitted or coerced by generated SDKs.
- Includes the existing four optional non-null completion-update correlation
  strings, preserving operation and evidence identity through native clients.
- Both archives retain their protocol and profile identifiers.

## [1.2.0](docs/releases/v1.2.0.md) — Published 2026-10-06

Published as [`v1.2.0`](https://github.com/astraform/contracts/releases/tag/v1.2.0)
with both contract ZIP assets and their SHA-256 checksums.

- Adds the canonical public platform API bundle alongside the provider contract,
  including Experiment/Simulation, evaluation and MCP management APIs with shared
  public schemas in `openapi/core/common.yaml`.
- Preserves existing operation IDs and payload validation.
- Both bundles report the same version in `VERSION`, `manifest.json` and
  OpenAPI `info.version`.
- Replaces separate bundle release tracks with one `v1.2.0` release containing
  both existing ZIP assets and their checksums. Historical provider tags and
  artifacts are unchanged.

## [Remote Domain 1.1.0](docs/releases/v1.1.0.md) — Published

This provider-only release retains the tag `remote-domain-v1.1.0`.

### Added

- Optional `capabilities.nativeSimulation` with two profiles: pure opaque-state
  transformation and partner-owned transactional reference state.
- Native profile schemas and documentation for preparation, bounded logical-time
  work windows, accepted state versions, observations and next-work boundaries.
- Read-only customer tool descriptors with output schema, revision, effect class
  and scope, plus their request and unchanged-checkpoint response requirements.
- Reference-state requirements for attaching prepopulated customer records,
  replayable transactional receipts and causally guarded customer/partner reads.
- OpenAPI profile discrimination for generated models and packaging metadata for
  both native profiles.

### Changed

- Bundle metadata and OpenAPI `info.version` are aligned to 1.1.0. Protocol and
  native profile identifiers remain unchanged.

### Compatibility and status

Native profiles are opt-in. Existing payloads that omit the new capabilities
retain their existing semantics. Native-enabled manifests require updated SDKs
and validators; older closed manifest schemas can reject the new fields.
The new OpenAPI tool descriptor closes extra properties to match the existing
JSON Schema restriction.

Published as `remote-domain-v1.1.0`, preserving the existing 1.0.4 release.
See [the published 1.1.0 release notes](https://github.com/astraform/contracts/releases/tag/remote-domain-v1.1.0)
for scope and upgrade instructions.

## [1.0.4](docs/releases/v1.0.4.md) — 2026-07-24

Published baseline preceding 1.1.0. Earlier releases retain
their original GitHub release history.

- [Published 1.0.4 release](https://github.com/astraform/contracts/releases/tag/remote-domain-v1.0.4)
- Earlier provider releases include [1.0.3](docs/releases/v1.0.3.md),
  [1.0.2](docs/releases/v1.0.2.md), [1.0.1](docs/releases/v1.0.1.md)
  and [1.0.0](docs/releases/v1.0.0.md).
