---
title: Publish a signed, versioned image
kind: homework
submit: [link, text]
points: 20
minutes: 150
---

## Task

1. Containerise your application with a cache-friendly, multi-stage Dockerfile.
2. On each push to `main`, build the image once with BuildKit caching and push it to GitHub Container Registry (or another registry) tagged with the commit SHA; on Git tags `vX.Y.Z`, also tag it with the version.
3. Generate an SBOM and build provenance, and sign the image with cosign keyless signing using the workflow's OIDC identity. Use no long-lived registry or signing secrets.
4. Verify the signature and attestation from your laptop with `cosign verify` and `gh attestation verify`, restricting the identity to your workflow.
5. Add a `/version` endpoint (or label) exposing the version and commit, and show it from a running container.
6. Set up release-please (or semantic-release) with conventional commits and create one release.

## What to hand in

A link to the repository and registry package, and a text answer with the verification commands and outputs, a screenshot of the release and the `/version` output.

## How it's graded

| Criterion | Points |
| --- | --- |
| Image built once, cached, tagged by SHA and version | 5 |
| SBOM and provenance attached | 4 |
| Keyless signing and successful restricted verification | 5 |
| Build metadata exposed | 2 |
| Automated release with changelog | 4 |
