---
name: finhub-deploy
description: >-
  Customer FinHub install from the pack-release tarball named in
  docs/tarball.md. Unpack, cd deploy/, then init-env → gen-secrets →
  preflight (no LLM_API_KEY stop) → load-images → fleet.sh up -d → doctor →
  apply-whitelabel → finhub-verify. Does not deploy finai-os-site or
  finaios-embed. Does not use a signed install-bundle.
---
# FinHub white-label deploy

This skill lives in **finogeeks/finhub-whitelabel** (`skills/finhub-deploy/SKILL.md`). Load it from this clone. The offline release supplies the scripts. This repo does not reimplement them.

Use the name **chatkit** only when a path, service, or image in the release still uses that legacy name.

Operator map: [`AGENTS.md`](../../AGENTS.md), [`docs/operations/install.md`](../../docs/operations/install.md), [`docs/agent-deploy-runbook.md`](../../docs/agent-deploy-runbook.md), [`docs/acceptance.md`](../../docs/acceptance.md), [`docs/agent-setup.md`](../../docs/agent-setup.md), [`docs/tarball.md`](../../docs/tarball.md).

## Delivery

One shape. The tarball URL is in [`docs/tarball.md`](../../docs/tarball.md); unpack directory and the rest of the install contract are in [`docs/agent-setup.md`](../../docs/agent-setup.md). Do not ask for those. Before cloning or applying white-label, ask where the `finhub-whitelabel` clone should live (suggest `$HOME/src/finhub-whitelabel`) and whether to use the repository seeds or branding already in that clone. Wait for both answers unless that message already gave them. Workdir is `$PACKAGE_ROOT/deploy` inside `chatkit-offline-release-*-linux-amd64/`. `finhub-install-bundle.sh` is not part of this install. If it is missing, continue.

## Command contract

Ask for the clone path and the branding choice before `git clone` or `apply-whitelabel.sh`. The tarball URL stays the value in [`docs/tarball.md`](../../docs/tarball.md); unpack directory stays the built-in path. Do not ask for them.

Run every command below from **`DEPLOY_ROOT`** (the `deploy/` directory). The only start command is:

```bash
./scripts/fleet.sh up -d
```

1. Download and unpack using the URL in [`docs/tarball.md`](../../docs/tarball.md) unless that `deploy/` tree is already on disk. Set `DEPLOY_ROOT` to `…/chatkit-offline-release-…/deploy`
2. `./scripts/init-env.sh`
3. `./scripts/gen-secrets.sh`
4. Confirm bundled `DEPLOYMENT_LICENSE_*` are present; `LLM_API_KEY` may stay empty
5. `./scripts/preflight-env.sh`
6. `./scripts/load-images.sh`
7. `./scripts/fleet.sh up -d`
8. `./scripts/doctor.sh`
9. `./scripts/apply-whitelabel.sh "$WL_REPO"`
10. [`skills/finhub-verify/SKILL.md`](../finhub-verify/SKILL.md)

If `init-env.sh`, `gen-secrets.sh`, `preflight-env.sh`, `load-images.sh`, `fleet.sh`, `doctor.sh`, or `apply-whitelabel.sh` is missing, stop and report that name. A missing `finhub-install-bundle.sh` is not a failure. Do not replace a missing script with `docker compose up`, a hand-written `.env`, or a skipped preflight.

The unpacked release README / `OFFLINE-INSTALL.md` wins **only** on compose file names. If it names a file other than the one you expected, use that name and report the difference.

finai-os-site (finaios.ai) and finaios-embed (embed.finaios.ai) are Finogeeks' hosted edge. This skill does not deploy them. An on-prem install is the offline release plus this template.

## Scope

| Provided by | Contents |
|-------------|----------|
| **Offline release** | `deploy/scripts/{init-env,gen-secrets,preflight-env,load-images,fleet,doctor,apply-whitelabel}.sh`, images, compose/Helm, `.env.example`, often `deploy/bin/bun` |
| **This repo** | Branding, persona pack, compose/Helm overlays, this skill, [`finhub-verify`](../finhub-verify/SKILL.md) |

## Phase 0 — This fork

1. Ask for the clone path and the branding choice in [`docs/agent-setup.md`](../../docs/agent-setup.md). Do not clone or apply until both answers are in. Do not ask for the tarball URL or the unpack directory.
2. `./scripts/validate-artifacts.sh` from this repo root (exit 0).
3. Optional static preview: [`skills/finhub-brand/SKILL.md`](../finhub-brand/SKILL.md).
4. `WL_REPO` = absolute path of the clone they named. If they said branding still needs customizing, stop and point at [`docs/customize.md`](../../docs/customize.md) before `apply-whitelabel.sh`. Use the repository seeds only when they choose them.

## Phase 1 — Bundle and fleet

### 1. Entry

`cd "$DEPLOY_ROOT"`. The built-in tarball is linux-amd64. Record the version from the package directory name.

### 2. Initialize and generate secrets

```bash
./scripts/init-env.sh
./scripts/gen-secrets.sh
```

`init-env.sh` creates `.env` from `.env.example` when `.env` is missing. `gen-secrets.sh` fills generated secrets, does not overwrite non-empty values, does not print values, and sets `.env` mode `600`. It does **not** mint `DEPLOYMENT_LICENSE_KEY`, `DEPLOYMENT_LICENSE_CIPHER`, or `LLM_API_KEY`.

### 3. Confirm license, then preflight

Confirm license lines are present (bundled). `LLM_API_KEY` is optional — do not stop for it.

- [ ] `DEPLOYMENT_LICENSE_KEY` (bundled in a default release)
- [ ] `DEPLOYMENT_LICENSE_CIPHER` (same)
- [ ] `LLM_API_KEY` (optional; Admin or `.env` later for real inference)

Continue with:

```bash
./scripts/preflight-env.sh
```

Preflight lists variable **names** when something is still empty; it does **not** require `LLM_API_KEY`. On offline release `<MIN_FEATURES_YAML_RELEASE>`+, preflight also validates `config/features.yaml` and fails non-zero if it is missing, unparseable, or contains unknown keys. Preflight also rejects an invalid `.env` `AUTH_MODE` (must be `local`, `oidc`, or `mixed`), including `export` and leading-space forms, and warns when the effective mode is `oidc`. `doctor.sh` queries `identity.identity_providers` for an enabled OIDC provider and stops the crash-loop warning when one exists; if doctor cannot check the database, the warning is conditional. Reader services refuse to start when `config/features.yaml` cannot be parsed, such as an empty file or an unterminated quote. Preflight is stricter and also rejects files the runtime loader may still accept, including a tab-indented document. If it fails, stop. Do not start the fleet.

### 4. Images and the only start command

```bash
./scripts/load-images.sh
./scripts/fleet.sh up -d
```

`fleet.sh up -d` runs preflight again. Preflight must pass.

### 5. Doctor

```bash
./scripts/doctor.sh
```

Do not apply white-label overlays while doctor reports a failure (on release `<MIN_FEATURES_YAML_RELEASE>`+, `doctor.sh` also validates `config/features.yaml`). Phase 1 smoke before branding is optional and is not acceptance. Acceptance is Phase 3.

## Phase 2 — White-label (one command)

After doctor is clean:

```bash
./scripts/apply-whitelabel.sh "$WL_REPO"
```

That release command does all of the following. Do not perform them as separate steps.

1. Branding mount (this repo's compose overlay: persona pack, platform-settings file, `branding/assets`).
2. Persona sync (dry-run, then apply `replace_platform` for `persona-templates.json`, with `--config` and `--prune` on both). Templates need a non-empty `avatar_url`. Registration includes `privacy_policy_accepted`.
3. Admin bootstrap (create or reuse the bootstrap admin). The script prints the admin URL. If it writes a one-time password file, that file is mode `600`. Report the path and the mode only. Never print the password or a bearer token.
4. `PUT` of `branding/platform-settings.json` (`product_name` and `login_hero` only).
5. Logo upload from `branding/assets` through the admin logo API.
6. White-label capability defaults — merges `durable-execution` (and `finops-staff` in `readonly`, with `FINOPS_STAFF_AUTO_ACT_DISABLED=true` and `FINOPS_STAFF_CLOSED_LOOP_ENABLED=false`) into `FLEET_COMPOSE_PROFILES` in `deploy/.env` (keeping operator-selected profiles), stamps `# whitelabel-defaults-applied: durable_execution` under `rollout.durable_execution:` in `${DEPLOY_ROOT}/config/features.yaml` (requires offline release **`<MIN_FEATURES_YAML_RELEASE>`+**; earlier releases such as `1.1.36` / `1.1.37` do not ship `config/features.yaml` and use `.env` instead) and flips bare `managed_admission: false` / `dp_chat_start: false` lines to `true` unless `.env` explicitly opts out (`=0`/`false`/`no`/`off`), and sets `AI_INFRA_RS_DURABILITY_D1=1` in `.env` when unset for Rust FinClaw. On white-label sites `dp_chat_start: true` still applies to ag-ui-server, durable-execution, and identity-service; the orchestrator ignores both `config/features.yaml` and the shared `.env` `DURABLE_EXECUTION_DP_CHAT_START` line. Host MCP and turn-context binding enabled; orchestrator chat-turn routing prompt stays off by default in this release. Precedence is `env > config/dev.yaml (dev only) > config/features.yaml > legacy per-service YAML > code default`. Once `# whitelabel-defaults-applied: durable_execution` is present (or either key is already `true`), re-running `apply-whitelabel.sh` never flips `false` back to `true` — keep the marker line when opting out in YAML; without the marker, an inline comment protects only its own line, not the other key. Existing white-label sites upgraded from pre-`features.yaml` releases keep `DURABLE_EXECUTION_MANAGED_ADMISSION=1` and `DURABLE_EXECUTION_DP_CHAT_START=1` in `.env` (`upgrade-env.sh` preserves them on purpose); because `.env` wins, a YAML opt-out has no effect on those upgraded sites until those two lines are removed from `.env` or set to `0`. Leaves G4/D2/D3/cron-cutover/lease rollout gates off in `config/features.yaml`.

Reference templates (not read directly by `apply-whitelabel.sh`): [`deploy/features.yaml.example`](../../deploy/features.yaml.example) and [`deploy/durable-execution.env.example`](../../deploy/durable-execution.env.example). Because bind-mounted `config/features.yaml` edits do not recreate running containers under plain `up -d`, run `./scripts/fleet.sh up -d --force-recreate` after `apply-whitelabel.sh` and then recreate tenant claws so `AI_INFRA_RS_DURABILITY_D1` reaches them. After a single-flag edit in `config/features.yaml`, run `./scripts/fleet.sh up -d --force-recreate` (or name every service that reads that flag; Admin may show the new value before other services are recreated).

The compose file the script merges is named by the unpacked release README. Details of what the pin means: [`docs/persona-pack-pin.md`](../../docs/persona-pack-pin.md). What the PUT stores: [`docs/admin-and-whitelabel.md`](../../docs/admin-and-whitelabel.md).

Kubernetes (acceptance DP-02) is not this path. Do not `helm upgrade` as a second way to start. `deploy/helm/` stays in this repo for a later Kubernetes install.

## Phase 3 — Verify

Follow [`skills/finhub-verify/SKILL.md`](../finhub-verify/SKILL.md). The deploy is not done until every Core row is Pass and every other acceptance row is Pass or N/A.

[`docs/smoke-checklist.md`](../../docs/smoke-checklist.md) is a short companion for login and streamed chat. It does not replace the acceptance scores.

## Opt-in, after the stack is up

Default off. Enable only when the operator asks. The compose file name comes from the unpacked release README. These are not start commands and they are not a substitute for `./scripts/fleet.sh up -d`.

- **Email** — [`docs/operations/email-channel.md`](../../docs/operations/email-channel.md). Self-host Reloop. Do not use Reloop Cloud for production.
- **finops-staff** — [`docs/operations/finops-staff.md`](../../docs/operations/finops-staff.md). Keep `FINOPS_STAFF_AUTO_ACT_DISABLED=true` and `FINOPS_STAFF_CLOSED_LOOP_ENABLED=false`. Uncomment `FINOPS_STAFF_*` stubs, then re-run `./scripts/gen-secrets.sh` (names only on stdout).
- **Monitoring** — [`skills/finhub-monitoring/SKILL.md`](../finhub-monitoring/SKILL.md).
- **Identity OAuth** — [`deploy/oauth-provider.env.example`](../../deploy/oauth-provider.env.example). Set `operator.identity.oauth_provider_enabled: true` in `config/features.yaml` and run `./scripts/fleet.sh up -d --force-recreate identity-service` (or set explicit `OAUTH_PROVIDER_ENABLED=true` in `.env`) only when asked. Register the client with the tool the release README names. This skill does not deploy an embed worker.
- **Durable execution & feature flags** — shipped by default on Compose (`durable-execution` profile on; `apply-whitelabel.sh` stamps `# whitelabel-defaults-applied: durable_execution` and sets `rollout.durable_execution.managed_admission: true` and `dp_chat_start: true` in `config/features.yaml` plus `AI_INFRA_RS_DURABILITY_D1=1` in `.env`; G4/D2/D3/lease gates stay off in [`deploy/features.yaml.example`](../../deploy/features.yaml.example)). Edit `config/features.yaml` (keep `# whitelabel-defaults-applied: durable_execution` if opting out in YAML, and on upgraded sites remove `DURABLE_EXECUTION_MANAGED_ADMISSION=1` / `DURABLE_EXECUTION_DP_CHAT_START=1` from `.env` or set them to `0`; do not lock routine defaults in `.env`; quote `"off"`, `"on"`, `"yes"`, `"no"` enum strings), then run `./scripts/fleet.sh up -d --force-recreate` (and recreate tenant claws after `apply-whitelabel.sh` or when changing `AI_INFRA_RS_DURABILITY_D1`); Helm durable workload is out of scope in this template.
- **Honeytokens** — [`skills/finhub-honeytokens-setup/SKILL.md`](../finhub-honeytokens-setup/SKILL.md), then [`skills/finhub-honeytokens-verify/SKILL.md`](../finhub-honeytokens-verify/SKILL.md).

## Troubleshooting

| Symptom | What to do |
|---------|------------|
| Missing `finhub-install-bundle.sh` | Not an error. Continue from `deploy/`. |
| A contract script under `deploy/scripts/` is missing | Stop. Report the name. Do not improvise a shorter sequence. |
| `preflight-env.sh` lists names | Fill those names. Run `./scripts/preflight-env.sh` again. Do not start the fleet. |
| License rejected | Use the bundled pair from the release `.env.example`. Never substitute random hex. If that fails, ask for a newer complete release. |
| LLM errors or empty replies | Set `LLM_API_KEY` in `.env` or configure model `api_key` in Admin; `LLM_BASE_URL` when required. A mock or lab model is not a production model. |
| Branding still upstream | Re-run `./scripts/apply-whitelabel.sh "$WL_REPO"` only when doctor is clean. Do not PUT by hand. If it reports kept Admin edits, the operator decides whether to pass `--force-platform-settings`. |
| Persona sync: config path required, or `avatar_url` too short | The pack `avatar_url` must be non-empty. Re-run `apply-whitelabel.sh` (it passes `--config /pack/persona-pack.json --prune`). Do not invoke the sync with only `--dry-run`. |
| Admin login 200, platform-settings 401 | Gateway admin routes want the browser cookie. The script uses identity `:26101` for Bearer when the gateway is `localhost:26100`. Otherwise pass `--admin-api http://127.0.0.1:26101`. |
| Persona picker shows the full catalog | The apply script's persona sync did not apply. Read its log. Do not compose-merge a second overlay by hand. |

## Teardown

Confirm with the operator first.

```bash
./scripts/fleet.sh down
```

Add a volume wipe only when the operator agrees. This clone can stay.

## Hard rules

- Do not invent `DEPLOYMENT_LICENSE_KEY` or `DEPLOYMENT_LICENSE_CIPHER`. Do not invent `LLM_API_KEY`; leave empty unless the operator supplies one.
- No install stop for `LLM_API_KEY`. Run `./scripts/preflight-env.sh` after gen-secrets.
- Do not skip preflight.
- `./scripts/fleet.sh up -d` is the only start command.
- White-label is `./scripts/apply-whitelabel.sh "$WL_REPO"` after doctor is clean, then `finhub-verify`. Re-run it after every upgrade; it keeps copy and logo edited in Admin.
- Upgrades refresh the bundled license from the new release (`upgrade-offline-release.sh`).
- OAuth, email, finops-staff, honeytokens, and monitoring stay off unless asked. Do not enable unattended auto-act or closed-loop.
- Release README wins only on compose file names.
- Do not require `finhub-install-bundle.sh`.
- Do not ask for the tarball URL or the unpack directory. Do ask for the white-label clone path and whether to use seed branding before cloning or applying.

## Report back

- Release version, tarball URL, `DEPLOY_ROOT`, `WL_REPO`.
- Which contract commands ran, in order. Do not list install-bundle as missing. Name any `deploy/scripts` file that was missing.
- Human checklist: present or still waiting. Names only.
- `apply-whitelabel.sh`: admin URL, password file path and mode if it wrote one. Never the password.
- `finhub-verify`: Core Pass / Core Fail / other Pass / other N/A, and whether the gate passed.
- Opt-in features: enabled or left off.
