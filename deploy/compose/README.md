[English](./README.md) | [简体中文](./README.zh-CN.md) | [繁體中文](./README.zh-TW.md)

# Docker Compose overlays

White-label overlay files: persona pin, platform settings file mount, branding assets served at `/static/branding`. They are inputs to the release command, not a second start.

After `./scripts/doctor.sh` is clean, from the unpacked release:

```bash
./scripts/apply-whitelabel.sh "$WL_REPO"
```

That command mounts this overlay, syncs the persona pack, bootstraps the admin, PUTs platform settings, and uploads the logo. The only start command is `./scripts/fleet.sh up -d`. The compose file name comes from the unpacked release README.

Default example host for docs: **`hub.example.com`**.

## Durable execution profile & `config/features.yaml` (white-label default)

White-label enables the `durable-execution` Compose profile via `FLEET_COMPOSE_PROFILES` in `deploy/.env` ([`deploy/durable-execution.env.example`](../durable-execution.env.example)). Starting in offline release **`<MIN_FEATURES_YAML_RELEASE>`** (earlier releases such as `1.1.36` / `1.1.37` do not ship `config/features.yaml` and read `.env` instead), `apply-whitelabel.sh` stamps `# whitelabel-defaults-applied: durable_execution` under `rollout.durable_execution:` in `${DEPLOY_ROOT}/config/features.yaml` and flips bare `managed_admission: false` / `dp_chat_start: false` to `true` (unless `.env` sets `=0`/`false`/`no`/`off`; reference schema in [`deploy/features.yaml.example`](../features.yaml.example)), and sets `AI_INFRA_RS_DURABILITY_D1=1` in `.env` when unset, without locking routine flag defaults in `.env`. On white-label sites `dp_chat_start: true` still applies to ag-ui-server, durable-execution, and identity-service; the orchestrator ignores both `config/features.yaml` and the shared `.env` line. Host MCP and turn-context binding enabled; orchestrator chat-turn routing prompt stays off by default in this release. Keep the `# whitelabel-defaults-applied: durable_execution` marker comment if you opt out in YAML so re-running `apply-whitelabel.sh` does not flip `false` back to `true` (on upgraded white-label sites, also remove `DURABLE_EXECUTION_MANAGED_ADMISSION=1` / `DURABLE_EXECUTION_DP_CHAT_START=1` from `.env` or set them to `0`, because `.env` wins). After `apply-whitelabel.sh`, run `./scripts/fleet.sh up -d --force-recreate` and then recreate tenant claws so `AI_INFRA_RS_DURABILITY_D1` reaches them (after a single-flag edit in `config/features.yaml`, run `./scripts/fleet.sh up -d --force-recreate` or name every service that reads that flag). Precedence is `env override > config/dev.yaml (dev only) > config/features.yaml > legacy per-service YAML fallback > code default`. Compose-only for Phase 1 — no Helm durable workload in this template. See [`docs/capabilities.md`](../../docs/capabilities.md#durable-execution).

## Files

| File | Role |
|------|------|
| `docker-compose.whitelabel.override.yml` | Persona pin, platform settings mount, **`api-gateway`** branding assets at `/usr/share/nginx/html/static/branding` (URL `/static/branding`) |
| `docker-compose.services-config.override.yml` | Optional `config/services.yaml` at `/app/config/services.yaml` on **identity-service** and **orchestrator** (merge only when you edit that file) |

## Environment paths

```bash
export WL_PERSONA_PACK_HOST_PATH=/path/to/finhub-whitelabel/persona-templates.json
export WL_PLATFORM_SETTINGS_HOST_PATH=/path/to/finhub-whitelabel/branding/platform-settings.json
export WL_BRANDING_ASSETS_HOST_PATH=/path/to/finhub-whitelabel/branding/assets
export WL_SERVICES_YAML_HOST_PATH=/path/to/your-release/config/services.yaml   # optional services-config overlay only
```

`apply-whitelabel.sh` sets these for the mount. For persona sync, the release may also read `PERSONA_TEMPLATE_PACK_HOST_PATH` — same pack file.

Do not run `docker compose up` as the white-label step or as the start command. What the PUT stores (`product_name` and `login_hero` only) and why the logo is a separate upload inside the script: [`docs/admin-and-whitelabel.md`](../../docs/admin-and-whitelabel.md). What the persona pin does: [`docs/persona-pack-pin.md`](../../docs/persona-pack-pin.md).

## Optional `services.yaml` (identity + orchestrator)

When both services must read the same edited `config/services.yaml` (service discovery plus `features.honeytokens` and `features.auth_fabric`; other runtime flags live in `config/features.yaml`), merge the optional overlay and restart **identity-service** and **orchestrator**:

```bash
# Compose file name: unpacked release README. Not a substitute for ./scripts/fleet.sh up -d.
docker compose -f <compose-file-from-release-readme> \
  -f deploy/compose/docker-compose.whitelabel.override.yml \
  -f deploy/compose/docker-compose.services-config.override.yml \
  up -d identity-service orchestrator
```

`WL_SERVICES_YAML_HOST_PATH` defaults to `./config/services.yaml` under the release root. Skip this `-f` file when you do not maintain a custom `services.yaml`.

## Optional finops-staff (release only)

This is not a start command. After `./scripts/fleet.sh up -d`, and only if the operator asked, use the compose file named in the unpacked release README with the `finops-staff` profile.

Start in **readonly**; supervised repair alerts and Slack webhooks are opt-in (empty webhook = no outbound calls). See [`skills/finhub-deploy/SKILL.md`](../../skills/finhub-deploy/SKILL.md).
