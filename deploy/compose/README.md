[English](./README.md) | [简体中文](./README.zh-CN.md) | [繁體中文](./README.zh-TW.md)

# Docker Compose overlays

White-label overlay files: persona pin, platform settings file mount, branding assets served at `/static/branding`. They are inputs to the release command, not a second start.

After `./scripts/doctor.sh` is clean, from the unpacked release:

```bash
./scripts/apply-whitelabel.sh "$WL_REPO"
```

That command mounts this overlay, syncs the persona pack, bootstraps the admin, PUTs platform settings, and uploads the logo. The only start command is `./scripts/fleet.sh up -d`. The compose file name comes from the unpacked release README.

Default example host for docs: **`hub.example.com`**.

## Durable execution profile (white-label default)

White-label enables the `durable-execution` and `finops-staff` (read-only) Compose profiles via `FLEET_COMPOSE_PROFILES` in `deploy/.env`, and turns on background work started from chat. `apply-whitelabel.sh` sets these defaults itself when they are unset (release 1.1.37 and older do not); [`deploy/durable-execution.env.example`](../durable-execution.env.example) is a reference copy that it does not read. Compose-only for Phase 1 — no Helm durable workload in this template. See [`docs/capabilities.md`](../../docs/capabilities.md#durable-execution).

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

When both services must read the same edited `config/services.yaml` (for example deployment feature flags), merge the optional overlay and restart **identity-service** and **orchestrator**:

```bash
# Compose file name: unpacked release README. Not a substitute for ./scripts/fleet.sh up -d.
docker compose -f <compose-file-from-release-readme> \
  -f deploy/compose/docker-compose.whitelabel.override.yml \
  -f deploy/compose/docker-compose.services-config.override.yml \
  up -d identity-service orchestrator
```

`WL_SERVICES_YAML_HOST_PATH` defaults to `./config/services.yaml` under the release root. Skip this `-f` file when you do not maintain a custom `services.yaml`.

## Optional finops-staff (release only)

Releases newer than 1.1.37 add the `finops-staff` profile from `apply-whitelabel.sh`. On 1.1.37 and older, this is not a start command: after `./scripts/fleet.sh up -d`, and only if the operator asked, use the compose file named in the unpacked release README with the `finops-staff` profile.

Start in **readonly**; supervised repair alerts and Slack webhooks are opt-in (empty webhook = no outbound calls). See [`skills/finhub-deploy/SKILL.md`](../../skills/finhub-deploy/SKILL.md).
