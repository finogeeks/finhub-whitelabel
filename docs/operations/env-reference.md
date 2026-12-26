[English](./env-reference.md) | [简体中文](./env-reference.zh-CN.md) | [繁體中文](./env-reference.zh-TW.md)

# Environment reference

Your release ships `.env.example`. Copy to `.env` via `init-env.sh`. **Never commit real values** to git or paste them in tickets.

Legend: **Auto** = `gen-secrets.sh` or `init-env.sh` fills when placeholder/empty; **Human** = operator; **Secret** = treat as credential; **Optional** = preflight does not require.

## Bootstrap flow

| Step | Script | Effect |
|------|--------|--------|
| 1 | `init-env.sh` | `.env` file, JWT PEM files, A2A key if missing, URL fixes for fleet |
| 2 | `gen-secrets.sh` | Machine secrets in `.env` |
| 3 | Operator | License, LLM, registry, public URLs |
| 4 | `preflight-env.sh` | Fail on remaining placeholders / missing license; on `<MIN_FEATURES_YAML_RELEASE>`+ also reject invalid `AUTH_MODE` and unknown/broken `config/features.yaml` keys, and warn on `oidc` |

## Auto-generated (`gen-secrets.sh`)

Replaced only when value is empty, known dev placeholder, or too short (per `env-secrets.ts`):

| Variable | Secret | Notes |
|----------|--------|-------|
| `VERIFY_CODE_SECRET` | Yes | min 32 bytes |
| `INTERNAL_SERVICE_TOKEN` | Yes | Shared with fleet internal API; finops-staff uses this for claw-fleet-manager |
| `OPEN_LOOP_WAKE_JWT_SECRET` | Yes | min 32 chars |
| `FINSAFE_AUTH_TOKEN` | Yes | |
| `USER_SECRETS_KEK` | Yes | base64 32-byte KEK |
| `OIDC_STATE_COOKIE_SECRET` | Yes | |
| `SESSION_COOKIE_SECRET` | Yes | |
| `INTERNAL_APPROVAL_RESOLVE_TOKEN` | Yes | When empty |
| `AI_INFRA_RS_CRON_INTERNAL_TOKEN` | Yes | Mirrors `INTERNAL_SERVICE_TOKEN` when empty |
| `SERVICE_API_KEYS` | Yes | Regenerates dev-style placeholder map |
| `A2A_DELEGATION_SIGNING_KEY` | Yes | Also ensured in `init-env.sh` / `fleet.sh` (≥32 bytes; existing kept) |
| `FINOPS_STAFF_GENERIC_WEBHOOK_HMAC_SECRET` | Yes | Only if key present and empty in `.env` |

**Optional finops tokens** (generated only when the key is **present** in `.env`, including commented stubs with `KEY=`):

| Variable | Secret |
|----------|--------|
| `FINOPS_STAFF_ALERT_WEBHOOK_TOKEN` | Yes |
| `FINOPS_STAFF_INTERNAL_API_TOKEN` | Yes |
| `FINOPS_STAFF_APPROVAL_WEBHOOK_TOKEN` | Yes |

Stdout after gen-secrets may list `Optional finops filled: …` (**names only**).

## Auto-generated (`init-env.sh`, not gen-secrets)

| Item | Secret | Notes |
|------|--------|-------|
| `JWT_PRIVATE_KEY`, `JWT_PUBLIC_KEY`, `IDP_PUBLIC_KEY` | Yes | PEM content inlined in `.env` from `identity-service/keys/` |
| Hermes defaults | No | e.g. `FINSAFE_SKIP_LOCAL_SERVER=0`, `HERMES_EXECUTION_POSTURE=confined` when missing |

## Human-required

| Variable | Secret | Notes |
|----------|--------|-------|
| `DEPLOYMENT_LICENSE_KEY` | Yes | Bundled in a default release (`# deployment-license-source=bundled` comment above it) — never generated |
| `DEPLOYMENT_LICENSE_CIPHER` | Yes | Same source as the key — never generated |

Missing or invalid license → identity-service refuses to start.

## Human-typical (production)

| Variable | Secret | Preflight |
|----------|--------|-----------|
| `LLM_API_KEY` | No | Optional (Admin model keys or `.env` for real inference; empty OK at install) |
| `CHATKIT_REGISTRY`, `CHATKIT_VERSION` | No | Image pull tags |
| `APP_URL`, cookie domains | No | Public browser URL |
| `ADMIN_EMAILS` | No | Bootstrap admins |

## Optional human (integrations)

| Variable | Secret | When |
|----------|--------|------|
| `TURNSTILE_SECRET`, `TURNSTILE_HOSTNAMES`, `TURNSTILE_SITEKEY` | Yes (secret) | Internet-facing registration |
| `FINOPS_STAFF_SLACK_WEBHOOK_URL` | Yes | Slack notifications |
| `FINOPS_STAFF_NOTIFY_MIN_SEVERITY` | No | Notify floor: `info`, `warning`, or `critical` (default `warning`; invalid or empty → `warning`) — see [finops-notifications](./finops-notifications.md) |
| Channel URLs/passwords | Yes | See [finops-notifications](./finops-notifications.md) — **not** minted by gen-secrets except optional HMAC secret above |

## Optional email channel (Reloop)

Off by default (Compose `email` profile on `docker-compose.prod.yml`; Helm `services.email-connector.enabled: false`). Full deploy: [email channel](./email-channel.md).

**email-connector** container:

| Variable | Secret | Required |
|----------|--------|----------|
| `DATABASE_URL` | Yes | Yes (`?schema=email`) |
| `PORT` | No | Default `26464` |
| `ORCHESTRATOR_URL` | No | Yes |
| `IDENTITY_SERVICE_URL` | No | Yes |
| `INTERNAL_SERVICE_TOKEN` | Yes | Yes (auto-generated above) |
| `EMAIL_CONNECTOR_TENANT_ID` | No | Optional |

Dev-only on connector (production uses Admin): `RELOOP_*`, `EMAIL_CONNECTOR_AGENT_MAILBOX_DOMAIN`, `EMAIL_CONNECTOR_*` aliases.

**Peers** (orchestrator does **not** take `EMAIL_CONNECTOR_URL`):

| Service | Variable | Compose | Helm |
|---------|----------|---------|------|
| identity-service | `EMAIL_CONNECTOR_URL` | Operator sets `http://chatkit-email-connector:26464` in `.env`; restart service | Chart injects `http://email-connector:26464` when `services.email-connector.enabled: true`; omitted when false |
| delivery | `EMAIL_CONNECTOR_URL`, optional `CONFIG_EMAIL_CONNECTOR_URL` | Operator sets in `.env`; restart service | Chart injects both URLs when connector enabled; omitted when false |

Do **not** set peer `EMAIL_CONNECTOR_*` in Helm `servicesEnv` — the chart owns those when the connector is enabled.

**Admin** → Channels → Email: `reloop_api_key`, `webhook_secret`, `domain_id`, `agent_mailbox_domain`, `api_base_url` (masked on GET/PUT).

## Feature flags and durable execution (`config/features.yaml` + `.env`)

> **Minimum release:** `config/features.yaml` is first supported in FinHub offline release **`<MIN_FEATURES_YAML_RELEASE>`** (see [`docs/tarball.md`](../tarball.md)). Earlier releases (such as `1.1.36` / `1.1.37`) do **not** ship or read `config/features.yaml`; on those older releases, control flags via `.env` (Compose) or `servicesEnv` (Helm).

On **`<MIN_FEATURES_YAML_RELEASE>`+**, shared runtime rollout and operator flags live in **`config/features.yaml`** (reference template: [`deploy/features.yaml.example`](../../deploy/features.yaml.example)). On Compose, do **not** add non-empty default flag assignments to `.env` — doing so locks `source: "env"` (`locked_by_env: true`) and masks YAML. On **Helm**, images bake the release `config/features.yaml` defaults (keep `configBundle.enabled: false`); the supported way to override a flag on Helm is setting its env var under **`servicesEnv.<service>`** in your site values file (omit flags kept at release defaults; see [`deploy/helm/README.md`](../../deploy/helm/README.md)).

- **Precedence:** explicit non-empty env override **>** `config/dev.yaml` (local dev only, `NODE_ENV !== "production"`) **>** `config/features.yaml` **>** legacy per-service YAML fallback **>** code default.
- **YAML 1.1 quoting rule:** always quote `"off"`, `"on"`, `"yes"`, and `"no"` enum strings in YAML.
- **`config/services.yaml` boundary:** `features.honeytokens` and `features.auth_fabric` (`enabled`, `mode`, `enforcement_proxy_enabled`) stay in `config/services.yaml`.
- **White-label Compose (`apply-whitelabel.sh`):** adds `durable-execution` (and `finops-staff` in `readonly`) to `FLEET_COMPOSE_PROFILES`, stamps `# whitelabel-defaults-applied: durable_execution` under `rollout.durable_execution:` in `${DEPLOY_ROOT}/config/features.yaml` and flips bare `managed_admission: false` / `dp_chat_start: false` to `true` unless `.env` explicitly opts out (`=0`/`false`/`no`/`off`), and sets `AI_INFRA_RS_DURABILITY_D1=1` in `.env` when unset for Rust FinClaw. On white-label sites `dp_chat_start: true` still applies to ag-ui-server, durable-execution, and identity-service; the orchestrator ignores both `config/features.yaml` and the shared `.env` line. Host MCP and turn-context binding enabled; orchestrator chat-turn routing prompt stays off by default in this release. Keep `# whitelabel-defaults-applied: durable_execution` when opting out in YAML so re-runs do not re-enable durable execution. See [`deploy/durable-execution.env.example`](../../deploy/durable-execution.env.example). Helm durable-execution workload: **not in this template** (Compose-only for Phase 1).
- **Offline upgrades (`upgrade-env.sh` + `upgrade-offline-release.sh`):** strips untouched legacy default flag lines from `.env` (`MIGRATE_FLAG <KEY>`) only when their normalized value matches the resulting effective `config/features.yaml` value, emits `RETIRED_FLAG <KEY> -> <replacement>` for non-default retired vars, and **never strips** `DURABLE_EXECUTION_MANAGED_ADMISSION`, `DURABLE_EXECUTION_DP_CHAT_START`, `FINCLAW_GUEST_FLAT_WORKSPACE`, or `PLATFORM_POOL_ISOLATION_READY`. `upgrade-offline-release.sh` three-way merges `config/features.yaml` against `config/.features.yaml.shipped`: untouched defaults adopt the new release (`UPDATE_DEFAULT`), customer edits carry forward (`CARRY_FEATURE`) together with the `# whitelabel-defaults-applied: durable_execution` marker, and a second upgrade run keeps post-upgrade edits (`KEEP_TARGET_EDIT`). If `config/.features.yaml.shipped` cannot be read, the merge reports `WARN_BASELINE_UNREADABLE` and does not adopt new defaults. `upgrade-env.sh` comments out `AUTH_MODE` lines that are not `mixed`, and `AGENT_MODE=emulated`, including `export` and leading-space forms, because those lines had no effect before (`COMMENTED_INERT_FLAG`); `doctor.sh` warns about both. `AUTH_MODE=local` is also commented out, and the site stays `mixed` as on main. After the upgrade, uncomment `AUTH_MODE=oidc` if you really use OIDC, or `AGENT_MODE=emulated` if you really use the emulated agent. Leave `AUTH_MODE=local` commented unless you intentionally want local-only login. `doctor.sh` queries `identity.identity_providers` for an enabled OIDC provider and stops the crash-loop warning when one exists; if it cannot check the database, the warning is conditional. Legacy per-service YAML edits migrate using the packed release Compose baseline and main's full precedence: a non-empty process env only when that deployment actually passed the variable, otherwise a non-empty Compose or Helm default that deployment injected, then the legacy file that reader mounted and consumed, then the default. The packed override mounts all of `./config` into ag-ui-server, identity-service, skill-service, and persona-service. When readers disagree, shared `config/features.yaml` keeps the unseen-reader main value and the upgrade writes per-service `CHATKIT_PIN_<SERVICE>_<ENV>` values (`PIN_SERVICE_ENV`). A documented env var beats a `CHATKIT_PIN_*` pin; editing `config/features.yaml` does not. Delete the pin to adopt the shared value. Other previously ignored Compose `.env` lines (`PUBLIC_REGISTRATION_ENABLED`, `CONVERSATION_LEASE_MODE`, `CONVERSATION_STORE_MULTI_TENANT`, `SESSION_RUNTIME_SWITCH`, `CLAW_CONTRACT_HANDSHAKE`) still report `NEWLY_ACTIVE_FLAG` when they now take effect. After editing `config/features.yaml`, recreate the stack with `./scripts/fleet.sh up -d --force-recreate`. **Upgraded white-label sites:** existing installs upgraded from pre-`features.yaml` releases already have `DURABLE_EXECUTION_MANAGED_ADMISSION=1` and `DURABLE_EXECUTION_DP_CHAT_START=1` in `.env`, which `upgrade-env.sh` keeps on purpose; because `.env` wins over `config/features.yaml`, a YAML opt-out (`false`) does nothing until you remove those lines from `.env` (letting YAML take over and unlocking `source: "yaml"`) or set them to `0`.

### Compose profile & rollout flags

| Variable (emergency `.env` override) | `config/features.yaml` path | Secret | Notes |
|--------------------------------------|-----------------------------|--------|-------|
| `FLEET_COMPOSE_PROFILES` | *(env-only)* | No | Comma-separated profiles; must include `durable-execution` for the coordinator stack |
| `DURABLE_EXECUTION_MANAGED_ADMISSION` | `rollout.durable_execution.managed_admission` | No | G1/G2 master managed admission (`true` after `apply-whitelabel.sh`; explicit `=0` in `.env` or `false` with `# whitelabel-defaults-applied: durable_execution` survives upgrades/re-applies) |
| `DURABLE_EXECUTION_DP_CHAT_START` | `rollout.durable_execution.dp_chat_start` | No | G3 (`chat-background-v1`; `true` after `apply-whitelabel.sh`). Applies to ag-ui-server, durable-execution, and identity-service. The orchestrator ignores both `config/features.yaml` and this shared `.env` line. Host MCP and turn-context binding enabled; orchestrator chat-turn routing prompt stays off by default in this release. Explicit `=0` in `.env` or `false` with `# whitelabel-defaults-applied: durable_execution` survives upgrades/re-applies |
| `OPEN_LOOP_PUBLICATION_EFFECT_KEYS` | `rollout.open_loop.publication_effect_keys` | No | G4 OpenLoop publication effect keys (default `false`) |
| `OPEN_LOOP_DURABLE_OUTBOX_HANDOFF` | `rollout.open_loop.durable_outbox_handoff` | No | G4 OpenLoop durable outbox handoff — keep `false` until outbox consumer is wired |
| `A2A_GATEWAY_DELEGATED_TASK_CONTROL` | `rollout.a2a_gateway.delegated_task_control` | No | G4 A2A delegated task control; requires `A2A_DELEGATED_TASK_STORE_PATH` when on |
| `A2A_DELEGATED_TASK_STORE_PATH` | *(env-only)* | No | Persistent file path inside the deployment host when A2A delegated control is on |
| `RESTATE_CRON_CUTOVER_PROTOCOL` | `rollout.claw_fleet.restate_cron_cutover_protocol` | No | **Deploy-only** cron cutover on claw-fleet-manager — not an Admin runtime toggle |
| `AI_INFRA_RS_DURABILITY_D1` / `D2` / `D3` | `rollout.finclaw.durability_d1` / `d2` / `d3` | No | Rust FinClaw durability gates (read from env; `apply-whitelabel.sh` sets `D1=1`, `D2`/`D3` stay off) |
| `CONVERSATION_LEASE_MODE` | `rollout.conversation_lease_mode` | No | M1 lease mode: `"off"` \| `"log_only"` \| `"enforce"` (default `"off"`; `"enforce"` refuses overlapping chat turns with HTTP 409 and defers overlapping wakes) |
| `SESSION_RUNTIME_SWITCH` | `rollout.conversation_store.session_runtime_switch` | No | Multi-runtime session switching (default `false`) |

### Key `operator` flags (source of truth: `config/features.yaml`)

| Variable (override) | `config/features.yaml` path | Default | Notes |
|---------------------|-----------------------------|---------|-------|
| `PROACTIVE_SUPER_AGENT_ENABLED` | `operator.proactive_super_agent.enabled` | `true` | Sole proactive master switch |
| `OPEN_LOOP_WAKE_WORKER` | `operator.open_loop.wake_worker_enabled` | `true` | Controls wake polling loop while OpenLoop HTTP routes stay available |
| `FINCLAW_GUEST_FLAT_WORKSPACE` | `operator.claw_fleet.finclaw_guest_flat_workspace` | `false` | Exempted runtime pin: Compose/Helm still inject `=1` into claw runtimes until FinClaw/Hermes flip binary defaults |
| `PLATFORM_POOL_ISOLATION_READY` | `operator.identity.platform_pool_isolation_ready` | `false` | Kept `false` in YAML so K8s clusters keep platform pool replicas at `0` unless opted in; Compose enables it via both `init-env.sh` and the Compose file default (`${PLATFORM_POOL_ISOLATION_READY:-1}`) |
| `CONVERSATION_STORE_MULTI_TENANT` | `operator.conversation_store.multi_tenant` | `false` | Single-tenant on local dev & Compose (matches `main`); Kubernetes/Helm sets `CONVERSATION_STORE_MULTI_TENANT=true` via `values.generated.yaml` |
| `MCP_UI_REQUIRE_MCP_SERVERS_ALLOWLIST` | `operator.ag_ui.require_mcp_servers_allowlist` | `false` | Kept `false` until `ag-ui-server` mounts runtime `mcp-servers.yaml` on Compose; Helm with `configBundle.enabled=true` mounts `mcp-servers.yaml` directly |
| `AUTH_MODE` | `operator.identity.auth_mode` | `"mixed"` | `"mixed"` \| `"local"` \| `"oidc"`. Preflight rejects any other `.env` value, including `export` and leading-space forms, and warns on `oidc` (needs an enabled OIDC provider in `identity.identity_providers`). Upgrade comments out a non-`mixed` line, including `export AUTH_MODE=...` and leading-space forms, because it had no effect before. `AUTH_MODE=local` is also commented out, and the site stays `mixed` as on main. Uncomment `AUTH_MODE=oidc` after the upgrade if you really use OIDC. `doctor.sh` warns about the commented line, and queries `identity.identity_providers` for an enabled OIDC provider when `AUTH_MODE=oidc` is active |
| `OAUTH_PROVIDER_ENABLED` | `operator.identity.oauth_provider_enabled` | `false` | Opt-in Identity OAuth provider kill switch ([`deploy/oauth-provider.env.example`](../../deploy/oauth-provider.env.example)) |
| `CLAW_CONTRACT_HANDSHAKE` | `operator.orchestrator.claw_contract_handshake` | `"warn"` | Host ↔ Claw handshake mode: `"off"` \| `"warn"` \| `"strict"` |

See [`deploy/features.yaml.example`](../../deploy/features.yaml.example) for the complete `operator` schema and [Durable execution](../capabilities.md#durable-execution).

## finops-staff documented defaults (customer posture)

Keep these in `.env` when enabling finops-staff:

```bash
FINOPS_STAFF_POLICY_MODE=readonly
FINOPS_STAFF_AUTO_ACT_DISABLED=true
FINOPS_STAFF_CLOSED_LOOP_ENABLED=false
```

Compose overlay (`${FINOPS_STAFF_AUTO_ACT_DISABLED:-true}` / `${FINOPS_STAFF_CLOSED_LOOP_ENABLED:-false}`) and Helm (`finopsStaff.autoActDisabled: true`, `finopsStaff.closedLoopEnabled: false`, always rendered into the pod unless overridden) match the table above. Verified at release semantics `cb3e6418`.

## finops-staff on Helm (auth and notify)

When using the release chart’s `finopsStaff` block, prefer **`finopsStaff.existingSecret`** over plain env for tokens. The chart reads keys via **`finopsStaff.secretKeys`** (defaults below). **`finopsStaff.createSecret.enabled: true`** is for dev/lab only (chart-rendered Secret). Set **`finopsStaff.notifyMinSeverity`** to `info`, `warning`, or `critical` (default `warning`) — same semantics as `FINOPS_STAFF_NOTIFY_MIN_SEVERITY` on compose.

| Helm value | Default secret key | Compose `.env` equivalent |
|------------|-------------------|---------------------------|
| `secretKeys.alertWebhookToken` | `alert_webhook_token` | `FINOPS_STAFF_ALERT_WEBHOOK_TOKEN` |
| `secretKeys.internalApiToken` | `internal_api_token` | `FINOPS_STAFF_INTERNAL_API_TOKEN` |
| `secretKeys.approvalWebhookToken` | `approval_webhook_token` | `FINOPS_STAFF_APPROVAL_WEBHOOK_TOKEN` |

Example overlays: [`deploy/helm/values-finops-staff-auth.example.yaml`](../../deploy/helm/values-finops-staff-auth.example.yaml). Wire Alertmanager with `bearer_token_file` from the same Secret — see [`deploy/helm/values-alertmanager-finops.example.yaml`](../../deploy/helm/values-alertmanager-finops.example.yaml) and [finops-staff](./finops-staff.md#helm-auth-secrets).

## JWT and license

- **JWT keys** — Files on disk + `.env`; rotate via re-run init/fleet key sync procedures in release docs.
- **License** — A default release ships a bundled pair in `.env.example`. Upgrades refresh it from the new release. This package does not ship a license generator.

Full stub list: `.env.example` section 11 (finops) in your release tree.
