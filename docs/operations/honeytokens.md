[English](./honeytokens.md) | [简体中文](./honeytokens.zh-CN.md) | [繁體中文](./honeytokens.zh-TW.md)

# Honeytokens: operator guide

Honeytokens are short random bait values placed where an agent should not go. If bait later shows up in content the model is about to read, a scanner can record it, alert, or (in deny mode) stop the run. Honeytokens do not stop the read itself and miss an agent that never touches the bait. They are an extra layer on top of confinement, not full containment.

For shipped defaults and what must be true before honeytokens count as on, see [Capability catalog — Honeytokens](../capabilities.md#honeytokens). Until release `config/services.yaml`, scanners, and verification meet that bar, treat honeytokens as **off**.

Steps marked **[GAP]** are not provided by current product documentation or code; do not improvise them.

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

- Use a FinHub release whose identity-service image contains migration `20261212000000_tenant_honeytokens`. The packaged identity-service entrypoint runs `prisma-migrate-deploy.sh` on start, so no separate migrate command is documented as needed; confirm the migration is applied after start.
- identity-service needs `USER_SECRETS_KEK` (used to seal token values). Protect the database; during key rotation keep the previous key until all active sets are replaced.
- Use a non-placeholder `INTERNAL_SERVICE_TOKEN`. Do not give it to browsers or agents.
- **Release check:** the admin console page `/admin/tenants/:tenantId/honeytokens` is on `chatkit-web` main, but its own doc still says "Not merged or released", and `chatkit-middleware` main pins the `tools/chatkit-web` submodule at `099fc0f7` (2026-12-11 15:52 UTC+8), which does not contain the page. Check that your release actually ships the page. If it does not, the admin API is the control surface.

### Step 2 — Deployment owner: opt the deployment in

Edit `config/services.yaml`:

```yaml
features:
  honeytokens:
    enabled: true
    tenants:
      "<tenant UUID>": {}               # policy and external issuance only
      "<another tenant UUID>":
        standard_issuer: finhub         # optional; do not also use a separate standard issuer
        consumer_id: "<scanner ID>"     # optional; enables push to this tenant's runtime
```

- Keys must be **existing lowercase tenant UUIDs**. Tenants do not exist until they are created, so this cannot be filled in when the template is first cloned. **[GAP: there is no "all tenants" or wildcard form; a new tenant is not included automatically.]**
- `enabled: true` with `tenants: {}` still registers no routes.
- Without `standard_issuer: finhub`, FinHub holds policy and issues external-placement tokens only; it does not issue the standard set for that tenant.
- Leave `consumer_id` unset unless the tenant runtime implements `PUT /admin/runtime/honeytokens`. None of FinSafe, FinClaw, Hermes adapter or DSH adapter was found to implement it.
- identity-service and orchestrator must read the **same** `config/services.yaml`. Then restart both.
  - **Compose [GAP / caution]:** identity-service mounts the release tree's `./config` at `/app/config`, so it sees the edited file. The orchestrator service in `docker-compose.prod.yml` has no `./config` mount and its image bakes `config/` in at build. Confirm which file the orchestrator reads (for example via `SERVICE_DISCOVERY_CONFIG` / `CONFIG_PATH`) before relying on admission checks.
  - **Helm [GAP / caution]:** the chart's config bundle is `enabled: false` by default and lists identity-service but not orchestrator. Confirm how each service gets `services.yaml`.
- **Template [GAP]:** the white-label Compose and Helm overlays mount branding, assets and the persona pack only; they do not mount `config/services.yaml`. Editing a template file today does not change this setting.

### Step 3 — Admin: enable the tenant

1. Sign in to `/admin/` as a platform admin or an admin of that tenant.
2. Open the tenant. If the backend offers the feature, a **Honeytokens** entry appears; if it does not, the entry is hidden (not an error).
3. Open `/admin/tenants/:tenantId/honeytokens`, turn the tenant on, set mode **shadow**, keep the default placement profile, and save.
4. Read the enforcement status shown separately from the enabled switch. Right after enabling, expect `unknown` or `not_connected` until a scanner is connected. The Mac console check saw "Enforcement unknown" after enabling tenant A. For local-file scanners, that is expected; load evidence matters more than `connected`.

Modes: **shadow** records only; **alert** records and shows an alert; neither stops a run. **deny** should stop the current run in a connected scanner, and FinHub may block later turns of that session. Recommended order: shadow, then alert, then deny only after false-positive review.

### Step 4 — Deployment owner: enable each scanner

Each scanner is off unless configured:

| Scanner | Opt-in | Notes |
|---|---|---|
| FinSafe | Optional `daemon.honeytokens.json` sidecar next to the daemon YAML (for `--config /etc/finsafe/daemon.yaml`, `/etc/finsafe/daemon.honeytokens.json`) | Absent, no `enabled`, or `enabled: false` keeps the original path. Sidecar lists `mode`, `placements`, and `tenants[]` with `tenant_id` and `bundle` path. `generate_epoch` makes FinSafe issue its own local set; do not use it on an imported FinHub bundle path. Restart after change. |
| FinClaw | `FINCLAW_HONEYTOKEN_BUNDLE` = private local JSON path | Unset/empty, or `FINCLAW_HONEYTOKEN_MODE=off`, disables. Mode inside each bundle governs matches. `FINCLAW_HONEYTOKEN_TENANT_ID` only for single-tenant installs. |
| Hermes adapter | Append `finsafe-honeytoken` to `plugins.enabled` and add top-level `honeytoken:` with `mode` and `bundle_file`; recycle the broker | Bundle mode must equal the local mode. Relative `bundle_file` resolves under the private broker `HERMES_HOME`. |
| DSH adapter | `DSH_HONEYTOKEN_BUNDLE` = absolute path to a private JSON file outside the workspace | Unset, empty or `off` disables. |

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

## 5. Troubleshooting

| Symptom | Likely cause |
|---|---|
| No Honeytokens entry for a tenant | Deployment not opted in, tenant UUID not listed, migration missing, or release without the console page |
| Page exists, enforcement `unknown` or `not_connected` | Expected for local-file scanners; confirm load evidence (check 4), not only enforcement status |
| Scanner behaves as before | Scanner opt-in missing, bundle file missing, or tenant id in bundle does not match session tenant |
| Alerts empty after a trip in shadow | Shadow events are not operator alerts |
| Cannot place FinHub bundle on scanner | Host-side materialization command not yet in your release; step 5 blocked |

Setup workflow: [`skills/finhub-honeytokens-setup`](../../skills/finhub-honeytokens-setup/SKILL.md).