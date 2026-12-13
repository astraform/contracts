# Domain provider contract (`remote-domain.v1`)

Astraform calls these HTTP/JSON endpoints on your domain service. Use the
Java or Python provider SDK to implement the [provider lifecycle](docs/remote-domain-protocol-v1.md).
For applications that call Astraform, use the separate `platform-api.zip` bundle.

## What Partners Receive

- `openapi/remote-domain.yaml`: HTTP/JSON API contract.
- `schemas/remote-domain.schema.json`: JSON Schema bundle for lifecycle payload validation.
- `schemas/*.v1.schema.json`: language-neutral schema source for reusable
  provider documents such as scorecards, Wind Tunnel metadata, cohort
  bundles, population catalogs, and evidence exports.
- `docs/remote-domain-protocol-v1.md`: rendered protocol guide and ownership boundary.
- `docs/opportunity-worker-conformance-profile.md`: optional out-of-band worker
  classification and replay guarantees; it does not extend the v1 wire schema.
- `docs/scenario-lab-finalization-v2-profile.md`: optional out-of-band Scenario
  Lab finalization receipt, artifact-integrity, and retry guarantees. New
  event-driven launches require this profile; pinned legacy recovery remains v1.
- `samples/`: canonical request and response payloads for every lifecycle operation.
- `profiles/opportunity-worker/samples/`: worker-profile replay, report, and signed DSSE/in-toto examples.
- `profiles/opportunity-worker/schemas/`: out-of-band profile, report, and attestation schemas.
- `profiles/scenario-lab-finalization-v2/`: language-neutral profile, receipt,
  and adversarial conformance vectors for crash-safe finalization.
- `manifest.json`: bundle metadata, source provenance, and release artifact name.

## Captured result display

Providers can annotate recorded A2A and MCP structured results with optional,
bounded labels and formats. See [Captured result presentation v1](docs/result-presentation-v1.md)
and its reusable JSON Schema. Annotations travel with the original receipt;
they do not introduce executable UI or alter business values.

## Generate provider models

Use the bundled schemas to generate compatible request and response models.
Implement your business rules in the provider.

- Java: use `openapi-generator-maven-plugin` for OpenAPI model generation.
- Python: use `datamodel-code-generator` to generate Pydantic v2 models from
  OpenAPI/JSON Schema.

## Policy Wind Tunnel Scorecard Roles

`capabilities.domainOutcomeScorecardRoles` is optional for compatibility with
existing `remote-domain.v1` providers. When it is absent, the pack declares no
scorecard with authority to originate a positive business verdict.

When present, it uses
`schemas/domain-outcome-scorecard-roles.v1.schema.json`. Its role declarations
must cover the complete `outcomeScorecards` catalog exactly once:

- `BUSINESS_OUTCOME` scorecards may originate a recognized positive business
  recommendation when all proof gates pass.
- `PROOF_GATE` scorecards are downgrade/block-only and cannot originate a
  positive business recommendation.
- A proof-only catalog is valid, but it has no positive business authority.
- Scorecard IDs are exact, untrimmed identifiers. Duplicate IDs, missing or
  extra role declarations, and conflicting role assignments are invalid.
- `outcomeScorecard`, when supplied as the primary scorecard pointer, must be
  exactly JSON-equivalent to one member of the plural catalog. A
  singular-only catalog is invalid.

## Build from source

Run this command from the root of the [contracts repository](https://github.com/astraform/contracts).

```sh
scripts/package-contract.sh
```

The script writes `build/remote-domain-contract/remote-domain.v1/` and
`build/remote-domain-contract/remote-domain.v1.zip`.

## Versioning Rules

- `remote-domain.v1` is the protocol identifier and compatibility boundary.
- Read this bundle's `VERSION` file for the version shared with the platform
  API bundle. The manifest and OpenAPI `info.version` carry the same value.
  Verify `remote-domain.v1.zip` against its SHA-256 file on the
  [contract release page](https://github.com/astraform/contracts/releases).
  The protocol and SDKs have independent versions.
- Breaking protocol changes require `remote-domain.v2`.
- Additive optional fields may stay in `remote-domain.v1` when old clients can ignore them safely.

Published 1.2.4 documents bounded Experiment JSON and evidence admission in the
platform bundle. It adds no provider lifecycle routes or payload changes; the
provider protocol and native profile identifiers stay unchanged. A supporting
platform release and new published consumer pins are required to use the new
admission error contract. Local packaging does not update installed clients.

Published 1.2.3 introduced governed connection registration and opt-in `REGISTERED`
launch selection in the platform bundle; provider lifecycle routes and protocol
identifiers are unchanged. Using the registry requires a matching platform,
generated SDKs and configured deployment-operator permissions. Registration does
not activate a provider or grant customer tools. See the platform bundle's
`README.md` for preapproved destinations, exact revision selection, retirement
and revocation.

## Choose a native simulation profile

- [Native pure state transformation profile](profiles/native-state-transform/README.md):
  introduced in bundle 1.1.0 for opt-in preparation, bounded domain windows and
  authoritative timing over existing opaque-state operations. Domain rules remain
  in the provider; the host persists the complete business checkpoint supplied to
  each operation.

- [Native reference-state profile](profiles/native-reference-state/README.md):
  introduced in bundle 1.1.0 for opt-in provider-owned database evolution,
  reference-only checkpoints and transactional operation replay. Use this profile
  when authoritative business state lives in the partner's backend.
