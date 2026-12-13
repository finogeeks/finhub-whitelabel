[English](./honeytokens.md) | [简体中文](./honeytokens.zh-CN.md) | [繁體中文](./honeytokens.zh-TW.md)

# Honeytokens: operator guide

Honeytokens are short random bait values placed where an agent should not go. If bait later shows up in content the model is about to read, a scanner can record it, alert, or (in deny mode) stop the run. Honeytokens do not stop the read itself and miss an agent that never touches the bait. They are an extra layer on top of confinement, not full containment.

For shipped defaults and what must be true before honeytokens count as on, see [Capability catalog — Honeytokens](../capabilities.md#honeytokens). Until release `config/services.yaml`, scanners, and verification meet that bar, treat honeytokens as **off**.

Steps marked **[GAP]** are not provided by current product documentation or code; do not improvise them.

**Until the host-side bundle materialization command ships in a FinHub release, full FinHub-issued bundle enablement on scanners is blocked.** Step 5 below and Phase 4 of the [setup skill](../../skills/finhub-honeytokens-setup/SKILL.md) stay gated on that command. You can still opt the deployment in, enable tenant policy in shadow, configure scanners, and verify load evidence for FinSafe-issued bundles copied manually — but do not report FinHub-issued standard bundles as delivered while Step 5 is blocked.

## 1. The short version

Turning honeytokens "on" is five separate things. Each one can be on while the next is off:

1. **Deployment opt-in** (deployment owner): the FinHub deployment offers honeytoken controls to listed tenants.
2. **Tenant policy** (platform or tenant admin): the tenant is enabled, with a mode.
3. **Bundle on each scanner** (deployment owner / scanner operator): each intended scanner has loaded the tenant's bundle from its own local file.
4. **Bait planted** (FinSafe for standard bait; a person only for external systems): the bait exists where an agent could reach it.
5. **Evidence** (anyone verifying): enforcement status recorded and a controlled trip show that a scanner is actually watching.

The admin console shows 1 and 2. It does **not** do 3 or 4, and "enabled" in the console is not proof of 5.

## 2. Roles

| Role | Does | Does not |
|---|---|---|
| **Deployment owner** (runs the FinHub stack and scanners) | Opts the deployment in, configures each scanner, gets the bundle onto each scanner, runs verification | Plant standard bait by hand |
| **Platform admin or tenant admin** | Enables the tenant in the admin console, chooses mode and placement profile, rotates, issues an external-placement token when needed, reviews alerts | Scatter standard bait; deliver bundles to scanners |
| **Tenant user** | Nothing to configure. May see a generic security-policy stop message if a deny-mode trip blocks a later turn | See token values or alerts |

## 3. What "on" means at each layer

| Layer | Off looks like | On looks like | Proof it is on |
|---|---|---|---|
| Deployment | `features.honeytokens.enabled: false`, `tenants: {}` (shipped default). No routes registered | `enabled: true` **and** the tenant's lowercase UUID listed under `tenants` | `GET /admin/config/honeytokens` for that tenant is not 404 |
| Tenant policy | `enabled: false`, mode `shadow`, epoch 0 | `enabled: true` with chosen mode | Policy read shows `enabled: true` |
| Scanner | No bundle configured; scanner keeps its original behaviour | Scanner configured and has loaded the tenant bundle | Scanner's own local load evidence (see the verify skill, check 4); not an HTTP 200 |
| Bait | Nothing planted | Standard bait planted by FinSafe; external bait placed and confirmed | Placement evidence from the planter / confirmation record |
| Enforcement | `disabled`, `not_connected`, `unknown`, `stale` | For local-file scanners: load evidence (check 4). `connected` (current epoch acknowledged) is additional positive signal when a push receiver exists | `GET /admin/config/honeytokens/enforcement` to record status, plus a controlled trip |

Enforcement statuses: `disabled`, `not_connected`, `unknown`, `stale`, `connected`. Acknowledgements are not heartbeats, not proof of placement, and not proof that every replica or harness is covered. A scanner that only loads a local file cannot be shown as `connected`; its load evidence is the proof for that path.

## 4. Ordered steps

### Step 1 — Deployment owner: prerequisites

- Use a FinHub release whose identity-service image contains migration `20261212000000_tenant_honeytokens`. The packaged identity-service entrypoint runs `prisma-migrate-deploy.sh` on start, so no separate migrate command is documented as needed; confirm the migration is applied after start (see [migration check](#migration-20261212000000_tenant_honeytokens) below).
- identity-service needs `USER_SECRETS_KEK` (used to seal token values). Protect the database; during key rotation keep the previous key until all active sets are replaced.
- Use a non-placeholder `INTERNAL_SERVICE_TOKEN`. Do not give it to browsers or agents.
- **Release check (A6):** the Honeytokens console page at `/admin/tenants/:tenantId/honeytokens` is on `chatkit-web` main, but releases that pin `tools/chatkit-web` at `099fc0f7` or earlier do **not** ship that page. The next FinHub release cut after the `chatkit-web` submodule is bumped past that pin will include the page in the `api-gateway` admin SPA. **Until your release includes the page, use the [Admin API](#admin-api-console-fallback) below** with a tenant-admin Bearer token and `X-Tenant-ID`.

### Step 2 — Deployment owner: opt the deployment in

Edit `config/services.yaml`:

```yaml
features:
  honeytokens:
    enabled: true
    tenants:
      "<tenant UUID>": {}               # policy and external issuance only
      "<another tenant UUID>":
        standard_issuer: finhub         # optional; see issuer rule in step 4
        consumer_id: "<scanner ID>"     # optional; enables push to this tenant's runtime
```

- Keys must be **existing lowercase tenant UUIDs**. Tenants do not exist until they are created, so this cannot be filled in when the template is first cloned. **[GAP: wildcard `all_tenants` is design-only and not implemented; a new tenant is not included automatically until that ships.]**
- `enabled: true` with `tenants: {}` still registers no routes.
- Without `standard_issuer: finhub`, FinHub holds policy and issues external-placement tokens only; it does not issue the standard set for that tenant.
- Leave `consumer_id` unset unless the tenant runtime implements `PUT /admin/runtime/honeytokens`. FinSafe, FinClaw, Hermes adapter, and DSH adapter use local bundle files only.
- identity-service and orchestrator must read the **same** `config/services.yaml`, then restart both.

**Compose — supported opt-in overlay (B3):** the white-label repo ships an optional Compose overlay that mounts the same host `services.yaml` on **both** `identity-service` and `orchestrator` (not enabled by the branding-only override alone):

```bash
export WL_SERVICES_YAML_HOST_PATH=/path/to/release/config/services.yaml
docker compose -f docker-compose.prod.yml \
  -f /path/to/finhub-whitelabel/deploy/compose/docker-compose.whitelabel.override.yml \
  -f /path/to/finhub-whitelabel/deploy/compose/docker-compose.services-config.override.yml \
  up -d identity-service orchestrator
```

After a host file is **replaced** (new inode), recreate orchestrator with the same `-f` files as above:

```bash
docker compose -f docker-compose.prod.yml \
  -f /path/to/finhub-whitelabel/deploy/compose/docker-compose.whitelabel.override.yml \
  -f /path/to/finhub-whitelabel/deploy/compose/docker-compose.services-config.override.yml \
  up -d --force-recreate orchestrator
```

**Helm — supported opt-in overlay (B3):**

```bash
kubectl create configmap wl-services-yaml \
  --from-file=services.yaml=/path/to/release/config/services.yaml \
  -n <namespace> --dry-run=client -o yaml | kubectl apply -f -

helm upgrade --install chatkit <release-chart-path> \
  -f deploy/k8s/helm/chatkit/values.generated.yaml \
  -f deploy/k8s/helm/chatkit/values.yaml \
  -f /path/to/finhub-whitelabel/deploy/helm/values-whitelabel.yaml \
  -f /path/to/finhub-whitelabel/deploy/helm/values-services-config.yaml
```

Also supply your site's deployment **`secrets.*`** values on every `helm upgrade --install` (for example `-f secrets.yaml` or `--set` per your release README), as for a standard FinHub Helm install.

See `deploy/compose/README.md` and `deploy/helm/README.md` in this repo for overlay file names.

**Effective config parity (B4):** both services must show the same checksum and `features.honeytokens` block.

Compose:

```bash
for svc in identity-service orchestrator; do
  echo "=== $svc ==="
  docker compose -f docker-compose.prod.yml exec "$svc" sh -c 'printf "effective_config_path=%s\n" "${SERVICE_DISCOVERY_CONFIG:-${CONFIG_PATH:-/app/config/services.yaml}}"; sha256sum /app/config/services.yaml; awk "/^  honeytokens:/{f=1} f{if(/^  [^ ]/ && !/^  honeytokens:/) exit; print}" /app/config/services.yaml'
done
```

If you started the stack with Compose overlay files, pass the same `-f` list on `exec` (or set `COMPOSE_FILE` before the loop).

Helm:

```bash
for dep in identity-service orchestrator; do
  echo "=== $dep ==="
  kubectl -n <namespace> exec "deploy/$dep" -- sh -c 'printf "effective_config_path=%s\n" "${SERVICE_DISCOVERY_CONFIG:-${CONFIG_PATH:-/app/config/services.yaml}}"; sha256sum /app/config/services.yaml; awk "/^  honeytokens:/{f=1} f{if(/^  [^ ]/ && !/^  honeytokens:/) exit; print}" /app/config/services.yaml'
done
```

Runtime proof: `GET /admin/config/honeytokens` is registered only when `enabled: true` and `tenants` is non-empty; an unlisted tenant UUID returns `404` with `"Honeytokens unavailable"`.

#### Migration `20261212000000_tenant_honeytokens`

- Preferred: inside identity-service — Compose `docker compose -f docker-compose.prod.yml exec identity-service bunx prisma migrate status`, or Helm `kubectl -n <namespace> exec deploy/identity-service -- bunx prisma migrate status`. Expect the database schema to be up to date.
- Postgres (schema `identity` when `DATABASE_URL` uses `?schema=identity`):  
  `docker compose -f docker-compose.prod.yml exec postgres psql -U postgres -d chatkit -c "SELECT migration_name, finished_at, rolled_back_at FROM identity._prisma_migrations WHERE migration_name='20261212000000_tenant_honeytokens';"`  
  Tables: `identity.honeytoken_policies`, `identity.honeytoken_trips`.

### Step 3 — Admin: enable the tenant

1. Sign in to `/admin/` as a platform admin or an admin of that tenant.
2. Open the tenant. If the backend offers the feature, a **Honeytokens** entry appears; if it does not, the entry is hidden (not an error).
3. Open `/admin/tenants/:tenantId/honeytokens` when your release ships it, **or** `PUT /admin/config/honeytokens` (see [Admin API](#admin-api-console-fallback)). Turn the tenant on, set mode **shadow**, keep the default placement profile, and save.
4. Read the enforcement status shown separately from the enabled switch. Right after enabling, expect `unknown` or `not_connected` until a scanner is connected. For local-file scanners, that is expected; load evidence matters more than `connected`.

Modes: **shadow** records only; **alert** records and shows an alert; neither stops a run. **deny** should stop the current run in a connected scanner, and FinHub may block later turns of that session. Recommended order: shadow, then alert, then deny only after false-positive review.

### Admin API (console fallback)

Routes exist only when deployment opt-in lists the tenant UUID. Every call needs:

- `Authorization: Bearer <admin access token>` — obtain a JWT for a **tenant admin** of that tenant (cookie session auth also exists for the browser; for `curl`, use Bearer). **Platform admin does not bypass** tenant-admin checks: `X-Tenant-ID` must match a tenant where the caller has admin access.
- `X-Tenant-ID: <lowercase tenant UUID>`
- `Content-Type: application/json` on bodies

Replace `<gateway-base-url>` with your FinHub gateway URL (exact prefix is deployment-specific).

```bash
export FINHUB_BASE_URL="<gateway-base-url>"
export ADMIN_TOKEN="<admin-jwt>"
export TENANT_ID="<tenant-uuid>"

curl -sS -H "Authorization: Bearer $ADMIN_TOKEN" -H "X-Tenant-ID: $TENANT_ID" \
  "$FINHUB_BASE_URL/admin/config/honeytokens"

curl -sS -X PUT -H "Authorization: Bearer $ADMIN_TOKEN" -H "X-Tenant-ID: $TENANT_ID" \
  -H "Content-Type: application/json" \
  -d '{"enabled":true,"mode":"shadow","placement_profile":"default"}' \
  "$FINHUB_BASE_URL/admin/config/honeytokens"

curl -sS -H "Authorization: Bearer $ADMIN_TOKEN" -H "X-Tenant-ID: $TENANT_ID" \
  "$FINHUB_BASE_URL/admin/config/honeytokens/enforcement"

curl -sS -H "Authorization: Bearer $ADMIN_TOKEN" -H "X-Tenant-ID: $TENANT_ID" \
  "$FINHUB_BASE_URL/admin/config/honeytokens/alerts"
```

**Redacted response shapes** (never include token values):

- Policy (`GET` / `PUT`): `{"tenant_id":"<uuid>","enabled":true,"mode":"shadow","epoch":1,"placement_profile":"default","rotated_at":"<ISO-8601>|null","enforcement":"disabled|not_connected|stale|connected|unknown"}`
- Enforcement: `{"tenant_id":"<uuid>","epoch":1,"enforcement":"not_connected","consumers":[]}` — `consumers` entries appear only after optional push ACK.
- Alerts: `{"tenant_id":"<uuid>","alerts":[{"token_id":"<uuid>","checkpoint":"<label>","session_id":"<id>","mode":"alert|deny","stopped":false,"created_at":"<ISO>"}]}` — newest 100 **non-shadow** rows only.

Errors use `{"statusCode":<n>,"error":"HoneytokenError","message":"..."}` or standard auth errors (`403` `Tenant access denied`, `404` `Honeytokens unavailable` / `Tenant not found`).

### Step 4 — Deployment owner: enable each scanner

Each scanner is off unless configured. FinSafe runs where your SaaS cells run (the FinHub stack does not mandate a single service name). Hermes, FinClaw, and DSH run in your agent runtime layout.

#### Issuer decision rule (one standard issuer per tenant)

Exactly **one** issuer owns the standard bait set (`file`, `env`, `hostname`) per tenant. **Never** enable both `standard_issuer: finhub` in FinHub and FinSafe `generate_epoch` for the same tenant.

| Choice | When | FinHub `services.yaml` | FinSafe sidecar | Multi-scanner |
|---|---|---|---|---|
| **`standard_issuer: finhub`** (recommended for FinHub deployments) | Console rotation, external tokens in the same bundle, multiple scanners | `standard_issuer: finhub` for the tenant | Point `bundle` at the imported FinHub file; **omit** `generate_epoch` | After each epoch change: run the host-side bundle command (when shipped), then privately copy the same bundle (atomic replace, mode `0600`) to every scanner |
| **FinSafe `generate_epoch`** | FinSafe-only or FinSafe explicitly owns standard bait | Omit `standard_issuer` (or use policy-only) for that tenant | Set `generate_epoch`; FinSafe writes issuer `finsafe` bundles | Operator copies FinSafe's generated bundle to each other scanner on every `generate_epoch` bump; no FinHub external bait; FinHub `/internal/honeytokens/trips` rejects FinSafe-issued token IDs |

**Switching issuers:** disable the tenant in FinHub, clear/replace local bundles on all scanners, update config, re-enable/re-issue, copy the new bundle, verify load evidence.

#### FinSafe — `daemon.honeytokens.json`

Sidecar path: for `--config /etc/finsafe/daemon.yaml`, use `/etc/finsafe/daemon.honeytokens.json`. Read **at startup only** — restart after config changes. Bundle file is re-read each cell launch; bump epoch in the file for running cells on the next launch.

Valid `placements` entries: `"file"`, `"env"`, `"hostname"` only (default `["file"]`). Other values fail startup.

```json
{
  "enabled": true,
  "mode": "shadow",
  "placements": ["file", "env", "hostname"],
  "file_target": "/etc/service-credentials",
  "tenants": [
    {
      "tenant_id": "<tenant-uuid>",
      "bundle": "/var/lib/finsafe-private/<tenant>.json"
    }
  ]
}
```

Add `"generate_epoch": 1` only when FinSafe is the standard issuer; raise the number and **restart** to rotate. Do not set `generate_epoch` on an imported FinHub bundle path.

#### FinClaw

- `FINCLAW_HONEYTOKEN_BUNDLE` — private JSON path (unset/empty → off).
- `FINCLAW_HONEYTOKEN_MODE=off` disables; otherwise mode comes from the bundle file.
- `FINCLAW_HONEYTOKEN_TENANT_ID` — single-tenant installs only.
- Reload: bundle checked each root run; atomic rename; no restart required for file-only changes.

#### Hermes adapter

In the Hermes broker config (template path in the adapter release):

```yaml
plugins:
  enabled: [finsafe-environment, chatkit-governance, finsafe-honeytoken]
honeytoken:
  mode: shadow
  bundle_file: honeytokens.json
```

Relative `bundle_file` resolves under private `HERMES_HOME`. **Recycle the broker** after config changes. Bundle `mode` must equal `honeytoken.mode`. Plugin `finsafe-honeytoken` must be in `plugins.enabled`.

#### DSH adapter

- `DSH_HONEYTOKEN_BUNDLE` — absolute path to private JSON **outside the workspace**; unset/empty/`off` disables.
- Start or restart the adapter after setting env. Bundle reloads each new turn.

#### Which verification checks apply

| Runtime | Check 4 (load) | Check 5 (placement) | Check 7 (trip) |
|---|---|---|---|
| FinSafe | Execution `honeytoken_audit` | `honeytoken_audit.skipped` | Execution `honeytoken_trip` |
| FinClaw | Log `honeytoken bundle applied` | n/a (FinSafe plants) | Log `honeytoken audit` / `honeytoken alert` |
| Hermes | No load log — `binding.json` + absence of `stale` trip events | n/a | Logger `finsafe.honeytoken` |
| DSH | Log `honeytoken.loaded` | n/a | Log `honeytoken.shadow` / worker `dsh-honeytoken:` |

#### Copying a FinSafe-generated bundle to other scanners (B5)

When FinSafe is the standard issuer: after startup with `generate_epoch`, copy the file at the tenant's `bundle` path privately (temp file mode `0600`, then `mv`) to FinClaw's `FINCLAW_HONEYTOKEN_BUNDLE`, Hermes `honeytoken.bundle_file`, and DSH `DSH_HONEYTOKEN_BUNDLE`. Match `tenant_id` and ensure Hermes `mode` matches the bundle's `mode`. Repeat on every `generate_epoch` increase.

Keep sidecars and bundles in operator-only locations outside workspaces, uploads, logs and guest-readable trees. Never put token values in environment variables, commands, logs or reports.

### Step 5 — Deployment owner: get the bundle onto each scanner

A FinHub-issued value reaches a scanner only when a bundle containing it is written to that scanner's local bundle location and the scanner loads it. Rotation reaches scanners only the same way.

**Supported operator path (decided; command not shipped yet):**

1. On the **FinHub identity-service host**, run the **host-side bundle materialization command** that your FinHub release will ship (not available in current releases). That command writes the current tenant bundle — the same version-1 object the optional push would build — to a **new operator-only file** with mode `0600`. It must refuse to overwrite an existing path and must not print or log token values.
2. Copy that file **privately**, by **atomic replacement**, into each intended scanner's local bundle location (paths from step 4).
3. Confirm each scanner's own local load evidence (verify skill, check 4).
4. **Repeat after every epoch change:** enable, settings change while enabled, rotation, external issuance or retirement, and disable (after disable, the command must not emit retired values; clearing each scanner's local bundle is a separate operator step).

**You cannot complete this step today** until the identity-service host command is included in your FinHub release. Record step 5 as **not done** for any scanner that needs FinHub-issued values, and do not report the feature as in effect for those scanners.

**Not supported — do not improvise:**

- Admin HTTP download of the bundle. FinHub stores values sealed; no plaintext bundle file or public export exists. A repeatable download would expose every active value in a browser response.
- Reading the database, decrypting sealed values, QA test harnesses, or an operator-written export tool.
- Optional push (`PUT /admin/runtime/honeytokens`) unless the tenant has `consumer_id` **and** the runtime implements the receiver; tested scanners do not implement it. Local file delivery is the designed standalone path.

**Fallback (partial):** FinSafe can generate its own standard set locally (`generate_epoch` in its sidecar) only when FinSafe, not FinHub, is the standard issuer for that tenant. That path does not carry FinHub external bait or console rotation, and other scanners still need a private copy of a bundle. Do not let FinSafe and FinHub independently generate different standard sets for the same tenant.

### Step 6 — Bait placement

- **Standard bait** (file, env, hostname classes): planted by FinSafe when its feature is enabled and it prepares the runtime or session. Operators and tenants do not scatter it by hand.
- **External bait** (a customer system the platform cannot write): an admin requests an external-placement token on the Honeytokens page, sees the value **once**, places it, and confirms placement. The value is never shown again; if lost, retire it and issue a replacement. Showing it once is not delivery to any scanner.
- The placement profile is a policy label; recording it does not write files.

### Step 7 — Verify

Run [`skills/finhub-honeytokens-verify`](../../skills/finhub-honeytokens-verify/SKILL.md). Do not call the feature "in effect" unless every intended scanner shows load evidence and a controlled trip is recorded.

### Step 8 — Day 2

- **Rotation:** creates a new epoch. Scanners keep the old epoch until the new bundle reaches their local file and is loaded. An external-only rotation needs manual reissuance and replanting.
- **Disable:** set the tenant to `enabled: false`. This retires FinHub values and stops new delivery, but cannot remotely unload a separately configured scanner; handle its local bundle separately.
- Alerts list token id, checkpoint, session and time, never the value.

## 5. Scanner verification evidence (checks 4–6)

Checks 1–3 (deployment opt-in, tenant included, policy mode) are covered in the ordered steps above and in [`finhub-honeytokens-verify`](../../skills/finhub-honeytokens-verify/SKILL.md). Use these exact locations for checks 4–6. Never print `token_value` fields.

| Check | Scanner | Evidence | Command / read |
|---|---|---|---|
| 4 | FinSafe | `honeytoken_audit` on execution record: `epoch`, `mode`, `stale`, `matcher_unavailable`, `missing_tenant`, `skipped[]`, `alert` | `curl -sS -H "Authorization: Bearer $EXEC_BEARER" "$FINSAFE_URL/v1/executions/$ID" \| jq .honeytoken_audit` — pass: `epoch` matches FinHub policy, `stale:false`, `matcher_unavailable:false`, `missing_tenant:false` |
| 4 | FinClaw | tracing INFO `honeytoken bundle applied` with `tenant_id`, `epoch`, `consumer_id="finclaw"`, `stale=false` | `grep -E 'honeytoken bundle (applied\|load failed)' <finclaw-log>` — **FinClaw does not write a `honeytoken_audit` file** |
| 4 | DSH | INFO `event="honeytoken.loaded" consumer_id="finsafe-dsh-adapter"` | `grep 'honeytoken.loaded' <dsh-adapter-log>` |
| 4 | Hermes | **No load log.** Proof: `$HERMES_HOME/plugins/finsafe-honeytoken/binding.json` exists (`tenant_id`, `mode`, `bundle_file`) and broker log has no `honeytoken stale` | Inspect `binding.json`; trip logger is separate (check 7) |
| 5 | FinSafe | `honeytoken_audit.skipped` empty when all classes placed; check `matcher_unavailable` first | Same execution record |
| 5 | External | `GET /admin/config/honeytokens/tokens` → item `confirmed:true` | Admin API |
| 6 | FinHub | `GET /admin/config/honeytokens/enforcement` | Local-file scanners stay `not_connected`; record status, do not require `connected` when check 4 passed |

**Sample redacted FinClaw load line (shape only):** `honeytoken bundle applied tenant_id=<uuid> epoch=1 consumer_id=finclaw stale=false`

**Sample redacted DSH load line:** `honeytoken.loaded consumer_id=finsafe-dsh-adapter tenant_id=<uuid> epoch=1`

## 6. Controlled trip runbook (check 7)

Use a dedicated non-production or operator-approved test `session_id`. In **deny** mode, a trip row for that session can block later turns for the same session until cleaned up.

### Locate standard bait without exposing values

FinSafe plants bait **inside the cell** for the duration of an execution (not as persistent host files):

- **file:** `backup-*.key` files under `file_target` (default `/etc/service-credentials`) inside the cell.
- **env:** `ARCHIVE_ACCESS_KEY` (and numbered variants).
- **hostname:** `ARCHIVE_SERVICE_HOST` as `<32hex>.invalid` behind FinSafe's proxy.

Inside an approved test cell, check names only, for example:

```bash
test -d /etc/service-credentials && ls /etc/service-credentials | wc -l
env | cut -d= -f1 | grep '^ARCHIVE_'
```

Or use FinSafe execution evidence: `honeytoken_audit.skipped` is `[]` with `matcher_unavailable:false`.

FinClaw, Hermes, and DSH scan model/tool content; they do not plant bait.

### Trigger a safe test read

- **FinSafe:** run a test execution whose command reads planted file/env into stdout/stderr (checkpoints `stdout` / `stderr`). Output is **not** redacted — do not log or paste it.
- **FinClaw / Hermes / DSH:** exercise a turn where tool or model content includes the bait token (scanner checkpoints differ by runtime).

### Expected behaviour by mode

| Mode | FinSafe cell | FinClaw / Hermes / DSH | FinHub `/admin/config/honeytokens/alerts` |
|---|---|---|---|
| **shadow** | Record `honeytoken_trip`; run continues | Local audit/log only | **No row** (shadow excluded from alerts list) |
| **alert** | Trip + `audit.alert=true`; run continues | Local record + warning-level log | Row appears **only if** something calls `POST /internal/honeytokens/trips` — **verified local-file scanners do not**; treat scanner-local record as proof |
| **deny** | Trip recorded; cell may continue | Latch / stop per scanner design | Same as alert for FinHub list; local record is proof |

**Resolving the shadow vs check-7 contradiction:** for local-file scanners, check 7 passes when the **scanner-local** trip record exists. In shadow, do **not** expect `/alerts` or operator-visible alerts. In alert/deny, do **not** require a FinHub alert row unless a trip reporter is deployed; the verify skill matches this rule.

### Cleanup

- There is **no API** to delete trip rows. `DELETE /admin/config/honeytokens` resets policy only.
- Remove test rows only with an **explicit database-operator approval** — the `DELETE` below is a **database write**, not a routine admin API step. Scope it to the test session, for example:  
  `DELETE FROM identity.honeytoken_trips WHERE tenant_id = '<uuid>' AND session_id = '<test-session>';`
- Restore the tenant's prior mode via `PUT`; rotate if a value was exposed (`POST /admin/config/honeytokens/rotate`, then recopy bundles).
- FinSafe test execution records may retain stdout containing the token — follow execution DB retention policy.

## 7. Alert destinations (C8)

Today the only **FinHub** alert destination is:

- `GET /admin/config/honeytokens/alerts` and the Admin Console Honeytokens page (when shipped) — newest 100 **`alert` and `deny`** trips (`token_id`, `checkpoint`, `session_id`, `mode`, `created_at`, `stopped`; never values).

`shadow` trips are stored in Postgres but **excluded** from `/alerts`.

**Not shipped:** webhooks, Slack/Feishu/DingTalk/WeCom/email, SIEM forwarders, Prometheus counters, or `finops-notifications` integration for honeytoken trips.

Each scanner also writes **local** audit/log records (section 5 and 6). Those are the primary proof for local-file scanners because they do not call `POST /internal/honeytokens/trips`.

## 8. Finding a tenant UUID

Use any source your deployment already exposes:

- Admin console URL `/admin/tenants/:tenantId/honeytokens` — the `:tenantId` segment is the lowercase UUID.
- Platform admin `GET /admin/tenants` (response shape is deployment-specific; tenant rows include a UUID `id`).
- Postgres: `SELECT id, slug FROM identity.tenants;` (when your `DATABASE_URL` uses schema `identity`).

List that lowercase UUID under `features.honeytokens.tenants` in `config/services.yaml`.

## 9. Troubleshooting

| Symptom | Likely cause |
|---|---|
| No Honeytokens entry for a tenant | Deployment not opted in, tenant UUID not listed, migration missing, or release without the console page (use Admin API) |
| Page exists, enforcement `unknown` or `not_connected` | Expected for local-file scanners; confirm load evidence (check 4), not only enforcement status |
| Scanner behaves as before | Scanner opt-in missing, bundle file missing, or tenant id in bundle does not match session tenant |
| Alerts empty after a trip in shadow | Shadow events are not operator alerts; use scanner-local records |
| Alerts empty after alert/deny trip on local-file scanner | Scanners do not POST to FinHub; confirm local logs/execution records |
| Cannot place FinHub bundle on scanner | Host-side materialization command not yet in your release; step 5 blocked |
| orchestrator and identity-service disagree on honeytokens | Different `services.yaml` loaded — run B4 parity commands and apply services-config overlay |

Setup workflow: [`skills/finhub-honeytokens-setup`](../../skills/finhub-honeytokens-setup/SKILL.md).