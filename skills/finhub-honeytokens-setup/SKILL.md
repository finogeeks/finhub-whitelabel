---
name: finhub-honeytokens-setup
description: >-
  Set up FinHub honeytokens for listed tenants: deployment opt-in, tenant
  policy in shadow mode, scanner opt-in, and bundle placement when the
  supported host-side materialization command is available. Stops before
  claiming enforcement. Never print token values or secrets.
---
# FinHub honeytokens — setup

Apply **after** the stack is healthy from [`finhub-deploy`](../finhub-deploy/SKILL.md). Read [`docs/operations/honeytokens.md`](../../docs/operations/honeytokens.md) first.

## Hard rules

- **No secrets or token values in chat, logs or git.** Report env **names** only. Never print a bundle file or an external-placement value.
- **No writes** to `config/services.yaml`, scanner config, or production without operator confirmation.
- **Never** read the database, decrypt sealed values, or build an export tool to obtain a FinHub bundle. No public export or admin download exists.
- Start in **shadow**. Do not set **deny** unless the operator asks after false-positive review.
- Do not ask tenants or operators to scatter standard bait. FinSafe plants standard bait it can write.
- **Never report enforcement, "in effect", or "protected"** from this skill. Hand off to [`finhub-honeytokens-verify`](../finhub-honeytokens-verify/SKILL.md).

## Phase 0 — Discover

1. Record release version, Compose vs Helm, and workdir.
2. Ask the operator: which tenant UUIDs; which scanners are in use (FinSafe, FinClaw, Hermes adapter, DSH adapter); whether any bait must live in a customer system the platform cannot write.
3. Check the release ships migration `20261212000000_tenant_honeytokens` and whether the admin console includes the Honeytokens page.
4. Check whether the identity-service **host-side bundle materialization command** is present in the release (not shipped as of the white-label docs baseline). If absent, bundle placement for FinHub-issued values is blocked.

## Phase 1 — Deployment opt-in (operator confirms each write)

1. Confirm identity-service has `USER_SECRETS_KEK` and a non-placeholder `INTERNAL_SERVICE_TOKEN` (names only).
2. In `config/services.yaml` set `features.honeytokens.enabled: true` and list each existing lowercase tenant UUID under `tenants`. Add `standard_issuer: finhub` only if FinHub should issue that tenant's standard set. Leave `consumer_id` unset unless the runtime implements `PUT /admin/runtime/honeytokens`.
3. Make sure identity-service **and** orchestrator read the same file. On Compose the orchestrator has no `./config` mount; on Helm the config bundle is off by default and does not list orchestrator. If you cannot confirm, record **unconfirmed**.
4. Restart identity-service and orchestrator.
5. Check: `GET /admin/config/honeytokens` with the admin session and `X-Tenant-ID` is not 404 for each listed tenant.

## Phase 2 — Tenant policy

1. Admin opens `/admin/tenants/:tenantId/honeytokens` (or uses `PUT /admin/config/honeytokens` with `{enabled: true, mode: "shadow", placement_profile}`).
2. Save and read back `enabled: true`, `mode: shadow`, epoch.

## Phase 3 — Scanners

For each intended scanner, with operator confirmation:

- **FinSafe:** create `daemon.honeytokens.json` next to the daemon YAML with `enabled: true`, `mode: "shadow"`, placements, and `tenants[]` entries (`tenant_id`, `bundle`). Restart.
- **FinClaw:** set `FINCLAW_HONEYTOKEN_BUNDLE` to a private path; do not set `FINCLAW_HONEYTOKEN_MODE=off`.
- **Hermes:** append `finsafe-honeytoken` to `plugins.enabled`, set `honeytoken.mode: shadow` and `honeytoken.bundle_file`; recycle the broker.
- **DSH:** set `DSH_HONEYTOKEN_BUNDLE` to an absolute private path outside the workspace; restart.

## Phase 4 — Bundle placement

**Decided path (when the command ships):** on the identity-service host, run the release's host-side materialization command to write the current tenant bundle to a new mode-`0600` file; copy that file by atomic replacement into each scanner's local bundle path; confirm load evidence after each copy. Repeat after every epoch change.

**Today:** if a scanner needs a FinHub-issued bundle and the host-side command is **not** in the release, **stop this step** and record `blocked: host-side bundle materialization command not yet shipped`. Do not improvise (no database reads, decryption, admin download, or custom export).

- If FinSafe is the standard issuer (not FinHub) for that tenant only, its documented `generate_epoch` sidecar option can issue locally; do not use it on an imported FinHub bundle path. Other scanners still need a private copy procedure (same blocked command path when FinHub is the issuer).
- External bait: the admin issues the one-time value in the console, places it, and confirms. The agent never handles the value.

## Phase 5 — Stop and report

Report, per tenant:

- deployment opt-in: done / not done
- tenant listed: yes / no
- policy: enabled + mode + epoch
- each intended scanner: configured yes/no
- bundle on each scanner: placed / **blocked (command not shipped)** / not done
- bait: FinSafe planted / external confirmed / unknown
- enforcement status as read (do not interpret as proof)
- next step: run `finhub-honeytokens-verify`

End with: **"Setup recorded. Enforcement not verified."**