---
name: finhub-honeytokens-verify
description: >-
  Verify FinHub honeytokens layer by layer: deployment opt-in, tenant
  included, policy and mode, bundle loaded by each intended scanner, bait planted,
  enforcement status recorded, controlled trip without exposing token values. Fails if only
  the console says enabled.
---
# FinHub honeytokens — verify

Read-only except the controlled trip in check 7, which needs operator confirmation and a non-production or approved test session. Never print token values or bundle contents.

Read [`docs/operations/honeytokens.md`](../../docs/operations/honeytokens.md) sections 5–7 for exact evidence paths, the controlled-trip runbook, and alert destinations.

## Result rule

- **PASS (in effect)** only if checks 1–7 pass for every intended scanner.
- **FAIL** if the only positive evidence is the console showing enabled, a saved policy, or an HTTP 200.
- Otherwise **INCOMPLETE**, listing each failed or not-run check.

## Checks

| # | Check | How | Pass | Fail |
|---|---|---|---|---|
| 1 | Deployment opt-in | Read effective `features.honeytokens` in identity-service **and** orchestrator (same `sha256sum` on `/app/config/services.yaml`); confirm migration `20261212000000_tenant_honeytokens` applied (`bunx prisma migrate status` or Postgres query in the operator guide) | `enabled: true` in both services; migration applied | false/absent in either, migration missing, or orchestrator file unconfirmed |
| 2 | Tenant included | `GET /admin/config/honeytokens` with `Authorization: Bearer <admin-jwt>` + `X-Tenant-ID` | Not 404; `tenant_id` echoed | 404 (tenant not listed) |
| 3 | Policy enabled and mode | Same read | `enabled: true`; mode recorded (shadow/alert/deny) | `enabled: false` |
| 4 | Bundle loaded by each intended scanner | Scanner-local evidence only (see operator guide §5): FinSafe `GET /v1/executions/{id}` → `honeytoken_audit`; FinClaw log `honeytoken bundle applied` (`consumer_id=finclaw`, `stale=false`); DSH log `honeytoken.loaded`; Hermes **`binding.json`** under `$HERMES_HOME/plugins/finsafe-honeytoken/` (no load log) | Loaded tenant and epoch match FinHub policy epoch | No evidence, stale, wrong tenant, or only scanner config present |
| 5 | Bait planted | Standard: FinSafe `honeytoken_audit.skipped` or external `GET …/tokens` with `confirmed: true` | Each intended class planted or confirmed | Not planted, skipped without decision, or unknown |
| 6 | Enforcement status | `GET /admin/config/honeytokens/enforcement` | Endpoint readable; **record** status and epoch. `connected` with current epoch is positive additional evidence. When every intended scanner passed check 4 with local load evidence, statuses other than `connected` **do not fail** this check | Endpoint unavailable; or substituting console "enabled" for reading enforcement |
| 7 | Controlled trip | Approved test `session_id`; trigger safe read per operator guide §6; inspect **scanner-local** trip record | **Shadow:** local record present; **no** row required on `GET …/alerts`. **Alert/deny:** local record present (WARN/audit as per runtime); FinHub alert row **not required** for local-file scanners (they do not POST `/internal/honeytokens/trips`). **Never** expose token value in logs or responses shown to users | No local trip evidence; or any token value exposed |

Notes:

- HTTP 200 on any route is not load proof. Older runtimes may ignore unknown fields and still return success.
- Console "enabled" means the tenant policy is saved, not that a scanner is watching.
- For local-file scanners, check 4 is the proof of an active bundle; enforcement `connected` is not required for check 6 to pass.
- FinHub `/admin/config/honeytokens/alerts` lists only non-shadow trips ingested via internal trip reports; shadow and unscanned local trips will not appear there.

## Report

For each tenant and each intended scanner: checks 1–7 as pass / fail / not run, evidence location, and the overall result PASS / FAIL / INCOMPLETE. Name any blocker that prevented a check (for example, host-side bundle materialization command not yet shipped).