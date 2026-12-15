# AI agent guide (FinHub white-label + runtime)

This repository is the **customer-facing** documentation and artifact template for FinHub. Coding agents should follow the skills and runbooks here end to end. The offline **release tarball** (shipped by your vendor) contains application images, compose/Helm charts, and `scripts/` for environment bootstrap — not this repo.

## Language

- Operator docs exist in **English**, **Simplified Chinese** (`*.zh-CN.md`), and **Traditional Chinese** (`*.zh-TW.md`).
- Keep **env var names**, **commands**, and **code** identical across languages.

## Read order

| Step | Skill / doc | Purpose |
|------|-------------|---------|
| 0 | [`docs/platform.md`](./docs/platform.md) | Customer tour: users, administrators, FinClaw, FinSafe, adapters, Docker and Kubernetes |
| 0a | [`docs/acceptance.md`](./docs/acceptance.md) | Check-off table for a white-label deploy |
| 0b | [`docs/capabilities.md`](./docs/capabilities.md) | Operator inventory and which controls stay off |
| 1 | [`skills/finhub-deploy/SKILL.md`](./skills/finhub-deploy/SKILL.md) | Customer install contract: Path A `deploy/` (default) or Path B signed bundle → fleet → `apply-whitelabel.sh` |
| 1a | [`docs/agent-setup.md`](./docs/agent-setup.md) | Coding-agent first install: detect delivery shape, no hard stop on missing `finhub-install-bundle.sh` |
| 1b | [`docs/admin-and-whitelabel.md`](./docs/admin-and-whitelabel.md) | Admin logo/copy and preset-skill sync vs this repo's seeds |
| 1c | [`skills/finhub-verify/SKILL.md`](./skills/finhub-verify/SKILL.md) | Score Core rows in `docs/acceptance.md` (Pass / Fail / N/A) |
| 2 | [`docs/agent-deploy-runbook.md`](./docs/agent-deploy-runbook.md) | Same path in operator form: bundle → fleet → doctor → white-label → verify |
| 3 | [`docs/operations/install.md`](./docs/operations/install.md) | First-time install and first `fleet.sh up` |
| 4 | [`docs/operations/env-reference.md`](./docs/operations/env-reference.md) | Auto-generated vs human-supplied `.env` keys |
| 4b | [`docs/operations/email-channel.md`](./docs/operations/email-channel.md) | Optional Reloop email channel (off by default) |
| 4c | [`docs/operations/honeytokens.md`](./docs/operations/honeytokens.md) | Optional honeytokens (deployment opt-in; verify after setup) |
| 5 | [`docs/operations/monitoring.md`](./docs/operations/monitoring.md) | Optional Prometheus / Alertmanager / Grafana (reuse or deploy) |
| 6 | [`skills/finhub-monitoring/SKILL.md`](./skills/finhub-monitoring/SKILL.md) | Agent workflow: scrape, rules, Alertmanager → finops-staff |
| 7 | [`docs/operations/finops-staff.md`](./docs/operations/finops-staff.md) | Optional supervised self-heal (off by default) |
| 8 | [`docs/operations/finops-notifications.md`](./docs/operations/finops-notifications.md) | Alert notification channels |
| 9 | [`docs/operations/day-2-ops.md`](./docs/operations/day-2-ops.md) | Upgrade, backup, logs, rotation, teardown |
| 10 | [`docs/smoke-checklist.md`](./docs/smoke-checklist.md) | Post-deploy verification |

Optional honeytokens: [`skills/finhub-honeytokens-setup/SKILL.md`](./skills/finhub-honeytokens-setup/SKILL.md) → [`skills/finhub-honeytokens-verify/SKILL.md`](./skills/finhub-honeytokens-verify/SKILL.md).

Optional branding validation: [`skills/finhub-brand/SKILL.md`](./skills/finhub-brand/SKILL.md).

## Hard rules (public repo)

- **Never** commit or echo real secrets, license material, private hostnames, or internal repository URLs.
- **Never** invent `DEPLOYMENT_LICENSE_KEY` / `DEPLOYMENT_LICENSE_CIPHER`. A default release ships a bundled pair in `.env.example` (marked by a `# deployment-license-source=bundled` comment). Upgrades refresh the bundled pair from the new release.
- On-prem default: **zero external dependencies** (no Slack, no Turnstile) unless the operator opts in.
- `finops-staff` is optional; stopping it does **not** stop chat. Compose and Helm both default **auto-act off** and **closed-loop off** (`FINOPS_STAFF_AUTO_ACT_DISABLED=true`, `FINOPS_STAFF_CLOSED_LOOP_ENABLED=false`) unless overridden; do not enable unattended auto-act or closed-loop for customers.
- Bootstrap/finops env semantics in this repo were verified at offline-release git `cb3e6418` (no private repo links in customer docs).
- Command names in this repo are the customer contract. **Default (Path A / pack-release):** from `deploy/`: `init-env.sh` → `gen-secrets.sh` → `preflight-env.sh` → `load-images.sh` → `./scripts/fleet.sh up -d` → `doctor.sh` → `./scripts/apply-whitelabel.sh "$WL_REPO"` → [`skills/finhub-verify`](./skills/finhub-verify/SKILL.md). **Do not** require `finhub-install-bundle.sh` on Path A (it is absent by design). **Path B (signed):** run `./scripts/release/finhub-install-bundle.sh` only when the operator has manifest + minisig + bundle + trusted-keys, then the same `deploy/` sequence. The unpacked release README wins **only** on compose file names. Report that file name when it differs. Do not follow a shorter start sequence. `LLM_API_KEY` is optional at install.
- Do not skip preflight. Preflight requires bundled `DEPLOYMENT_LICENSE_*` when present in `.env.example`; `LLM_API_KEY` may be empty. Never invent license or model-key values.
- Re-running `./scripts/apply-whitelabel.sh` keeps copy and logo edited in the admin console. Pass `--force-platform-settings` only when the operator asks for the Git seed to win.
- finai-os-site and finaios-embed are Finogeeks' hosted edge. Do not fold them into this on-prem path.

## Report back

After a deploy assist, report: delivery shape (Path A or B), release version, `DEPLOY_ROOT` / workdir, which contract commands ran (Path A omits install-bundle), the compose file name from the release README, finops profile (if any), monitoring path A/B (if any), and `finhub-verify` Core Pass/Fail counts — **names only** for secrets and license fields.
