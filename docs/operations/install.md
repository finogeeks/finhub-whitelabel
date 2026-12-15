[English](./install.md) | [简体中文](./install.zh-CN.md) | [繁體中文](./install.zh-TW.md)

# Install and first start

Scripts below ship in the FinHub offline release. This repo does not implement them. The only start command is `./scripts/fleet.sh up -d`. Compose file names may differ: the unpacked release README wins **only** on those names.

## Prerequisites

- Docker + Compose v2, `openssl`, `bun`
- Deployment license (`DEPLOYMENT_LICENSE_KEY`, `DEPLOYMENT_LICENSE_CIPHER`): a default release bundles one in `.env.example`, and `init-env.sh` prints its customer label, expiry, and seats. Otherwise the supplier issues it.
- LLM endpoint and `LLM_API_KEY` for production (dev mock LLM is not sufficient for real users)

## Public entry

From the unpacked release root, with the vendor manifest, bundle, architecture, and trusted keys:

```bash
./scripts/release/finhub-install-bundle.sh \
  --manifest <manifest> \
  --bundle <bundle> \
  --arch amd64 \
  --trusted-keys <trusted-keys>
```

`--arch` is `amd64` or `arm64`. The trusted keys file is vendor-supplied. Do not take it from the bundle you are installing.

## Bootstrap sequence

There is one sequence. Run it from the unpacked release root.

```bash
./scripts/init-env.sh
./scripts/gen-secrets.sh
```

1. **`init-env.sh`** — Creates `.env` from `.env.example` if missing; ensures Hermes/FinSAFE fleet defaults; generates **JWT key PEMs** under `services/platform/identity-service/keys/` and writes `JWT_PRIVATE_KEY` / `JWT_PUBLIC_KEY` / `IDP_PUBLIC_KEY` into `.env`; ensures A2A delegation key when missing; reports the bundled license, or warns when the license lines are empty.

2. **`gen-secrets.sh`** — Idempotent machine secrets via `env-secrets-cli.ts`; **never prints values**; sets `.env` mode `600`. Requires `bun`.

**Stop until these are present in `.env`.** Do not invent them. Do not continue while any line is empty.

- `DEPLOYMENT_LICENSE_KEY` (already set when the release bundles a license)
- `DEPLOYMENT_LICENSE_CIPHER` (same)
- `LLM_API_KEY`

If `.env.example` marks `LLM_BASE_URL` required, it is on the same list. Set `APP_URL` for your hostname when the release example still has a placeholder.

Resume only here:

```bash
./scripts/preflight-env.sh
```

Preflight lists **variable names only** when a placeholder or the license is still missing. If it fails, stop.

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

`$WL_REPO` is the absolute path of this template. The script mounts branding, syncs the persona pack, bootstraps the admin, PUTs platform settings, and uploads the logo. Then score Core rows with [`skills/finhub-verify/SKILL.md`](../../skills/finhub-verify/SKILL.md).

- Install contract for agents: [`skills/finhub-deploy/SKILL.md`](../../skills/finhub-deploy/SKILL.md)
- Short login/chat companion (does not replace verify): [`docs/smoke-checklist.md`](../smoke-checklist.md)
- Optional FinOps: [finops-staff](./finops-staff.md)
- Optional email (Reloop): [email channel](./email-channel.md)

`scripts/test-e2e-api.sh`, when the release includes it, is the streamed-reply check `finhub-verify` uses. It is not a second start sequence.
