---
title: GitOps and infrastructure pipelines
module: 5
position: 2
minutes: 30
objectives:
  - Deliver Kubernetes applications with pull-based GitOps
  - Separate application and deployment repositories and automate image updates
  - Run plan-review-apply pipelines for infrastructure as code
skills: [continuous-delivery]
sources:
  - title: "OpenGitOps principles"
    url: https://opengitops.dev/
  - title: "Argo CD documentation"
    url: https://argo-cd.readthedocs.io/en/stable/
  - title: "HashiCorp: Automate Terraform with GitHub Actions"
    url: https://developer.hashicorp.com/terraform/tutorials/automation/github-actions
---

## Why this matters

Applications are only part of what changes: Kubernetes manifests, cloud infrastructure, DNS, monitoring rules. If those change by hand, the pipeline can't guarantee anything. **GitOps** and infrastructure pipelines bring the same review, automation and audit trail to everything that runs your software.

## Push vs pull deployment

- **Push:** the CI pipeline runs `kubectl apply` or `helm upgrade` against the cluster. Simple, but CI needs cluster credentials, and drift isn't corrected.
- **Pull (GitOps):** an agent **inside** the cluster (Argo CD, Flux) watches a Git repository and applies what it contains, continuously correcting drift. CI never needs cluster credentials; Git is the single source of truth and the audit log.

## A GitOps flow

```text
app repo ── PR ── merge ──► CI: test, build, scan, sign, push image ghcr.io/…/shop-api:3f9c2a1
                                         │
                                         ▼ (bot PR or direct commit)
deploy repo: envs/staging/kustomization.yaml  newTag: 3f9c2a1 ──► Argo CD syncs staging
            envs/prod/kustomization.yaml      newTag: 3f9c2a1 ◄── promotion PR, reviewed ──► Argo CD syncs prod
```

The CI job that updates the deployment repository:

```yaml
  bump-staging:
    needs: build
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          repository: mati-tech/shop-deploy
          token: ${{ secrets.DEPLOY_REPO_TOKEN }}   # fine-grained token or GitHub App with access to this repo only
      - run: |
          cd envs/staging
          kustomize edit set image ghcr.io/mati-tech/shop-api=ghcr.io/mati-tech/shop-api:${GITHUB_SHA}
          git config user.name "release-bot"
          git config user.email "release-bot@users.noreply.github.com"
          git commit -am "shop-api ${GITHUB_SHA::7} to staging"
          git push
```

Alternatives: Argo CD Image Updater or Flux image automation watch the registry and update tags themselves. Promotion to production is a reviewed pull request; rollback is a revert.

## Infrastructure pipelines

For Terraform/OpenTofu (see the Infrastructure as Code course), the safe pattern is **plan on pull request, apply after merge**:

1. Pull request: `fmt -check`, `validate`, linters and security scans (TFLint, Checkov/Trivy), `terraform plan` with a **read-only** role; post the plan as a PR comment.
2. Reviewers read the plan (watch for destroys and replacements).
3. Merge to `main`: `apply` the saved plan with a **write** role, in a protected environment with approval for production.
4. Scheduled drift detection: nightly `plan -detailed-exitcode`.

Tools such as Atlantis, HCP Terraform, Spacelift and env0 provide this workflow ready-made. Kubernetes-native options (Crossplane, cluster API) let GitOps agents manage cloud resources too.

## Everything as code

The same pull-request flow applies to: Kubernetes manifests and Helm values, Terraform, monitoring dashboards and alert rules, feature flag defaults, DNS records, and even documentation. The more that goes through Git and pipelines, the fewer "who changed that?" incidents.

## Common mistakes

- **CI holding cluster-admin credentials** for push deployments.
- **Manual `kubectl` hotfixes** that the GitOps agent reverts or that drift silently.
- **Terraform applied from laptops**, with plans nobody reviewed.
- **One shared token** with write access to every repository.

## Try it

1. List the advantages of pull-based GitOps over a pipeline that runs `kubectl apply`.
2. Draw the stages of an infrastructure pipeline for a change that adds a database to production.

Possible answers: 1. CI doesn't need cluster credentials; the cluster continuously matches Git (drift is corrected); Git history is the audit log; rollbacks are reverts; promotion between environments is a reviewed change; works for many clusters at once. 2. PR: fmt, validate, TFLint, Checkov, plan with read-only role → plan comment reviewed by the platform and data owners (check for no unexpected destroys, deletion protection on) → merge → apply saved plan in the `production` environment after approval with the write role → verify (outputs, monitoring) → nightly drift detection.

## Summary

- Pull-based GitOps (Argo CD, Flux) applies Git's state from inside the cluster; CI only builds and updates the deploy repository.
- Promote by pull request, roll back by revert; automate image tag updates.
- Infrastructure: plan on PR with read-only credentials, apply after merge with approval, detect drift.
- Put everything that affects production through Git and pipelines.

## Key terms

- **GitOps:** Operating systems by declaring desired state in Git, applied by agents.
- **Push vs pull deployment:** CI applies changes / an in-cluster agent pulls them.
- **Deploy repository:** A repository holding environment manifests separate from application code.
- **Drift:** Differences between the running system and Git.
- **Plan/apply:** Previewing and then executing infrastructure changes.
