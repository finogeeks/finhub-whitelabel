[English](./capabilities.md) | [简体中文](./capabilities.zh-CN.md) | [繁體中文](./capabilities.zh-TW.md)

# FinHub capability catalog

Customer tour (chat, admin, skills, deploy tracks): [platform.md](./platform.md). This page is the operator inventory of what a FinHub deployment supports. FinHub is the governance and work plane. It integrates **FinClaw** (the runtime it runs today), adapter slots for **Hermes**, **Codex**, **dsh**, **pi-agent**, and **openclaw**, and **FinSafe** as the confinement boundary. Policy, identity, audit, and skills stay on FinHub when the harness changes.

This repository is the white-label template (branding, persona pack, deploy overlays, and these docs). Application images and `config/services.yaml` ship in the vendor offline release. Where a control's default lives in that release, this page says so. It does not turn features on.

Product page: [FinHub on finaios.ai](https://finaios.ai/en/products/finhub/). Release images may still use the legacy name `chatkit`.

## How defaults are chosen

Turn on a control in the template only when it can run with no outside account and a single flag is enough to make it real. That is a reasonable bar while this template has no production tenants of its own. It is not a reason to flip every optional feature.

Leave these off unless the operator asks, because each one needs an account or secret this template cannot mint:

| Control | Why it stays opt-in |
|---------|---------------------|
| Identity as an OAuth provider | A relying party and public issuer URLs |
| Reloop email channel | A self-hosted Reloop deployment, a verified domain, and an API key |
| Slack, Feishu, DingTalk, WeCom, SMTP, generic webhooks | An endpoint the operator owns |
| Cloudflare Turnstile | A site key and secret for internet-facing signup |

**finops-staff** can run as supervised diagnostics. Leave unattended auto-act and closed-loop repair off: `FINOPS_STAFF_AUTO_ACT_DISABLED=true`, `FINOPS_STAFF_CLOSED_LOOP_ENABLED=false`. Stopping finops-staff does not stop chat.

**Honeytokens** are the case where one `enabled` switch is not enough. See [Honeytokens](#honeytokens).

## Capability index

| Capability | Default on-prem posture | Outside account? | Detail |
|------------|-------------------------|------------------|--------|
| Identity, sessions, tenants, platform / tenant / reviewer roles | On with the release stack | Release license (bundled) | [Governance](#governance-identity-and-audit) |
| Streamed chat | On | Real inference: Admin model key or `LLM_API_KEY` | [Smoke checklist](./smoke-checklist.md) |
| Persona pack | On after the one-shot replace | No | [Persona pack](./persona-pack-pin.md) |
| Product name, login hero, form copy | Written by `apply-whitelabel.sh`; Admin edits are kept on re-run | No | [Admin vs this repo](./admin-and-whitelabel.md) |
| Logo | Uploaded by `apply-whitelabel.sh` from `branding/assets/`; an Admin replacement is kept | No | Same |
| Preset skill catalog sync | Admin action | Release catalog URL | Same |
| Skill check before install, human review, FinSkills Hub | Product path | No | [Skills](#skills-templates-and-tools) |
| Write-once conversation record | On | No | [Governance](#governance-identity-and-audit) |
| Model catalogue in your database | On | Provider keys | [Governance](#governance-identity-and-audit) |
| Mandates, approvals, quiet hours, caps, kill switch | Product controls | No | [Governance](#governance-identity-and-audit) |
| AG-UI stream, delivery, inbox, push | Web path on; other channels opt-in | Per channel | [Channels](#channels-oauth-and-bot-checks) |
| FinClaw runtime | The runtime the platform runs today | No | [Runtimes](#runtimes) |
| FinSafe confinement for server runtimes | On by default, one cell per execution | `FINSAFE_AUTH_TOKEN` is generated | [FinSafe](#finsafe) |
| Hermes slot, confined posture | `init-env.sh` fills defaults when missing | No | [Runtimes](#runtimes) |
| Codex, dsh, pi-agent, openclaw slots | Adapter slots | No | [Runtimes](#runtimes) |
| Fleet manager (shared, per tenant, or mixed) | Release fleet | No | [Runtimes](#runtimes) |
| Tool policy, scheduled runs, checkpoints | FinClaw | No | [FinClaw](#finclaw) |
| A2A delegation signing key | Generated | No | [Async actor pattern](#async-actor-pattern) |
| Approval resolve token | Generated when empty | No | [Async actor pattern](#async-actor-pattern) |
| Open-loop wake secret | Generated | No | [Open loop](#open-loop) |
| Super Agent work layer | Work model of the platform; confirm screens in your release | No | [Super Agent](#super-agent-work-layer) |
| Durable execution (coordinator + Restate) | **On** for white-label Compose (`durable-execution` profile); background work started from chat **on**; OpenLoop, A2A, cron and host-tool gates **off** | No | [Durable execution](#durable-execution) |
| Honeytokens | Shipped `enabled: false`, `tenants: {}` | No account, but scanners and a real tenant list are required | [Honeytokens](#honeytokens) |
| OAuth provider | Off | Relying party | [Deploy skill](../skills/finhub-deploy/SKILL.md) Phase 1.5 |
| Reloop email | Off | Reloop self-host | [Email channel](./operations/email-channel.md) |
| Turnstile | Off | Cloudflare | [Environment reference](./operations/env-reference.md) |
| Prometheus / Alertmanager / Grafana | Off, or reuse yours | Optional stack | [Monitoring](./operations/monitoring.md) |
| finops-staff | Compose: profile added by `apply-whitelabel.sh`, readonly (not in release 1.1.37 and older). Helm: off | No, for diagnose-only | [finops-staff](./operations/finops-staff.md) |
| Incident notify channels | Off | Yes | [Notifications](./operations/finops-notifications.md) |
| FinGuard action gateway | Wire when you deploy it | FinGuard's own install | [Adjacent products](#adjacent-products) |
| Website embed widget | Hosted companion, not this repo | embed.finaios.ai | [Channels](#channels-oauth-and-bot-checks) |

## Declaring what a deploy enables

This page lists what can be turned on. [`deploy/enabled-capabilities.json`](../deploy/enabled-capabilities.json) records what **this** deploy promises, as acceptance IDs from [acceptance.md](./acceptance.md). Turning a control on is still the step in its section here. The release `./scripts/finhub-verify.sh` reads the declaration: a declared Opt-in or "this release" row must reach Pass, an undeclared one stays N/A, and an unknown ID fails the run.

## Where the pieces sit

```mermaid
flowchart LR
  surfaces[FinDesk / browser / channels]
  hub[FinHub governance]
  work[Super Agent work layer]
  adapter[Runtime adapter]
  finclaw[FinClaw]
  slots[Hermes / Codex / dsh / pi-agent / openclaw]
  safe[FinSafe]
  surfaces --> hub
  hub --> work
  work --> adapter
  adapter --> finclaw
  adapter --> slots
  finclaw --> safe
  slots --> safe
```

Surfaces are chat, FinDesk, and the channels you enable. FinHub governs who may run what. The Super Agent work layer organizes that work. The adapter hands it to a runtime. Server runtimes run in FinSafe.

## Governance, identity, and audit

FinHub decides who may use which agents and tools, under what mandates and approvals, with quiet hours, caps, an audit trail, a kill switch, and control of accounts, keys, and usage.

- **Identity.** Authentication and sessions are tenant-aware. Admin roles exist for the platform, for each tenant, and for reviewers.
- **Tenancy.** There is no single-user mode on FinClaw. Workspaces, sessions, memory, and scheduled jobs are partitioned by tenant and user.
- **Model catalogue.** The catalogue lives in your database. You can switch or mix providers, including models you host, without moving governance or audit. A shared inference service serves the platform's agents. FinDesk can use the same models.
- **Write-once record.** Every conversation with the platform's agents is appended to a store the database will not edit or delete. Summaries and memory are derived from that record.
- **Quotas.** Concurrency and requests per minute can be capped per process and per user. Per-tenant defaults for iterations, token budget, and cost are configuration. Per-user overrides come from identity.
- **White-label.** This repo seeds the product copy and logo, mounts branding assets, pins a persona pack, and declares enabled capabilities. Day-2 logo, copy, and preset-skill sync stay in the admin console; re-applying the repo keeps those edits. See [admin-and-whitelabel.md](./admin-and-whitelabel.md) and [customize.md](./customize.md).

License fields: `DEPLOYMENT_LICENSE_KEY` and `DEPLOYMENT_LICENSE_CIPHER`. A default release bundles a pair in `.env.example` (and in `values-license.bundled.yaml` for Helm). This template never generates them. Missing or invalid license material stops identity-service.

## Skills, templates, and tools

Administrators choose, in one console, which agent templates people can use, which skills they can install, and which tools agents can reach. An agent's real reach is the intersection of those three.

Every skill is checked before install. Findings are grouped with the OWASP Agentic Skills Top 10. Some findings, such as hard-coded secrets or path traversal, reject the skill outright. Reviewers approve, reject, or disable each skill, and the decision is recorded.

FinSkills Hub is the in-product catalog: partial-permission approval, quarantine, rollback, and a version diff on upgrade. Approved skills run in the same FinSafe cell model as the agent. When FinGuard is wired, skill actions on enterprise systems go through it.

This is a different scanner path from [honeytokens](#honeytokens). Skill review inspects a skill before install. Honeytoken scanners watch for use of decoy credentials at runtime.

Persona templates are the starter roles in `persona-templates.json`. **Sync preset skills** is `POST /admin/skills/sync-preset` and does not edit that file. The Compose profile name `persona-skill` is the persona stack, not the skill-sync button.

## Runtimes

A fleet manager starts, routes, and restarts runtime instances. Placement is shared, per tenant, or mixed, according to tenant policy. Server runtimes run in FinSafe's sandbox service by default.

| Runtime | Role on FinHub |
|---------|----------------|
| **FinClaw** | The runtime the platform runs today, on the server and locally inside FinDesk. |
| **Hermes** | Adapter slot. `init-env.sh` sets `FINSAFE_SKIP_LOCAL_SERVER=0` and `HERMES_EXECUTION_POSTURE=confined` when those keys are missing. |
| **Codex** | Adapter slot. Policy, identity, audit, and skills stay on FinHub. |
| **dsh** | Adapter slot, same contract. |
| **pi-agent** | Adapter slot, same contract. |
| **openclaw** | Adapter slot the observer may probe. Metrics may be health-only. See [monitoring](./operations/monitoring.md). |

Adopting another harness does not mean forking this repo or moving the write-once record. The release's runtime adapter is the attachment point. FinClaw's Prometheus `/metrics` listens on port `26450` when the observer backend is enabled. Hermes and openclaw may expose health only; the alert name for a failed probe is `FinHubFinOpsAdapterProbeFailed`.

### FinClaw

FinClaw is the agent loop, tool execution, memory, skills, and quotas. It can run on its own against a model provider, or as the runtime FinHub manages. It has no OS sandbox of its own. FinSafe is the boundary. In the platform, tool calls run confined by default.

- **Tool policy.** Read-only, supervised, or full. Under supervised, writes and commands wait for a person. The approval returns on a separate channel with its own token, so the agent cannot approve itself. Enterprise writes go through FinGuard when that gateway is wired.
- **Scheduled and long-running work.** An agent can run at a set time. Each scheduled run is recorded under the bound agent's policy. Runs can resume from a durable checkpoint when that is enabled.
- **Questions and files.** On an ambiguous request, the agent can ask a multiple-choice question with up to eight options in the same turn. Files it produces in the workspace show up in chat as download cards.
- **Contract.** HTTP and SSE, with a conformance suite on the FinClaw side. A CLI exists for macOS, Linux, and Windows. `finclaw init`, `finclaw setup`, and `finclaw chat` are the local first run.

Product page: [FinClaw](https://finaios.ai/en/products/finclaw/).

## FinSafe

FinSafe runs each agent action in its own cell. On servers that cell is Sandbox-as-a-Service: kernel controls (namespaces and the platform's equivalents), one sandbox per execution, not a long-lived VM left idle between steps. The same policy and audit shape covers the desktop substrate (Seatbelt on macOS; restricted-token by default on Windows).

Network access is set per policy: deny, host, proxy, or allowlist. Where the policy uses the proxy path, credentials stay outside the cell and are injected as placeholders. Intent compiles to a deterministic plan with a policy hash. Executions produce attestation and audit records. An audit (learning) mode can record before enforcement is tightened.

`gen-secrets.sh` mints `FINSAFE_AUTH_TOKEN`. Hermes stays on the local FinSafe server unless an operator sets `FINSAFE_SKIP_LOCAL_SERVER`.

FinSafe contains the process. It does not decide whether a business write should happen. That decision is FinGuard's, when you wire it.

Product page: [FinSafe](https://finaios.ai/en/products/finsafe/).

## Super Agent work layer

FinHub's work layer is in the same class of interaction as a super-agent workspace. Finogeeks built it. It is not DeepSeek's code, and it is not an affiliation with DeepSeek.

Work is organized as:

| Object | Role |
|--------|------|
| Mandate | The authority and bounds for a piece of work |
| Ticket | The unit of work |
| Assignment | Who or which runtime takes the ticket |
| Eval | How the result is judged |
| Approval inbox | Where a person accepts or refuses a step that policy holds |

The work layer hands the assignment to a runtime behind the adapter. Governance (approvals, audit, caps, kill switch) stays on FinHub, including when the runtime is FinClaw, Hermes, Codex, dsh, or pi-agent.

The [FinHub product page](https://finaios.ai/en/products/finhub/) states that this describes how the work layer is built, and that it is not a surface already live on the hosted reference deployment. On-prem, use your release's admin guide as the check for which of these screens that build exposes. This template does not add those screens.

## Async actor pattern

An agent run is an actor that takes work asynchronously. Operators see that pattern as the following contracts. The loop itself is inside the release images.

- **Streaming.** A chat reply arrives as chunks over time. The [smoke checklist](./smoke-checklist.md) treats a single blocking blob as a failed check.
- **Durability.** Scheduled and long-running FinClaw runs can resume from a checkpoint when that option is on. Each run leaves an audit record.
- **A separate approval channel.** Supervised tool calls wait. The approval is a different call, with its own token. `gen-secrets.sh` fills `INTERNAL_APPROVAL_RESOLVE_TOKEN` when it is empty. The acting agent does not hold that token.
- **Agent-to-agent delegation.** `init-env.sh` and `fleet.sh` ensure `A2A_DELEGATION_SIGNING_KEY` (at least 32 bytes). An existing key is kept. Delegation is signed so one agent can hand work to another without copying a user's credential into the callee.
- **Placement.** The fleet manager is what starts, routes, and restarts the instance that hosts the actor.

Inbox, push, and channel delivery are how a result reaches a person who is not watching the original turn. Those transports are delivery, not a second agent loop.

## Durable execution

White-label installs **deploy** the durable-execution stack by default on **Docker Compose**: Restate (already in the base fleet) plus the `durable-execution` Compose profile for the host coordinator. **Helm is out of scope for Phase 1** — the template has no `durable-execution` workload chart; Kubernetes operators follow release notes separately.

White-label also turns on **background work started from chat**: managed admission, chat start, and the FinClaw durable-run capability that managed admission requires. OpenLoop effect keys and handoff, A2A delegated task control, cron cutover, and host tool invocation stay **off** until you turn them on.

### Compose profile

`./scripts/fleet.sh` reads `FLEET_COMPOSE_PROFILES` from `deploy/.env`. When that variable is **unset**, the release default is only `persona-skill` and `claw-fleet-manager`. White-label therefore sets an explicit list that **includes** `durable-execution` and `finops-staff` and **preserves** any profiles you add later (for example `email`, `observability`, `auth-fabric`). `finops-staff` stays read-only: auto-act and closed-loop remain off.

[`./scripts/apply-whitelabel.sh`](./operations/install.md) (offline release) sets these defaults in `deploy/.env` itself, without dropping operator-selected profiles. It fills a gate only when it is unset and keeps any explicit value. It does not read [`deploy/durable-execution.env.example`](../deploy/durable-execution.env.example); that file is a reference copy. Release 1.1.37 and older do not set these defaults: compare with your release's `scripts/apply-whitelabel.sh`.

### One `.env` block for gates

The block below shows the white-label defaults (same as the example file in this repo). Merge it into `deploy/.env` by hand only if your release script does not set them. If you merged an older copy, its `0` lines keep background work from chat off: set those gates to `1`, or remove the lines and re-run the script. Values are `0` or `1` (`false` / `true` also work where the release parsers accept them).

**Precedence (Phase 1 release):** explicit `.env` **wins** over `config/durable-execution.yaml`, `config/open-loop.yaml`, and `config/a2a-gateway.yaml`. An explicit `0` or `false` turns a YAML `true` off. Unset means no env opinion — the YAML default applies (all experimental gates default to off). After edits, recreate the stack with `./scripts/fleet.sh up -d`, then recreate tenant claws so `AI_INFRA_RS_DURABILITY_D1` reaches them.

```bash
FLEET_COMPOSE_PROFILES=persona-skill,claw-fleet-manager,durable-execution,finops-staff
DURABLE_EXECUTION_MANAGED_ADMISSION=1
DURABLE_EXECUTION_DP_CHAT_START=1
AI_INFRA_RS_DURABILITY_D1=1
OPEN_LOOP_PUBLICATION_EFFECT_KEYS=0
OPEN_LOOP_DURABLE_OUTBOX_HANDOFF=0
A2A_GATEWAY_DELEGATED_TASK_CONTROL=0
G5_HOST_TOOL_INVOCATION=0
RESTATE_CRON_CUTOVER_PROTOCOL=0
```

| Variable | Role |
|----------|------|
| `FLEET_COMPOSE_PROFILES` | Compose profiles for `fleet.sh` (must include `durable-execution` for this default; `finops-staff` is also added, read-only) |
| `DURABLE_EXECUTION_MANAGED_ADMISSION` | G1/G2 master — managed durable-run admission; requires `AI_INFRA_RS_DURABILITY_D1` |
| `DURABLE_EXECUTION_DP_CHAT_START` | Background work started from chat (needs master on) |
| `AI_INFRA_RS_DURABILITY_D1` | FinClaw advertises durable runs; managed admission requires it. `AI_INFRA_RS_DURABILITY_D2` and `AI_INFRA_RS_DURABILITY_D3` are left unset (off) |
| `OPEN_LOOP_PUBLICATION_EFFECT_KEYS` | G4 OpenLoop inbox effect keys |
| `OPEN_LOOP_DURABLE_OUTBOX_HANDOFF` | G4 OpenLoop durable outbox handoff. Leave at `0`: nothing sends from that outbox yet, so `1` stops scheduled follow-ups (OpenLoop wakes) from being delivered |
| `A2A_GATEWAY_DELEGATED_TASK_CONTROL` | G4 A2A delegated task control; set `A2A_DELEGATED_TASK_STORE_PATH` before enabling |
| `G5_HOST_TOOL_INVOCATION` | G5 host tool invocation (deploy/read-only in Admin until production wiring) |
| `RESTATE_CRON_CUTOVER_PROTOCOL` | **Deploy-only** cron scheduler cutover on claw-fleet-manager — not a runtime Admin toggle |

Release deep-dive: `docs/operations/durable-execution.md` in your offline package.

### Admin visibility (read-only)

**Admin → System Capabilities** (platform admin) shows deploy status and effective gate state. It calls identity-service `GET /admin/config/capabilities` (proxied through the gateway as `/admin/config/capabilities`). Phase 1 is **read-only** — no live toggles; use the `.env` block above and recreate containers. Live DB toggles (`deploy/system-capabilities.json`) are **Phase 2** and not part of this template.

## Open loop

Open loop means a signed wake resumes work that is waiting. The platform does not feed the result back into an unattended repair cycle.

- `gen-secrets.sh` mints `OPEN_LOOP_WAKE_JWT_SECRET` when it is empty (at least 32 characters).
- The release image checks that wake. This repo does not publish the wake route. In tickets, name the variable. Do not paste the value.
- Open-loop wake is not finops closed-loop. `FINOPS_STAFF_CLOSED_LOOP_ENABLED` stays `false`. Closed-loop would let finops-staff tick repairs on its own. Open-loop wake only authenticates a wake of agent work.

A schedule inside FinClaw, a channel event, or a person can be the reason a wake is sent. The secret is what makes that call attributable. It does not by itself start a run.

## Honeytokens

Honeytokens are decoy credentials. A scanner reports when something tries to use them. Modes are `shadow`, `alert`, and `deny`.

`deny` can refuse the next model call. The design uses `deny` only after someone has reviewed false positives. The first mode is `shadow` or `alert`.

### What the release ships

The shipped setting is `enabled: false` with `tenants: {}`.

An empty tenant list registers no routes. Setting `enabled: true` while `tenants` is still empty does not start watching. The documented opt-in names tenant ids one by one, and those ids do not exist until the tenants have been created.

The honeytoken block lives in the release file `config/services.yaml`. White-label overlays do not mount that file. Changing the product default means changing the release config, or changing the product default itself. A flag in this repo cannot flip it.

### What has to be true before it counts as on

1. The controls are available with no outside account.
2. New tenants are included automatically. Pasting each tenant id into config is not the steady state.
3. The mode defaults to `shadow` or `alert`.
4. Setup enables the scanners and places the bundle where each scanner reads it. A console that says enabled, with no scanner loading the bundle, is not on.
5. Verification fails unless a scanner has loaded the bundle and a controlled trip shows up in the scanner's record. The console flag is not the check.

Skill-install scanning does not satisfy item 4. Those are different scanners.

This template documents that bar. It does not mount `config/services.yaml`, enroll tenants, or start scanners. Until the release config and the scanners meet the five items above, treat honeytokens as off.

## Channels, OAuth, and bot checks

| Path | Default | Notes |
|------|---------|--------|
| Web chat and AG-UI | On with the stack | Structured events to FinDesk, browsers, and rich clients |
| Delivery, inbox, push | Product path | Carries agent messages to the channel the person uses |
| Reloop email | Off | One verified sending domain for the deployment. Bind model A: at most one sender address bound per tenant at a time. A mailbox is provisioned per `(tenant, user, agent)`. Production uses Reloop self-hosted. Reloop Cloud is lab-only. See [email-channel.md](./operations/email-channel.md). |
| Identity OAuth provider | Off | `OAUTH_PROVIDER_ENABLED` is the kill switch. Issuer and login URL follow your host. See Phase 1.5 in the [deploy skill](../skills/finhub-deploy/SKILL.md). |
| Turnstile | Off | Leave `TURNSTILE_SECRET`, `TURNSTILE_HOSTNAMES`, and `TURNSTILE_SITEKEY` unset for air-gapped signup. |
| Website embed | Not in this repo | [embed.finaios.ai](https://embed.finaios.ai/) loads a published FinHub agent with one script tag. The publish token stays in an edge vault. The embed edge runs its own Turnstile check. On-prem installs do not gain that edge by cloning this template. |

Slack in this template is a **finops-staff incident webhook**, not an agent conversation channel. The same fan-out can use Feishu, email (SMTP), DingTalk, WeCom, or a generic JSON webhook. No channel means diagnosis still runs and nothing is sent. See [finops-notifications.md](./operations/finops-notifications.md).

## Operations

| Area | Posture | Runbook |
|------|---------|---------|
| Install | tarball in [tarball.md](./tarball.md) → `init-env` → `gen-secrets` → `preflight` → `load-images` → `fleet.sh up -d` → `doctor` → `apply-whitelabel.sh` | [install.md](./operations/install.md) |
| Monitoring | Path A reuses your Prometheus. Path B deploys one. Both optional. | [monitoring.md](./operations/monitoring.md) |
| finops-staff | Compose: profile added by `apply-whitelabel.sh` (not in release 1.1.37 and older). Helm: off. `readonly` unless security has signed off on `supervised`. Auto-act off. Closed-loop off. | [finops-staff.md](./operations/finops-staff.md) |
| Notify | Off until a channel URL is set. Severity floor defaults to `warning`. | [finops-notifications.md](./operations/finops-notifications.md) |
| Day-2 | Upgrade, backup, logs, rotation, teardown | [day-2-ops.md](./operations/day-2-ops.md) |

finops-staff is off the chat path. Allowlisted supervised acts are `log_rotate`, `fleet_restart`, and `fleet_set_desired_replicas` (production replica writes stay gated). It does not delete volumes, fail over databases, scale to zero, or run a shell on a node.

Alert names operators will see once metrics are scraped include `FinHubFinOpsAdapterProbeFailed`, `FinHubFinOpsCapabilityRegression`, and `FinHubFinOpsComposeFinclawScrapeDown`. Expressions that need cluster-level series (kubelet, ingress, exporters) only fire where those series exist.

## Adjacent products

These connect to FinHub. They are not installed by this template.

| Product | Relationship |
|---------|----------------|
| **FinGuard** | Action gateway for enterprise writes. It holds system credentials, checks the specific write, suppresses duplicates, and records the decision. FinSafe contains the process; FinGuard decides the write. |
| **FinDesk** | Branded desktop. Local agents (FinClaw, Hermes, Codex, dsh, pi-agent, and others) run in FinSafe on the device. Network connections are logged in the on-device audit center. Models and reviewed skills can come from FinHub. |
| **FinTether** | Connects a cloud or desktop agent to data and tools on another computer. It also runs without FinHub. |
| **FinLore** | Knowledge base agents can reach over MCP. |
| **Fintology** | Shared business definitions that FinLore's knowledge follows. |
| **FinShield** | Desktop limits for what an assistant may do on a computer. FinSafe is the substrate. |
| **FinClip** | Mini-program runtime for your apps. |

Personal-wealth deployments use FinHub as the advisor agent's platform for conversation, memory, and tools. The public solution page's conversational KYC screen is a mockup. Suitability judgments stay in the institution's own models and rules, not in this product.

## Secrets this catalog names

`gen-secrets.sh` and `init-env.sh` fill these when they are empty. Names only. Never commit values.

| Name | Use |
|------|-----|
| `FINSAFE_AUTH_TOKEN` | FinSafe auth |
| `OPEN_LOOP_WAKE_JWT_SECRET` | Open-loop wake |
| `A2A_DELEGATION_SIGNING_KEY` | Agent-to-agent delegation |
| `INTERNAL_APPROVAL_RESOLVE_TOKEN` | Approval channel |
| `INTERNAL_SERVICE_TOKEN` | Fleet internal API, including finops-staff to the fleet manager |
| `AI_INFRA_RS_CRON_INTERNAL_TOKEN` | Scheduled FinClaw work; mirrors the internal token when empty |

The full split of generated vs operator-supplied keys is [env-reference.md](./operations/env-reference.md).
