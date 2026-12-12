---
title: Code quality and security scanning
module: 2
position: 2
minutes: 30
objectives:
  - Add linters, formatters and type checks to pipelines
  - Run static application security testing, dependency scanning and secret scanning
  - Triage findings and roll out gates without blocking all work
skills: [ci-pipelines, software-supply-chain-security]
sources:
  - title: "GitHub Docs: About code scanning (CodeQL)"
    url: https://docs.github.com/en/code-security/code-scanning/introduction-to-code-scanning/about-code-scanning
  - title: "OWASP: DevSecOps Guideline"
    url: https://owasp.org/www-project-devsecops-guideline/
  - title: "Gitleaks"
    url: https://github.com/gitleaks/gitleaks
  - title: "Trivy documentation"
    url: https://trivy.dev/latest/docs/
---

## Why this matters

Most security incidents in applications come from a few sources: vulnerable dependencies, leaked secrets, and well-known coding flaws (injection, broken access control). Automated scanners in the pipeline catch many of them in minutes, on every change, long before an attacker or a penetration test would. This is the heart of **DevSecOps**: security checks built into the delivery flow.

## Quality checks

- **Formatter** (ruff format, Black, Prettier, gofmt): no style debates; check mode in CI.
- **Linter** (ruff, ESLint, golangci-lint, Checkstyle): bugs and bad patterns.
- **Type checker** (mypy, pyright, TypeScript `tsc`): catches whole classes of errors.
- Optional: complexity and duplication reports (SonarQube/SonarCloud).

## Security scans

| Scan | Finds | Tools |
| --- | --- | --- |
| **SAST** (static application security testing) | Injection, unsafe deserialisation, weak crypto in your code | CodeQL, Semgrep, Bandit (Python), SonarQube |
| **SCA / dependency scanning** | Known vulnerabilities (CVEs) in libraries | Dependabot, `pip-audit`, `npm audit`, OSV-Scanner, Trivy, Snyk |
| **Secret scanning** | Committed keys, tokens, passwords | GitHub secret scanning and push protection, Gitleaks, TruffleHog |
| **Container image scanning** | Vulnerable OS packages and libraries in images | Trivy, Grype, registry scanners |
| **IaC scanning** | Insecure Terraform, Kubernetes, Dockerfiles | Checkov, Trivy config, KICS |
| **DAST** (dynamic) | Vulnerabilities in a running app | OWASP ZAP against staging |
| **Licence checks** | Licences incompatible with your product | ScanCode, FOSSA, license-checker |

```yaml
jobs:
  security:
    runs-on: ubuntu-latest
    permissions:
      contents: read
      security-events: write          # to upload results to GitHub code scanning
    steps:
      - uses: actions/checkout@v4
        with: { fetch-depth: 0 }      # full history for secret scanning
      - uses: gitleaks/gitleaks-action@v2
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
      - run: pip install pip-audit bandit
      - run: pip-audit -r requirements.txt
      - run: bandit -r shop -ll         # medium severity and above
      - uses: github/codeql-action/init@v3
        with: { languages: python }
      - uses: github/codeql-action/analyze@v3
```

Enable **Dependabot** (or Renovate) to open pull requests that update vulnerable dependencies automatically; the CI pipeline then tests each update.

## Triage and gating

Scanners produce false positives and long backlogs. Introduce them sensibly:

1. Start in **report-only** mode to see the baseline.
2. **Fail the pipeline only for new, high or critical findings** in changed code (most tools support baselines or diff mode), so the team isn't blocked by years of old issues.
3. Fix or document each finding; suppress in code **with a reason** (`# nosec B602 - input is a constant list`), reviewed like any change.
4. Burn down the old backlog over time with owners.
5. Secrets: **block on any finding**, and if a secret was ever committed, **rotate it**; deleting the commit isn't enough.

Prioritise with context: a critical CVE in a library function you never call is less urgent than a medium one on your login endpoint; tools with reachability analysis and EPSS (exploit prediction) scores help.

## Common mistakes

- **Scanners that report but block nothing**, so nobody looks.
- **Blocking every finding at once**, so teams disable the scanner.
- **Treating a removed secret as safe** without rotating it.
- **Ignoring dependency update PRs** until a huge, risky upgrade is unavoidable.

## Try it

1. Your first dependency scan shows 240 findings in an old project. Describe a rollout plan.
2. A developer pushed an AWS key, noticed, and force-pushed to remove the commit. Is the problem solved?

Possible answers: 1. Run in report-only mode; fail only on new high/critical findings from now on; enable Dependabot/Renovate for automated update PRs; group the existing findings by package and fix the critical, reachable ones first with owners and dates; review progress weekly. 2. No. The key may already have been copied (forks, caches, bots scan GitHub within minutes); deactivate and rotate it immediately, check cloud audit logs for misuse, and enable push protection so it can't happen again.

## Summary

- Formatters, linters and type checks keep quality consistent.
- Security scans: SAST, dependency (SCA), secrets, images, IaC, DAST and licences, run automatically.
- Roll out gates gradually: report first, block new high-severity findings, suppress with reasons, burn down backlog.
- Rotate any leaked secret; automate dependency updates.

## Key terms

- **DevSecOps:** Integrating security into development and operations workflows.
- **SAST:** Static analysis of source code for security flaws.
- **SCA:** Software composition analysis of dependencies.
- **CVE:** A public identifier for a known vulnerability.
- **Secret scanning / push protection:** Detecting / blocking committed credentials.
- **DAST:** Testing a running application for vulnerabilities.
