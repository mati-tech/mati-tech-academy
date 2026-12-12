---
title: Registries and supply-chain security
module: 3
position: 2
minutes: 35
objectives:
  - Publish packages and images to registries with least-privilege credentials
  - Explain software supply-chain attacks and the SLSA framework
  - Generate SBOMs, sign artifacts and produce provenance
  - Verify artifacts before deployment
skills: [software-supply-chain-security]
sources:
  - title: "SLSA: Supply-chain Levels for Software Artifacts"
    url: https://slsa.dev/
  - title: "Sigstore: cosign documentation"
    url: https://docs.sigstore.dev/cosign/signing/overview/
  - title: "GitHub Docs: Using artifact attestations"
    url: https://docs.github.com/en/actions/security-for-github-actions/using-artifact-attestations/using-artifact-attestations-to-establish-provenance-for-builds
  - title: "CISA: Software Bill of Materials"
    url: https://www.cisa.gov/sbom
---

## Why this matters

Attackers increasingly go after the **build and delivery process** rather than the running application: SolarWinds (malicious code injected in the build system), Codecov (a modified CI script stealing secrets), the xz backdoor (a compromised open-source maintainer), and malicious packages typosquatting popular names. If attackers control what your pipeline builds and publishes, every user of your software is affected. Supply-chain security makes it possible to prove **what** was built, **from what source**, **by which pipeline**.

## Registries

- **Container images:** GitHub Container Registry (ghcr.io), Docker Hub, GitLab, Amazon ECR, Google Artifact Registry, Azure Container Registry, Harbor (self-hosted).
- **Packages:** PyPI, npm, Maven Central, NuGet, and private registries (GitHub Packages, Artifactory, Nexus, CodeArtifact).

Publish from CI with **short-lived, least-privilege credentials**: the workflow's `GITHUB_TOKEN` with `packages: write` for ghcr.io, OIDC to cloud registries, and **trusted publishing** to PyPI and npm (no long-lived API tokens at all).

```yaml
jobs:
  publish:
    runs-on: ubuntu-latest
    permissions:
      contents: read
      packages: write          # push to ghcr.io
      id-token: write          # OIDC token for signing and attestations
      attestations: write
    steps:
      - uses: actions/checkout@v4
      - uses: docker/login-action@v3
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}
      - uses: docker/build-push-action@v6
        id: build
        with:
          context: .
          push: true
          tags: ghcr.io/mati-tech/shop-api:${{ github.sha }}
          sbom: true                       # attach an SBOM attestation
          provenance: mode=max             # attach build provenance
      - uses: actions/attest-build-provenance@v2
        with:
          subject-name: ghcr.io/mati-tech/shop-api
          subject-digest: ${{ steps.build.outputs.digest }}
          push-to-registry: true
      - uses: sigstore/cosign-installer@v3
      - run: cosign sign --yes ghcr.io/mati-tech/shop-api@${{ steps.build.outputs.digest }}
```

Also protect **inputs**: use internal mirrors or proxies for public registries, pin dependencies with hashes, and watch for typosquats (`reqeusts` instead of `requests`).

## SBOMs

A **Software Bill of Materials** lists every component and version in an artifact (formats: SPDX, CycloneDX). When the next Log4Shell-style vulnerability is announced, you can answer "which of our images contain it?" in minutes. Generate with Syft, Trivy or BuildKit (`sbom: true` above), store with the artifact, and scan SBOMs continuously for new CVEs. Some governments and customers now require SBOMs.

## Signing and provenance

- **Signing** proves an artifact came from you and hasn't been modified. **Sigstore cosign** with "keyless" signing uses the pipeline's OIDC identity (no private keys to manage); signatures are recorded in a public transparency log.
- **Provenance** (an attestation) records how the artifact was built: source repository, commit, workflow, builder, parameters. GitHub artifact attestations and BuildKit produce SLSA provenance.

**SLSA levels** describe increasing guarantees for builds: scripted builds with provenance (L1), a hosted build platform signing provenance (L2), hardened, isolated builds resistant to tampering (L3).

## Verifying before deployment

Signatures matter only if something checks them:

```bash
cosign verify ghcr.io/mati-tech/shop-api@sha256:ab12... \
  --certificate-identity-regexp 'https://github.com/mati-tech/shop-api/.github/workflows/release.yml@refs/tags/v.*' \
  --certificate-oidc-issuer https://token.actions.githubusercontent.com

gh attestation verify oci://ghcr.io/mati-tech/shop-api@sha256:ab12... --owner mati-tech
```

In Kubernetes, admission policies (Kyverno `verifyImages`, Sigstore policy-controller) reject images that aren't signed by your release workflow.

## Common mistakes

- **Long-lived registry tokens** stored as secrets in many repositories.
- **Signing without verifying.**
- **No SBOM**, so finding affected systems after a new CVE takes weeks.
- **Pulling public dependencies directly** with no pinning, mirroring or review.

## Try it

1. A critical vulnerability is announced in a popular compression library. How do SBOMs help, and what do you do next?
2. Why is keyless signing with OIDC attractive for CI pipelines?

Possible answers: 1. Query stored SBOMs (or a tool like Dependency-Track that ingests them) for the library and affected versions to list every affected image and service; then update the dependency, rebuild through the pipeline, and redeploy, prioritising internet-facing services. 2. There's no private signing key to store, rotate or leak; the signature is tied to the workflow's verifiable identity (repository, workflow, ref) and recorded in a transparency log, so verifiers can require "signed by our release workflow".

## Summary

- Publish to registries with short-lived, least-privilege credentials and trusted publishing.
- Supply-chain attacks target builds and dependencies; SLSA describes build integrity levels.
- Generate SBOMs, sign artifacts (cosign keyless) and attach provenance attestations.
- Verify signatures and provenance before deployment, for example with admission policies.

## Key terms

- **Software supply chain:** Everything that goes into building and delivering software.
- **SBOM:** Software bill of materials listing components and versions.
- **Provenance:** Verifiable information about how an artifact was built.
- **SLSA:** A framework of levels for supply-chain integrity.
- **cosign / Sigstore:** Tools and services for signing and verifying artifacts.
- **Trusted publishing:** Publishing packages from CI using OIDC instead of stored tokens.
