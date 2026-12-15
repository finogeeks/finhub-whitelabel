[English](./agent-deploy-runbook.md) | [简体中文](./agent-deploy-runbook.zh-CN.md) | [繁體中文](./agent-deploy-runbook.zh-TW.md)

# Agent deploy runbook

End-to-end path for operators and coding agents: bring up a **licensed** FinHub stack from an offline release, then apply this white-label repo.

## Preconditions

| Item | Notes |
|------|--------|
| Host | Docker Engine + Compose v2 (or Kubernetes + Helm per release) |
| Tooling on host | `openssl`, `bun` (bundled in some offline packages) |
| Deployment license | `DEPLOYMENT_LICENSE_KEY`, `DEPLOYMENT_LICENSE_CIPHER`: bundled in a default release `.env.example`. Never mint. |
| LLM | `LLM_API_KEY` optional at install; set in Admin or `.env` for production inference |
| White-label fork | Clone [`finogeeks/finhub-whitelabel`](https://github.com/finogeeks/finhub-whitelabel); run `./scripts/validate-artifacts.sh` |

On-prem: leave **Turnstile** (`TURNSTILE_*`) unset unless internet-facing signup needs Cloudflare Turnstile. See [Environment reference](./operations/env-reference.md).

Optional later: Identity OAuth, finops-staff, **Reloop email channel**, **honeytokens**, monitoring (Prometheus stack or reuse), Turnstile, Slack webhooks — all **opt-in**. Monitoring wiring: [`docs/operations/monitoring.md`](./operations/monitoring.md), [`skills/finhub-monitoring/SKILL.md`](../skills/finhub-monitoring/SKILL.md). Email: [`docs/operations/email-channel.md`](./operations/email-channel.md). What the stack supports, including honeytokens and the runtimes behind the adapter: [`docs/capabilities.md`](./capabilities.md). Honeytokens operator path: [`docs/operations/honeytokens.md`](./operations/honeytokens.md), [`skills/finhub-honeytokens-setup/SKILL.md`](../skills/finhub-honeytokens-setup/SKILL.md), [`skills/finhub-honeytokens-verify/SKILL.md`](../skills/finhub-honeytokens-verify/SKILL.md).

## Phase A — Release runtime (`deploy/`)

**Path A (default):** unpack the pack-release tarball; workdir is `…/chatkit-offline-release-…/deploy`. Do **not** require `finhub-install-bundle.sh`.

**Path B (optional):** only when the operator has manifest + bundle + arch + trusted-keys:

```bash
./scripts/release/finhub-install-bundle.sh \
  --manifest <manifest> \
  --bundle <bundle> \
  --arch amd64 \
  --trusted-keys <trusted-keys>
```

Then, from `deploy/`, the only start sequence. Confirm bundled `DEPLOYMENT_LICENSE_*`; `LLM_API_KEY` may stay empty. Do not skip preflight.

```bash
./scripts/init-env.sh
./scripts/gen-secrets.sh
./scripts/preflight-env.sh
./scripts/load-images.sh
./scripts/fleet.sh up -d
./scripts/doctor.sh
```

`./scripts/fleet.sh up -d` is the only start command. The unpacked release README wins only on the compose file name. Details: [Install / first start](./operations/install.md).

## Phase B — White-label (one release command)

After `doctor.sh` is clean:

```bash
./scripts/apply-whitelabel.sh "$WL_REPO"
```

That command mounts branding, syncs the persona pack, bootstraps the admin, PUTs platform settings, and uploads the logo. Do not merge the compose override or PUT by hand. Kubernetes is not this path.

## Phase C — Optional finops-staff

Supervised diagnostics and **human-approved** repairs only. Disabled by default. This is not a start command. After `./scripts/fleet.sh up -d`, enable it only when the operator asks, using the compose file names in the unpacked release README. Keep `readonly` until security approves `supervised`. See [finops-staff](./operations/finops-staff.md).

## Phase C.5 — Email channel (opt-in)

Optional Reloop agent mail; **disabled** by default. Self-host Reloop; register webhook in Reloop’s UI. **Compose:** `email` profile + peer URLs in `.env`, restart identity-service and delivery (gateway 502 on email paths until connector runs). **Helm:** `--set services.email-connector.enabled=true` only — chart wires peers and nginx (routes omitted when off). See [email channel](./operations/email-channel.md).

## Phase D — Verify

[`skills/finhub-verify/SKILL.md`](../skills/finhub-verify/SKILL.md) scores every row in [`docs/acceptance.md`](./acceptance.md). The deploy is complete when every Core row is Pass and every other row is Pass or N/A. [`docs/smoke-checklist.md`](./smoke-checklist.md) is the short login and streamed-chat companion, not a substitute for those scores.

## Agent checklist (copy)

- [ ] Delivery shape: Path A (`deploy/` only) or Path B (signed install-bundle first)
- [ ] Path B only: `./scripts/release/finhub-install-bundle.sh` with manifest, bundle, arch, and trusted keys
- [ ] `init-env.sh` → `gen-secrets.sh` (idempotent; `.env` mode 600)
- [ ] `DEPLOYMENT_LICENSE_KEY`, `DEPLOYMENT_LICENSE_CIPHER` present in `.env` (bundled by the release; never generated)
- [ ] `LLM_API_KEY` optional (empty OK at install)
- [ ] Ran `preflight-env.sh` without an LLM stop
- [ ] `load-images.sh`, then `./scripts/fleet.sh up -d`; `doctor.sh` clean
- [ ] `./scripts/apply-whitelabel.sh "$WL_REPO"`
- [ ] `finhub-verify`: every Core row Pass
- [ ] No secrets in git, chat, or logs

## Related

- [`AGENTS.md`](../AGENTS.md) — agent entry index
- [`docs/operations/day-2-ops.md`](./operations/day-2-ops.md) — upgrades and maintenance
