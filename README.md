# Astraform Public Contracts

Choose the contract that matches your integration. Both archives share a
release tag. The provider protocol and SDKs have their own versions.

| I want to | Archive and guide | Source version |
| --- | --- | --- |
| Call Astraform APIs from an application or manage a deployment | [`platform-api.zip` guide](platform-api/v1/README.md) | `1.3.0` |
| Implement a domain service that Astraform calls | [`remote-domain.v1.zip` guide](remote-domain/v1/README.md) | `1.3.0` |

For partner applications, use the [Astraform SDK for Java](https://central.sonatype.com/artifact/ai.astraform/sdk-java)
or [Astraform SDK for Python](https://pypi.org/project/astraform-sdk/).
Check which operations your installed SDK and deployment support. An API
definition alone does not make an operation available.

<a id="release"></a>

## Download and verify

Choose a published tag on the [releases page](https://github.com/astraform/contracts/releases).
Download the ZIP you need and its matching `.sha256` file from the same tag.
In the download directory, run the command for your archive.

```sh
shasum -a 256 -c platform-api.zip.sha256
shasum -a 256 -c remote-domain.v1.zip.sha256
```

Extract the archive only after the checksum passes. Check that
`platform-api/VERSION` or `remote-domain.v1/VERSION` matches the version in
the tag. For [v1.2.5](https://github.com/astraform/contracts/releases/tag/v1.2.5),
use these identifiers in place of the outdated status in the bundled guides.
Pin the tag, archive name and checksum together for reproducible builds.

## Contract bundles

The provider bundle contains the [`remote-domain.v1` protocol guide](remote-domain/v1/docs/remote-domain-protocol-v1.md),
OpenAPI definition, JSON schemas and sample payloads.

The platform bundle includes the following OpenAPI files. Keep their relative
paths intact when generating clients.

| File | Scope |
| --- | --- |
| `openapi/platform/experiment/experiments.yaml` | Entry point for customer authoring, capability discovery, Agent Journey launches and evaluations, simulation results, experiment registry and Scenario Lab |
| `openapi/core/common.yaml` | Shared payload schemas |
| `openapi/platform/experiment/evaluation.yaml` | Evaluation APIs |
| `openapi/core/mcp-management.yaml` | Tool and MCP server management |
| `openapi/platform/experiment/domain-connections.yaml` | Governed connection registry, referenced by the Experiment entry point |

## Compatibility

Use the [changelog](CHANGELOG.md) to compare versions and the
[release notes](docs/releases/) for upgrade instructions. From 1.2.0 onward,
each release covers both bundles. Earlier provider-only releases retain
their original tags, such as [`remote-domain-v1.1.0`](docs/releases/v1.1.0.md).

- [1.3.0](docs/releases/v1.3.0.md) adds [optional Journey Evaluations](platform-api/v1/README.md#optional-journey-evaluation).
  Use a supporting Platform deployment and SDK to submit observations and
  read business outcomes. Existing launches can omit `evaluationBinding`.
- [1.2.6](docs/releases/v1.2.6.md) updates the guides and source packaging
  commands. The APIs and provider protocol are unchanged from 1.2.5.
  Applications using 1.2.5 can keep their existing pins.
- [1.2.5](docs/releases/v1.2.5.md) clarifies API descriptions and limits
  each archive to the files declared by its manifest.
- [1.2.4](docs/releases/v1.2.4.md) documents [Experiment admission errors](platform-api/v1/README.md#experiment-admission-errors-124)
  for malformed, oversized or unsupported requests.
- [1.2.3](docs/releases/v1.2.3.md) introduces the [governed connection registry](platform-api/v1/README.md#governed-connection-registry-123)
  and opt-in `connectionSelection: REGISTERED`. Use a supporting platform,
  operator permissions and an SDK with these operations. Java 0.4.4 and
  Python 0.3.4 do not include them.

## Verify and package

To build from source, use Python 3.12 or newer and run these commands from
the repository root. No platform or SDK checkout is required.

```sh
scripts/verify-all.sh
scripts/package-contract.sh
scripts/package-contract.sh --bundle platform-api
```

The verifier creates an isolated `.venv/` using `requirements-verify.txt`.
It checks versions, manifests, schemas, fixtures, OpenAPI references and
packaging. The provider compatibility check requires the local Git tag
`remote-domain-v1.0.4`. Use `scripts/verify-all.sh --contract-only` to
omit that historical check.

Each package includes the files listed by its manifest's `partnerContents`
patterns. Pass an optional output directory as the last argument to either
packaging command. The default outputs are

```text
build/remote-domain-contract/remote-domain.v1.zip  -> remote-domain.v1/
build/platform-api-contract/platform-api.zip      -> platform-api/
```

## Local SDK builds

Normal SDK builds use the published archives pinned by each SDK and require
no local contract checkout. To try a local build, supply an absolute path
to each ZIP you want to override.

| Input | Java | Python |
| --- | --- | --- |
| Platform API | `-Dplatform.api.contract.zip=/absolute/path/platform-api.zip` | `ASTRAFORM_PLATFORM_API_ZIP=/absolute/path/platform-api.zip` |
| Provider contract | `-Dremote-domain.contract.zip=/absolute/path/remote-domain.v1.zip` | `ASTRAFORM_CONTRACT_ZIP=/absolute/path/remote-domain.v1.zip` |

To inspect a local provider ZIP in either SDK repository, run
`scripts/sync-remote-domain-contract.sh --zip /absolute/path/remote-domain.v1.zip`.
Use a clean build when switching inputs. Local ZIPs are for development
only. They do not replace published archives or their checksums.
