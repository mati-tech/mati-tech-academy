---
title: Release management
module: 3
position: 3
minutes: 25
objectives:
  - Compare trunk-based development with release branches and GitFlow
  - Automate versions, changelogs and release notes from commits
  - Handle hotfixes and supported versions
skills: [continuous-delivery, git-version-control]
sources:
  - title: "Trunk Based Development"
    url: https://trunkbaseddevelopment.com/
  - title: "Conventional Commits"
    url: https://www.conventionalcommits.org/en/v1.0.0/
  - title: "release-please (Google)"
    url: https://github.com/googleapis/release-please
---

## Why this matters

How a team branches and releases decides how often it can ship and how painful releases are. Long-lived branches mean big, risky merges; manual changelogs are forgotten or wrong. A simple branching model plus automated releases keeps delivery steady and users informed.

## Branching models

- **Trunk-based development:** everyone merges small changes into `main` at least daily, via short-lived branches (hours to a couple of days). Unfinished features hide behind **feature flags**. `main` is always releasable. Strongly associated with high DORA performance; the default for web services.
- **Release branches:** cut `release/2.4` from main when preparing a release; only fixes go into it (cherry-picked from main); release tags come from it. Useful when you support several versions (mobile apps, libraries, on-premises software).
- **GitFlow:** long-lived `develop` and `main`, feature, release and hotfix branches. Heavyweight; suited to infrequent, scheduled releases; generally discouraged for continuous delivery.

```text
trunk-based:   main ──●──●──●──●──●──●──●──►   (deploy any commit; tags for versions)
                       \_/   \_/              short-lived branches

release branch: main ──●──●──●──●──●──●──►
                             \
                   release/2.4 ●──●(fix)──► v2.4.0, v2.4.1
```

## Conventional commits and automated releases

Structured commit messages let tools decide the next version and write the changelog:

```text
feat(cart): add discount codes            → MINOR
fix(api): return 404 for unknown orders   → PATCH
feat!: remove v1 endpoints                → MAJOR (breaking)
docs: update README                       → no release
```

Tools such as **release-please**, **semantic-release** and **changesets** read the commits since the last tag, open a "release PR" that bumps the version and updates `CHANGELOG.md`; merging it creates the tag and GitHub release, which triggers the publish pipeline:

```yaml
name: release
on:
  push:
    branches: [main]
permissions:
  contents: write
  pull-requests: write
jobs:
  release-please:
    runs-on: ubuntu-latest
    steps:
      - uses: googleapis/release-please-action@v4
        with:
          release-type: python
```

Enforce the commit format with a check on pull request titles (when squash-merging) or commit linting.

## Release notes for humans

Generated changelogs list changes; good **release notes** explain what matters to users: new features, breaking changes with migration steps, known issues. For apps, keep them short and in the users' language; for libraries, always document breaking changes.

## Hotfixes and supported versions

- In trunk-based development, fix on `main` and deploy normally (the pipeline is fast enough to be the hotfix path). If `main` contains unreleased risky work, branch from the deployed tag, fix, and also merge the fix to `main`.
- With release branches, fix on `main` first, cherry-pick to supported release branches, release patch versions.
- Publish a **support policy** for libraries and products: which versions get security fixes and for how long.

## Common mistakes

- **Long-lived feature branches** merged at the end of a project.
- **Fixing only the release branch**, so the bug returns in the next release.
- **Hand-written version numbers** that disagree with tags.
- **Breaking changes in a minor version.**

## Try it

1. A team ships a mobile app every two weeks and must sometimes patch the version in the app stores while new work continues. Which branching model fits?
2. Which version follows `1.4.2` after merging `fix: …`, `feat: …` and `docs: …` commits? And after `feat!: …`?

Possible answers: 1. Trunk-based development on `main` with feature flags, plus short-lived release branches cut for each store submission (`release/5.3`) so patches can be released from them; fixes land on `main` and are cherry-picked. 2. `1.5.0` (a feature means a minor bump; the fix is included); with a breaking `feat!` it becomes `2.0.0`.

## Summary

- Trunk-based development with feature flags is the default for continuous delivery; release branches suit supported versions; GitFlow suits infrequent releases.
- Conventional commits plus release tools automate versions, changelogs and tags.
- Write human release notes; fix on main first; publish a support policy.

## Key terms

- **Trunk-based development:** Integrating small changes into one main branch continuously.
- **Release branch:** A branch stabilising a specific release.
- **GitFlow:** A branching model with develop, release and hotfix branches.
- **Conventional commits:** A commit message convention that tools can parse.
- **Hotfix:** An urgent fix to a released version.
- **Cherry-pick:** Applying a specific commit to another branch.
