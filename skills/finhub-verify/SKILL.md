---
name: finhub-verify
description: >-
  Score a white-label FinHub deploy against docs/acceptance.md after doctor.sh
  and apply-whitelabel.sh. One Pass, Fail, or N/A per acceptance ID. Core rows
  must Pass. Does not deploy the marketing site or the embed edge.
---
# FinHub verify

Run this **after** `./scripts/doctor.sh` is clean and `./scripts/apply-whitelabel.sh "$WL_REPO"` has finished, from the unpacked release. Load it from [`skills/finhub-deploy/SKILL.md`](../finhub-deploy/SKILL.md). Do not start the stack from here.

The contract is [`docs/acceptance.md`](../../docs/acceptance.md) (same IDs in the zh-CN and zh-TW pages). This repo does not ship a scorer binary. You record the scores. The commands that decide a row are the ones below, or the "Pass when" cell when no command is listed.

finai-os-site and finaios-embed are Finogeeks' hosted edge. Do not deploy them, and do not mark a Core row Pass because those sites respond.

## Record

Write one row per acceptance ID into the release workdir as `finhub-verify-report.md`. Do not commit that file to this template. Do not put secret values, license material, or admin passwords in it. Hostnames in the report stay in the release workdir.

| ID | Default | Result | Decided by | Evidence |
|----|---------|--------|------------|----------|
| U-01 | Core | Pass | `./scripts/test-e2e-api.sh` | login succeeded |

`Result` is only **Pass**, **Fail**, or **N/A**.

- **Pass** — the "Pass when" cell happened.
- **N/A** — the row is Opt-in or This release, and `deploy/enabled-capabilities.json` does not list it (or the release notes say it is not in this build). A Core row is never N/A.
- **Fail** — the row is Core, or the declaration lists it, and the "Pass when" cell did not happen. An unchecked Core row is Fail, not a blank and not N/A.

A white-label deploy is complete when every Core row is Pass and every other row is Pass or N/A. That is the rule on the acceptance page. Do not close the deploy on `doctor.sh` alone.

## Rows a command can decide

Use the gateway and AG-UI base URLs from the unpacked release README for health, login, and chat. Admin Bearer calls (tenant list, deployment down/up) use identity: `FINHUB_VERIFY_ADMIN_BASE`, or `http://127.0.0.1:26101` when the gateway is `localhost:26100`. Gateway `/admin/*` accepts the browser cookie, so a bearer against the gateway returns 401. `./scripts/finhub-verify.sh` does this split. Never paste a password or bearer into the report; name the command. User registration in that scorer sends `privacy_policy_accepted: true`. U-14 and A-15 stay manual until a screenshot shows the "Pass when" cell (model key, edge login). A-04 and RT-07 Fail when chat still returns HTTP 200 after the tenant runtime is stopped.

| IDs | Decided by | Pass when |
|-----|------------|-----------|
| U-01 | `./scripts/test-e2e-api.sh` (login) | Sign-in reaches the app. |
| U-02 | The same script, or the register call it documents | Registration completes, or the response clearly says registration is closed. |
| U-03, AA-02, CH-01 | `./scripts/test-e2e-api.sh` | The assistant reply is streamed (more than one chunk). A single blocking body is Fail. |
| A-13 | `GET /platform/settings` | `product_name` matches `branding/platform-settings.json` in `$WL_REPO`, not the upstream default. |
| SK-04 | Persona list from the release user API, compared with `$WL_REPO/persona-templates.json` | The list length equals the pack, and the default role is the pack entry with `is_default: true`. |
| U-17, CH-02 | `GET /mobile/` | The response is the user-app HTML, not a 404. |
| A-04, RT-07 | Admin start/stop for that tenant's runtime, then one chat | Chat is refused while the runtime is stopped, and works again after start. |
| RT-01 | FinClaw health URL named in the release README, plus U-03 | Health responds and the streamed reply is from FinClaw. |
| DP-01 | `./scripts/doctor.sh` and U-03 | Doctor is clean and U-03 is Pass. |
| DP-03 | `./scripts/load-images.sh` already run for this install, plus U-03 | The host did not pull public images, and U-03 is Pass. |
| DP-04 | A-13, A-14, and SK-04 | All three are Pass. |

Gateway `/health` and AG-UI `/health` support DP-01 and RT-01. They are not extra IDs. Record the HTTP status in the evidence cell of those rows.

If `./scripts/test-e2e-api.sh` is missing from the release, U-01, U-02, and U-03 stay Fail until a login and a streamed turn are observed. Do not invent a replacement client in this repo.

## Browser rows (not silent skips)

These Core rows are decided by looking, not by a health URL. Put a screenshot path in Evidence. Until that screenshot shows the "Pass when" cell, the result is **Fail**.

| ID | What the screenshot must show |
|----|-------------------------------|
| A-14 | The login mark is the file uploaded from `branding/assets`, not the upstream mark. A path in git is not enough. |
| U-14 | A clarifying question with choices in the same turn, before the work continues. |
| U-20 | The user app chrome in the other language. Past agent messages stay as written. |
| A-15 | The admin console chrome in the other language. |

## Every other Core row

Score it from the "Pass when" cell. Name what you did in Decided by (the admin screen, the chat step, or the release command). There is no skip.

Core IDs, in table order:

`U-01` `U-02` `U-03` `U-04` `U-05` `U-06` `U-07` `U-09` `U-10` `U-11` `U-12` `U-13` `U-14` `U-15` `U-17` `U-19` `U-20` `A-01` `A-02` `A-03` `A-04` `A-05` `A-06` `A-07` `A-08` `A-09` `A-10` `A-11` `A-13` `A-14` `A-15` `AA-01` `AA-02` `AA-04` `AA-05` `AA-06` `AA-07` `AA-08` `OL-01` `OL-02` `OL-03` `OL-04` `OL-05` `OL-06` `OL-07` `MB-01` `SK-01` `SK-02` `SK-03` `SK-04` `MR-01` `MR-02` `MR-04` `MR-05` `CH-01` `CH-02` `RT-01` `RT-06` `RT-07` `RT-08` `RT-09` `RT-10` `RT-11` `RT-13` `DP-01` `DP-03` `DP-04` `DP-05`

Opt-in and This release IDs (`U-08` `U-16` `U-18` `A-12` `A-16` `A-17` `SA-01`–`SA-06` `AA-03` `MB-02` `MB-03` `MB-04` `SK-05` `SK-06` `SK-07` `MR-03` `CH-03`–`CH-07` `RT-02` `RT-03` `RT-04` `RT-05` `RT-12` `DP-02` `DP-06` `DP-07` `DP-08` `DP-09`) are **N/A** unless `$WL_REPO/deploy/enabled-capabilities.json` lists them. A listed ID must reach Pass from the "Pass when" cell, or the result is Fail; the release `./scripts/finhub-verify.sh` marks those rows for manual scoring and keeps the gate open until they are recorded. Do not enable a capability during verification to make a row pass, and do not add an ID to the file after the fact. DP-02 (Kubernetes) is N/A on this Compose path. Hermes, Codex, and dsh (RT-02–RT-04) are N/A unless a tenant was placed on that runtime. Do not clone those adapter repositories from this skill.

## Report back

Counts only: Core Pass, Core Fail, declared Pass / declared total, other N/A. List Fail IDs. Say whether the white-label gate passed. Names only for any credential the checks used.
