---
name: finhub-honeytokens-verify
description: >-
  Verify FinHub honeytokens layer by layer: deployment opt-in, tenant
  included, policy and mode, bundle loaded by each intended scanner, bait planted,
  enforcement status recorded, controlled trip alert without token value. Fails if only
  the console says enabled.
---
# FinHub honeytokens — verify

Read-only except the controlled trip in check 7, which needs operator confirmation and a non-production or approved test session. Never print token values or bundle contents.

## Result rule

- **PASS (in effect)** only if checks 1–7 pass for every intended scanner.
- **FAIL** if the only positive evidence is the console showing enabled, a saved policy, or an HTTP 200.
- Otherwise **INCOMPLETE**, listing each failed or not-run check.

## Checks

| # | Check | How | Pass | Fail |
|---|---|---|---|---|
| 1 | Deployment opt-in | Read effective `features.honeytokens` as seen by identity-service and orchestrator; confirm migration applied | `enabled: true` in both services | false/absent in either, or orchestrator's file unconfirmed |
| 2 | Tenant included | `GET /admin/config/honeytokens` with admin session + `X-Tenant-ID` | Not 404; `tenant_id` echoed | 404 (tenant not listed) |
| 3 | Policy enabled and mode | Same read | `enabled: true`; mode recorded (shadow/alert/deny) | `enabled: false` |
| 4 | Bundle loaded by each intended scanner | Scanner-local evidence only: FinSafe authenticated execution record (`honeytoken_audit`); FinClaw local load log (`tenant_id`, `epoch`, `consumer_id=finclaw`, `stale=false`); DSH `honeytoken.loaded` local log (`consumer_id=finsafe-dsh-adapter`); Hermes local checkpoint records | Loaded tenant and epoch match the FinHub policy epoch | No evidence, stale, wrong tenant, or only scanner config present |
| 5 | Bait planted | Standard: FinSafe placement evidence, or recorded skipped class. External: token row `confirmed: true` | Each intended class planted or confirmed | Not planted, skipped without decision, or unknown |
| 6 | Enforcement status | `GET /admin/config/honeytokens/enforcement` | Endpoint readable; **record** status and epoch. `connected` with current epoch is positive additional evidence. When every intended scanner passed check 4 with local load evidence, statuses other than `connected` (`not_connected`, `unknown`, `stale`) **do not fail** this check | Endpoint unavailable; or substituting console "enabled", saved policy, or HTTP 200 for reading enforcement |
| 7 | Controlled trip | In an approved test session, have a test agent read planted bait; then `GET /admin/config/honeytokens/alerts` | In alert/deny: alert row with token id, checkpoint, session, time, and **no token value** anywhere in alert, logs shown to users, or response. Shadow: record locally, no operator alert expected | No alert in alert/deny; or any token value exposed |

Notes:

- HTTP 200 on any route is not load proof. Older runtimes may ignore unknown fields and still return success.
- Console "enabled" means the tenant policy is saved, not that a scanner is watching.
- For local-file scanners, check 4 is the proof of an active bundle; enforcement `connected` is not required for check 6 to pass.
- Deny mode: a later-turn block by FinHub is not proof the current harness call was stopped.

## Report

For each tenant and each intended scanner: checks 1–7 as pass / fail / not run, evidence location, and the overall result PASS / FAIL / INCOMPLETE. Name any blocker that prevented a check (for example, host-side bundle materialization command not yet shipped).