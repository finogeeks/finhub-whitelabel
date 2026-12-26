[English](./install.md) | [简体中文](./install.zh-CN.md) | [繁體中文](./install.zh-TW.md)

# Install and first start

Scripts below ship in the FinHub offline release. This repo does not implement them. The only start command is `./scripts/fleet.sh up -d`. Compose file names may differ: the unpacked release README wins **only** on those names.

## Prerequisites

- Docker + Compose v2, `openssl`; host `bun` optional when the package ships `deploy/bin/bun`
- Deployment license (`DEPLOYMENT_LICENSE_KEY`, `DEPLOYMENT_LICENSE_CIPHER`): a default release bundles one in `.env.example`.
- `LLM_API_KEY` optional at install (Admin or `.env` later for real inference; mock is fine to bring the stack up)

## Package

Download and unpack the tarball named in [`docs/tarball.md`](../tarball.md). [`docs/agent-setup.md`](../agent-setup.md) reads that file. It is linux-amd64. Work inside the extracted **`deploy/`**. Do not look for `finhub-install-bundle.sh`.

## Bootstrap sequence

There is one sequence after you are inside **`deploy/`**.

```bash
./scripts/init-env.sh
./scripts/gen-secrets.sh
```

1. **`init-env.sh`** — Creates `.env` from `.env.example` if missing; ensures Hermes/FinSAFE fleet defaults; generates **JWT key PEMs** under `services/platform/identity-service/keys/` and writes `JWT_PRIVATE_KEY` / `JWT_PUBLIC_KEY` / `IDP_PUBLIC_KEY` into `.env`; ensures A2A delegation key when missing; confirms a bundled license when present, or warns when the license lines are empty.

2. **`gen-secrets.sh`** — Idempotent machine secrets via `env-secrets-cli.ts`; **never prints values**; sets `.env` mode `600`. Requires `bun`.

Confirm the bundled license is present. `LLM_API_KEY` may stay empty.

- `DEPLOYMENT_LICENSE_KEY` (already set when the release bundles a license)
- `DEPLOYMENT_LICENSE_CIPHER` (same)
- `LLM_API_KEY` (optional)

Set `APP_URL` for your hostname when the release example still has a placeholder. Continue:

```bash
./scripts/preflight-env.sh
```

Preflight lists **variable names only** when a placeholder or the license is still missing. It does **not** require `LLM_API_KEY`. On release `<MIN_FEATURES_YAML_RELEASE>`+, preflight (and `doctor.sh`) also validates `config/features.yaml` and fails non-zero if it is missing, unparseable, or contains unknown keys. Preflight also rejects an invalid `.env` `AUTH_MODE` (must be `local`, `oidc`, or `mixed`), including `export` and leading-space forms, and warns when the effective mode is `oidc`. `doctor.sh` queries `identity.identity_providers` for an enabled OIDC provider and stops the crash-loop warning when one exists; if doctor cannot check the database, the warning is conditional. Reader services refuse to start when `config/features.yaml` cannot be parsed, such as an empty file or an unterminated quote. Preflight is stricter and also rejects files the runtime loader may still accept, including a tab-indented document. If preflight fails, stop.

```bash
./scripts/load-images.sh
./scripts/fleet.sh up -d
```

`./scripts/fleet.sh up -d` is the only start command. It runs preflight again, starts compose, waits for identity and fleet-manager, and reconciles tenant claws as the release describes. Preflight must pass.

```bash
./scripts/doctor.sh
./scripts/doctor.sh --logs    # optional recent logs
```

Do not skip preflight. A failed preflight means the human checklist is still open. Resume at `./scripts/preflight-env.sh` after those values are present.

## On-prem: no external dependencies by default

- **Turnstile** — Optional. Unset `TURNSTILE_SECRET`, `TURNSTILE_HOSTNAMES`, and `TURNSTILE_SITEKEY` for air-gapped signup (no siteverify, no widget).
- **finops-staff notifications** — Off until you configure webhooks/SMTP ([finops-notifications](./finops-notifications.md)).
- **Slack / Feishu / etc.** — Never required for core chat.

## After `doctor.sh` is clean

```bash
./scripts/apply-whitelabel.sh "$WL_REPO"
```

`$WL_REPO` is the absolute path of this template. The script mounts branding, syncs the persona pack, bootstraps the admin, PUTs platform settings, uploads the logo, and (on release `<MIN_FEATURES_YAML_RELEASE>`+) stamps `# whitelabel-defaults-applied: durable_execution` in `config/features.yaml` while turning on durable-execution defaults (respecting any explicit `.env` `=0` opt-out; keep the marker comment if you later opt out in YAML). Because bind-mounted `config/features.yaml` edits do not recreate containers under plain `up -d`, run `./scripts/fleet.sh up -d --force-recreate` after `apply-whitelabel.sh` and then recreate tenant claws so `AI_INFRA_RS_DURABILITY_D1` reaches them. Then score Core rows with [`skills/finhub-verify/SKILL.md`](../../skills/finhub-verify/SKILL.md).

- Install contract for agents: [`skills/finhub-deploy/SKILL.md`](../../skills/finhub-deploy/SKILL.md)
- Short login/chat companion (does not replace verify): [`docs/smoke-checklist.md`](../smoke-checklist.md)
- Optional FinOps: [finops-staff](./finops-staff.md)
- Optional email (Reloop): [email channel](./email-channel.md)

`scripts/test-e2e-api.sh`, when the release includes it, is the streamed-reply check `finhub-verify` uses. It is not a second start sequence.
