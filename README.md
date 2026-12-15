[English](./README.md) | [简体中文](./README.zh-CN.md) | [繁體中文](./README.zh-TW.md)

# FinHub

> **Let your coding agent install FinHub.** Paste this into your coding agent:
>
> ```
> Run `curl -fsSL https://raw.githubusercontent.com/finogeeks/finhub-whitelabel/main/docs/agent-setup.md`, read all of it, and set up FinHub for me.
> ```
>
> The agent follows [`docs/agent-setup.md`](./docs/agent-setup.md), which uses the same install sequence as [Quick start](#quick-start). The install pauses once for the supplier license and the model key, so it cannot finish unattended.


### Enterprise-grade, multi-tenant agent governance. Run it on-premises on your corporate servers.

<p align="center">
  <img src="./docs/assets/superagent-hero-en.gif" alt="FinHub Super Agent workflow: a request becomes a mandate, ticket, and assignment, passes approval with evidence, is dispatched to FinClaw with Codex, Hermes, DSH, and pi-agent ready, and returns the result" width="100%">
</p>

<p align="center">
  <a href="./docs/assets/superagent-hero-v0.1.mp4"><b>Watch the 1080p Super Agent walkthrough (MP4)</b></a>
</p>

**FinHub is an enterprise-grade, multi-tenant agent governance platform, built to run on-premises on corporate servers.** It is easy to deploy and to customize locally, with Docker Compose or Kubernetes, and with optional self-monitoring. Identity, policy, approvals, skills, and audit live in FinHub. The agent runtime plugs in behind one adapter contract, so you run FinClaw today and add Hermes, Codex, DSH, OpenClaw, or pi-agent without rewriting governance. One hub governs many agent harnesses, and Super Agents ground AI in your business on your own servers, under your brand.

This repository is the **public white-label template**: fork it, put your name, logo, and persona pack on it, and point a deploy (or a coding agent) at your vendor offline release.

[Why FinHub](#why-finhub) · [Runtime neutral](#agent-runtime-neutral) · [Agent collaboration](#same-owner-agent-collaboration) · [Super Agent](#super-agent-work-layer) · [FinSafe](#finsafe-lightweight-sandbox-as-a-service) · [Honeytokens](#honeytokens-decoy-credentials) · [Architecture](#architecture) · [White-label](#white-label-and-branding) · [Quick start](#quick-start) · [Product page](https://finaios.ai/en/products/finhub/)

---

## Why FinHub

| | Capability | What you get | Read more |
|---|---|---|---|
| 1 | **Agent runtime neutral** | One control plane, any agent harness. FinClaw ships as the runtime; Hermes, Codex, DSH, OpenClaw, and pi-agent attach on the same claw API. | [Runtimes](./docs/capabilities.md#runtimes) |
| 2 | **Same-owner agent collaboration** | If you own several agents, your FinClaw agent knows the others and can hand one of them a task, even on a different harness, over signed A2A. Only agents owned by the same user are allowed. | [Collaboration](#same-owner-agent-collaboration) |
| 3 | **Super Agent work layer** | A big request becomes a clear plan: what is allowed, the pieces of work, who does each piece, and a person's approval where policy asks for one, with a record of what happened. Originates from the DeepSeek Super Agent prototype; FinHub's own implementation, not a DeepSeek affiliation. | [Super Agent](./docs/capabilities.md#super-agent-work-layer) |
| 4 | **FinSafe sandbox-as-a-service** | Every agent action runs in its own short-lived, fenced-off space that the operating system enforces, so a misbehaving tool cannot freely reach the rest of the server. No microVM or container per sandbox. On by default on the server. | [FinSafe](./docs/capabilities.md#finsafe) |
| 5 | **OpenLoop commitments** | Ask the agent to come back later, for example to remind you to take medicine in three hours, or to write a Tesla market research report after the close on earnings day. At the set time, up to 30 days out, the same conversation wakes up, does the follow-up once, and posts the result in that thread. | [Open loop](./docs/acceptance.md#open-loop) |
| 6 | **Async actor pattern and A2A** | Like Grok Bot, you can keep sending messages while the agent is still working. Each conversation is handled in order by one worker, so messages never trip over each other. Replies stream in as they are written, long runs can pick up where they left off, risky actions wait for a person's approval, and agents hand work to each other without sharing your password. | [Async actor](./docs/capabilities.md#async-actor-pattern) |
| 7 | **E-mail Reloop** | People can email an agent and get its reply by email, each user and agent with its own mailbox on a mail server you host and a domain you have verified. | [Email channel](./docs/operations/email-channel.md) |
| 8 | **Self-monitoring and supervised self-heal** | Optional monitoring that watches FinHub's health on your own servers, sends alerts to the chat or email tools your team uses, and suggests repairs that run only after a person approves them. | [Monitoring](./docs/operations/monitoring.md) |
| 9 | **Honeytokens** | Optional fake credentials left as bait. If an agent picks one up, you get a record, an alert, or a stopped run, depending on the mode. Off by default. | [Honeytokens](./docs/operations/honeytokens.md) |
| 10 | **Governance and security by default** | Tenant-aware roles, write-once audit, separate-channel approvals, caps, a kill switch, prompt-injection wrapping, and redaction. | [Governance](./docs/capabilities.md#governance-identity-and-audit) |
| 11 | **Reviewed skills** | Pre-install scanning grouped with the OWASP Agentic Skills Top 10, human review, pluggable scanners, FinSkills Hub. | [Skills](./docs/capabilities.md#skills-templates-and-tools) |
| 12 | **Easy local deploy and customization** | Your brand and persona pack, on-premises on corporate servers, with Docker Compose or Kubernetes (Helm), offline installs, and coding-agent deploy skills. | [Platform tour](./docs/platform.md#deploy-it-your-way) |

---

## Agent runtime neutral

<p align="center">
  <img src="./docs/assets/finhub-callout-hub.webp" alt="Super Agent at the center, connected to FinClaw, Codex, Hermes, DSH, and pi-agent" width="88%">
</p>

**One control plane, any agent harness.** FinHub keeps identity, policy, approvals, skills, and audit on its side and hands work to a runtime through one claw API contract. The admin console, the write-once record, and the skill rules do not move when you change harness. A fleet manager starts, routes, and restarts runtime instances, with placement shared, per tenant, or mixed.

| Runtime | On FinHub |
|---------|-----------|
| **FinClaw** | Ships as the runtime FinHub runs: multi-user from the first request, with tools, memory, skills, cron, MCP, sub-agents, and a CLI for a staff computer. |
| **Hermes** | Same claw API with Hermes as the loop; each broker confined by FinSafe. |
| **Codex** | Same claw API in front of the Codex app server; FinSafe around the child process. |
| **DSH** | Same claw API in front of DeepSeek Harness (dsh); one harness process per session. |
| **OpenClaw** | Adapter slot for teams that already run that harness. |
| **pi-agent and others** | Open adapter slots on the same contract. |

Switch or mix runtimes per tenant without rewriting governance. Details: [`docs/capabilities.md#runtimes`](./docs/capabilities.md#runtimes) and [`docs/platform.md#the-runtimes`](./docs/platform.md#the-runtimes).

## Same-owner agent collaboration

**If you own several agents, they can find each other and pass work along, even when they run on different agent harnesses.** One user can own several agents, each on the harness that suits the job: FinClaw, Hermes, OpenClaw, Codex, DSH, or an external A2A endpoint. On every turn, FinHub gives a FinClaw agent a sibling list of the other agents that user owns, with each one's id, name, harness, and description. The agent can then delegate a task to one of them over signed A2A through FinHub's managed gateway. It does this with `a2a_send` to the self-workspace peer, carrying a delegation token issued for that turn.

The gateway enforces the boundaries:

- **Same owner only.** Only agents owned by the same user are admitted.
- **No self-calls.** An agent cannot call back into itself.
- **Bounded hops.** Delegation depth is capped; the shipped config sets 4 hops.
- **Separate sessions.** Delegated sessions stay separate per tenant and per user.

**Use case.** You own two agents: a FinClaw agent for everyday questions and a Codex agent for code. You ask the FinClaw agent to fix a failing script. It sees your Codex agent on its list, hands the coding task to it over signed A2A through FinHub's gateway, and the work stays with agents you own. It cannot hand the task to another user's agent, and it cannot call itself.

FinClaw agents start these delegations. Agents on the other harnesses, and external A2A agents, receive them. Each delegation is one turn, for one user. The shipped config turns the sibling list on. It can be disabled, and the code default is off when the setting is absent. Related docs: [async actor pattern](./docs/capabilities.md#async-actor-pattern) and acceptance rows AA-05 and CH-07 in [`docs/acceptance.md`](./docs/acceptance.md#channels).

## Super Agent work layer

**Super Agent takes a big request, one that needs more than a single reply, and turns it into planned work that people can approve and check afterwards.** It splits the request into pieces, decides which agent does each piece, holds any step that needs a person's approval, and keeps a record of how the result was judged.

FinHub Super Agent originates from the DeepSeek Super Agent prototype. It is FinHub's own implementation, not DeepSeek's code, and it is not a DeepSeek affiliation.

**Use case.** A manager asks for a quarterly review of vendor contracts. Super Agent records what the agents may and may not do for this job (the mandate), splits the job into tickets such as collecting the contracts and summarizing the risks, assigns each ticket to an agent on the tenant's runtime, and sends any step that policy holds to a person in the approval inbox. When the work is done, the result and how it was judged (the eval) are on record.

Here is how a request moves through it:

```
Request ─▶ Mandate ─▶ Ticket ─▶ Assignment ─▶ Approval inbox + evidence ─▶ /ai/wake ─▶ Runtime (FinClaw · Hermes · Codex · DSH · pi-agent) ─▶ Result + Eval
```

| Object | Role |
|--------|------|
| **Mandate** | The authority and bounds for a piece of work: what agents may do and must not do. |
| **Ticket** | One unit of that work. |
| **Assignment** | Which agent or runtime takes the ticket. |
| **Eval** | How the result is judged. |
| **Approval inbox** | Where a person accepts or refuses a step that policy holds. |

The mandate authorizes dispatch to your tenant's runtime behind the adapter. Approvals, audit, caps, and the kill switch stay on FinHub whichever runtime runs the ticket. Score the screens your release ships with rows SA-01 to SA-06 in [`docs/acceptance.md`](./docs/acceptance.md#super-agent). Details: [`docs/capabilities.md#super-agent-work-layer`](./docs/capabilities.md#super-agent-work-layer).

## FinSafe: lightweight sandbox-as-a-service

When an agent runs a command or calls a tool, that action should not be able to touch files, networks, or resources it has no business touching. Many agent platforms do this by giving each sandbox its own microVM or Docker container. **FinSafe takes a lighter path.** Every agent action runs in its own short-lived cell enforced by the operating system. There is one sandbox per execution, not a long-lived VM left idle between steps. On FinHub servers these cells are Sandbox-as-a-Service and **on by default**.

**Use case.** An agent is asked to summarize a report and runs a script to do it. The script runs inside its own FinSafe cell. If that cell's policy denies network access, the script cannot reach the network, and it only sees the files the policy allows. When the step is done, the cell is gone.

| Platform | How the cell is enforced |
|----------|--------------------------|
| **Linux** | Namespaces (bubblewrap), seccomp, cgroup v2, optional Landlock |
| **macOS** | Seatbelt |
| **Windows** | AppContainer, or a restricted token on the desktop substrate |

- **Per-policy network.** Each policy chooses deny, host, proxy, or an allowlist. On the proxy path, credentials stay outside the cell and only placeholders go in.
- **Deterministic and attested.** Intent compiles to a deterministic plan with a policy hash, and every execution produces attestation and audit records.
- **Learn, then enforce.** Audit (learning) mode records what would have been denied before you tighten the rules.
- **One shape, server and desktop.** The same policy and audit shape covers server cells and the desktop substrate.
- **Every harness confined.** FinClaw tool calls run in cells, and so do the Hermes, Codex, and DSH child processes.

Cells share the host kernel; the boundary is these OS controls, not hardware isolation. FinHub itself still deploys with Docker Compose or Helm. FinSafe decides *how* a process runs. [FinGuard](./docs/capabilities.md#adjacent-products), when you wire it, decides *whether* a business write happens. Details: [`docs/capabilities.md#finsafe`](./docs/capabilities.md#finsafe) and [`docs/platform.md#finsafe`](./docs/platform.md#finsafe).

## OpenLoop: proactive commitments

**OpenLoop lets you ask an agent to come back to something later, once, in the same conversation.** A user, or the agent on that chat, leaves a **one-time follow-up** with an instruction and a due time **within 30 days**. At that time FinHub wakes **the same conversation**, runs the instruction with tools, and writes the result back in that thread.

**Use cases.**

- "Remind me to take my medicine in three hours." The agent confirms the time and does not remind you now. Three hours later, the same conversation wakes up and posts the reminder there.
- "After the market closes on the day Tesla publishes its quarterly results, write me a market research report on Tesla here." You set that follow-up for a time after the expected release, within 30 days. At that time the same conversation wakes up, looks at what Tesla published, and writes the report in that thread. OpenLoop wakes at the time you set. It does not watch for the earnings release and start by itself when the results appear. If you had asked for "every Thursday", that repeating job would go to the schedule (cron) instead.

- **Signed wake.** The wake is authenticated with `OPEN_LOOP_WAKE_JWT_SECRET`, which `gen-secrets.sh` mints.
- **No silent fallback.** A runtime that does not advertise open-loop wake returns a clear unsupported error instead of quietly running elsewhere.
- **Consent first.** Nothing goes out on a channel until that channel has consent.
- **Quiet hours.** A wake inside the window waits until the window ends.
- **Renew, list, and cancel.** Follow-ups are listed per tenant; the one waking right now cannot be cancelled.
- **Not cron.** Repeating work belongs on the durable schedule.

Details: [`docs/acceptance.md#open-loop`](./docs/acceptance.md#open-loop) (rows OL-01 to OL-07) and [`docs/capabilities.md#open-loop`](./docs/capabilities.md#open-loop).

## Async actor pattern

**Like Grok Bot, talking to the agent does not block you: you can keep sending the next message while it is still working.** Each conversation has one worker, and it takes that conversation's messages in turn, so the chat stays orderly even when messages, approvals, and other agents are involved. In technical terms, each agent run is an actor that takes work asynchronously for one session.

**Use case.** You ask an agent to draft a proposal, then, before it finishes, you send "also add pricing" and then a different request, such as a summary of yesterday's notes. You do not have to wait for the first reply before sending the next one. Those later messages do not start a second worker that competes with the first. When the runtime supports the session mailbox, sending returns immediately and the message waits its turn. You get the replies in that conversation, in order, streaming in as they are written. Separate conversations each have their own worker, so work in one chat does not hold up another. If the draft needs a supervised action, such as saving a file to a shared location, the agent pauses and a person approves or refuses on a separate channel. The agent cannot approve itself.

- **One worker per session.** A second message waits, or sits in the session mailbox, instead of starting a competing worker.
- **Streaming and checkpoints.** Replies stream as chunks; long and scheduled runs resume from a durable checkpoint when enabled.
- **Out-of-band approvals.** Supervised tool calls wait for a person on a separate channel with its own token (`INTERNAL_APPROVAL_RESOLVE_TOKEN`). The acting agent cannot approve itself.
- **Signed agent-to-agent delegation (A2A).** Each delegation token is issued for one turn and bound to the user, tenant, source agent, session, and hop depth. It is signed with the deployment's `A2A_DELEGATION_SIGNING_KEY`, an HMAC shared secret held inside your deployment. Tokens supplied by a caller are stripped, and no user credential is copied into the callee. Delegation reaches [sibling agents](#same-owner-agent-collaboration) and external A2A agents, always within the same user.
- **Sub-agents, schedules, and budgets.** A parent hands a slice to a child with its own workspace; cron jobs run on Restate and survive restarts; every run stops at an iteration, token, or cost cap.

Details: [`docs/capabilities.md#async-actor-pattern`](./docs/capabilities.md#async-actor-pattern) and [`docs/acceptance.md#async-actor`](./docs/acceptance.md#async-actor).

## E-mail Reloop: the agent mailbox channel

**With email Reloop, people can work with an agent by email: they send it a message, and it replies in the same email thread.** The optional `email-connector`, backed by **self-hosted Reloop**, gives each user and agent pair its own mailbox, one per `(tenant, user, agent)`, on one verified sending domain (**bind model A**: at most one sender address bound per tenant at a time).

- Inbound mail arrives on **HMAC-signed Reloop webhooks** and reaches the agent on that email thread.
- Outbound replies leave through FinHub delivery from your verified domain.
- Everything runs on your infrastructure. The connector is off by default, and stopping it never stops web chat.

**Use case.** A colleague who lives in their inbox emails their agent a question. The agent receives it on that email thread and replies by email from your verified domain, so the colleague never has to open the web chat.

Setup, DNS, and verification: [`docs/operations/email-channel.md`](./docs/operations/email-channel.md).

## Self-monitoring and supervised self-heal

**FinHub can keep an eye on its own health on your servers, tell your team when something breaks, and suggest a fix that a person approves.** FinHub supports self-monitoring on your own servers. The monitoring stack is optional: reuse the Prometheus you already run, or deploy Prometheus, Alertmanager, and Grafana with the release.

- **Metrics and alerts.** Reuse your Prometheus (path A) or deploy Prometheus, Alertmanager, and Grafana (path B). Alerts include `FinHubFinOpsAdapterProbeFailed` and `FinHubFinOpsCapabilityRegression`. See [`docs/operations/monitoring.md`](./docs/operations/monitoring.md).
- **Diagnostics.** `doctor.sh` in the release checks the stack after every bring-up and upgrade.
- **Incident routing.** Slack, Feishu, SMTP email, DingTalk, WeCom, or a generic JSON webhook. See [`docs/operations/finops-notifications.md`](./docs/operations/finops-notifications.md).
- **`finops-staff`.** Receives Alertmanager webhooks, diagnoses them, and runs **human-approved, allowlisted** repairs such as `log_rotate`, `fleet_restart`, and `fleet_set_desired_replicas`. Policy defaults to `readonly`; auto-act and closed-loop stay off (`FINOPS_STAFF_AUTO_ACT_DISABLED=true`, `FINOPS_STAFF_CLOSED_LOOP_ENABLED=false`). Stopping it never stops chat. See [`docs/operations/finops-staff.md`](./docs/operations/finops-staff.md).

**Use case.** Overnight, a tenant's agent runtime stops answering its health check. If monitoring is enabled, an alert fires and is routed to the channel your team chose, such as Slack or email. If `finops-staff` is enabled, it diagnoses the alert and proposes a repair from its allowlist, such as restarting the runtime. Nothing is repaired until a person approves it, and chat itself is not affected by stopping `finops-staff`.

## Honeytokens: decoy credentials

**Honeytokens are fake credentials left as bait. If an agent picks one up, you find out.** They are optional and ship turned off. FinSafe plants the standard bait where an agent could reach it. If bait shows up in content the model is about to read, a connected scanner reacts according to the tenant's mode.

**Use case.** An agent is asked to look through a workspace, and while doing so it reads a decoy credential that FinSafe planted there. When that decoy shows up in content the model is about to read, the scanner notices. In `shadow` mode the trip is only recorded, so your team can review it later. In `alert` mode your team also gets an alert. In `deny` mode the run stops in that scanner. Either way, you learn that an agent went somewhere it should not.

The three modes:

| Mode | What happens |
|------|--------------|
| `shadow` | The trip is recorded and the run continues. |
| `alert` | The trip is recorded and an alert is raised. |
| `deny` | The run stops in that scanner, and later turns of the session can be blocked. |

Honeytokens ship **off** (`enabled: false`, `tenants: {}`). You enable them per deployment and per tenant. Start in `shadow` or `alert`, and move to `deny` only after reviewing false positives. They add a layer on top of FinSafe confinement. They do not block the read itself, and they miss an agent that never touches the bait. Follow [`docs/operations/honeytokens.md`](./docs/operations/honeytokens.md) with the [setup](./skills/finhub-honeytokens-setup/SKILL.md) and [verify](./skills/finhub-honeytokens-verify/SKILL.md) skills. That guide also records a release caveat: delivering FinHub-issued bundles to scanners waits on a host-side bundle command in a FinHub release.

## More enterprise capabilities

- **Governance and security by default.** Tenant-aware identity with platform, tenant, and reviewer roles; mandates and separate-channel approvals; concurrency, rate, token, and cost caps; a kill switch; a write-once conversation record the database will not edit or delete; FinSafe confinement for server runtimes by default; and optional [honeytokens](#honeytokens-decoy-credentials).
- **Safer model inputs and records.** Untrusted tool and web content is wrapped as untrusted before it reaches the model. Secrets in tool output and audit lines are redacted before storage. Semantic and episodic memory stay inside the tenant and the user, and outbound HTTP honors a domain allowlist. See [`docs/platform.md#security-you-can-explain-to-a-buyer`](./docs/platform.md#security-you-can-explain-to-a-buyer).
- **Your models, your catalogue.** The model catalogue lives in your database. You can mix providers, including models you host, and users pick a model per conversation. See [`docs/platform.md#why-teams-pick-it`](./docs/platform.md#why-teams-pick-it).
- **OWASP-scanned skills and FinSkills Hub.** Every skill is scanned before install, with findings grouped by the OWASP Agentic Skills Top 10. A human review gate, quarantine, version diffs, and rollback follow. You can plug in a private scanner without forking the hub, and AGPL scanners stay unloaded unless you allow them. See [`docs/capabilities.md#skills-templates-and-tools`](./docs/capabilities.md#skills-templates-and-tools).
- **Rich, interactive turns.** MCP-UI cards render inside the thread. An ambiguous request gets a multiple-choice question with up to eight options in the same turn, and files the agent writes come back as download cards. See [`docs/platform.md#users`](./docs/platform.md#users).
- **Multi-channel reach.** Web and AG-UI, mobile web at `/mobile/`, inbox and push, Feishu/Lark, DingTalk, WeCom, Reloop email, and signed A2A. See [`docs/platform.md#channels`](./docs/platform.md#channels).
- **White-label and sovereign deploy.** Your brand and persona pack, Docker Compose and Helm, offline and air-gapped installs, and coding-agent deploy skills in [`skills/`](./skills/). See [`docs/platform.md#deploy-it-your-way`](./docs/platform.md#deploy-it-your-way).

## Architecture

<p align="center">
  <img src="./docs/assets/finhub-architecture.svg" alt="FinHub architecture: teams use FinHub chat; governance and the Super Agent work layer sit above a runtime adapter with FinClaw and Hermes, Codex, DSH, and pi-agent slots; FinSafe and FinGuard guard execution and enterprise actions" width="100%">
</p>

Teams reach FinHub chat on the web, mobile, email, and IM. FinHub governance decides who may run what; the Super Agent work layer organizes the work; the runtime adapter hands it to FinClaw or another harness. Server runtimes run inside **FinSafe** cells, and **FinGuard**, when you wire it, decides each enterprise write. Operator view: [`docs/capabilities.md#where-the-pieces-sit`](./docs/capabilities.md#where-the-pieces-sit).

## White-label and branding

<p align="center">
  <img src="./docs/assets/live-finhub-login.webp" alt="FinHub white-label login screen with persona cards" width="88%">
</p>

FinHub is easy to customize locally. Product name, login hero, logo, and persona pack are yours on Docker or Kubernetes. Seeds live in this repo ([`branding/`](./branding/), [`persona-templates.json`](./persona-templates.json)); day-2 edits stay in the admin console. Validate and render a static login preview with [`skills/finhub-brand/SKILL.md`](./skills/finhub-brand/SKILL.md); generated previews live in [`artifacts/brand-preview/`](./artifacts/brand-preview/). Guides: [`docs/customize.md`](./docs/customize.md) and [`docs/admin-and-whitelabel.md`](./docs/admin-and-whitelabel.md).

---

## Learn more

- Product tour for users and administrators: [`docs/platform.md`](./docs/platform.md) ([简体中文](./docs/platform.zh-CN.md), [繁體中文](./docs/platform.zh-TW.md))
- Operator inventory and defaults: [`docs/capabilities.md`](./docs/capabilities.md) ([简体中文](./docs/capabilities.zh-CN.md), [繁體中文](./docs/capabilities.zh-TW.md))
- White-label acceptance check-off: [`docs/acceptance.md`](./docs/acceptance.md) ([简体中文](./docs/acceptance.zh-CN.md), [繁體中文](./docs/acceptance.zh-TW.md))
- Product page: [FinHub on finaios.ai](https://finaios.ai/en/products/finhub/)

**FinHub** is the customer-facing product name. Upstream offline releases may still use `chatkit` in image or compose names — that is expected.

## Quick start

**Coding agents** — start at [`AGENTS.md`](./AGENTS.md) (skill order, tarball dependency, secret rules), then load [`skills/finhub-deploy/SKILL.md`](./skills/finhub-deploy/SKILL.md). Human-readable deploy flow: [`docs/agent-deploy-runbook.md`](./docs/agent-deploy-runbook.md).

1. **Prereqs** — Docker Engine + Compose v2; the vendor manifest, bundle, architecture, and trusted keys for `./scripts/release/finhub-install-bundle.sh`; `LLM_API_KEY`; `DEPLOYMENT_LICENSE_KEY` and `DEPLOYMENT_LICENSE_CIPHER` come bundled in a default release, or from the supplier. This repo does not mint those.
2. **Clone** — `git clone https://github.com/finogeeks/finhub-whitelabel` (or use this repo as a GitHub template).
3. **Customize** — see [`docs/customize.md`](./docs/customize.md).
   - Product copy + auth chrome → [`branding/platform-settings.json`](./branding/platform-settings.json)
   - Logos → [`branding/assets/`](./branding/assets/)
   - Persona starter pack → [`persona-templates.json`](./persona-templates.json)
   - Host / TLS → [`deploy/compose/`](./deploy/compose/) or [`deploy/helm/`](./deploy/helm/)
4. **Validate & preview** — `./scripts/validate-artifacts.sh` (no network); optional brand preview via [`skills/finhub-brand/SKILL.md`](./skills/finhub-brand/SKILL.md).
5. **Public entry** — from the unpacked release (manifest, bundle, arch, trusted keys):

   ```bash
   ./scripts/release/finhub-install-bundle.sh \
     --manifest <manifest> \
     --bundle <bundle> \
     --arch amd64 \
     --trusted-keys <trusted-keys>
   ```

   `--arch` is `amd64` or `arm64`. Trusted keys come from the vendor, not from inside the bundle.
6. **Start** — the only start command is `./scripts/fleet.sh up -d`, after `init-env.sh`, `gen-secrets.sh`, the license check and `LLM_API_KEY`, `preflight-env.sh`, and `load-images.sh`. An agent stops until `DEPLOYMENT_LICENSE_KEY`, `DEPLOYMENT_LICENSE_CIPHER`, and `LLM_API_KEY` are present, then resumes at `preflight-env.sh`. Load [`skills/finhub-deploy/SKILL.md`](./skills/finhub-deploy/SKILL.md).
7. **Brand** — after `./scripts/doctor.sh` is clean: `./scripts/apply-whitelabel.sh "$WL_REPO"` (branding mount, persona sync, admin bootstrap, platform-settings PUT, logo upload).
8. **Accept** — [`skills/finhub-verify/SKILL.md`](./skills/finhub-verify/SKILL.md) scores every Core row in [`docs/acceptance.md`](./docs/acceptance.md) as Pass, Fail, or N/A.

First-time install detail: [`docs/operations/install.md`](./docs/operations/install.md). Environment keys: [`docs/operations/env-reference.md`](./docs/operations/env-reference.md). Upgrade, backup, and teardown: [`docs/operations/day-2-ops.md`](./docs/operations/day-2-ops.md). Post-deploy checks: [`docs/smoke-checklist.md`](./docs/smoke-checklist.md).

## Repository layout

```
README.md
AGENTS.md                      # coding agent entry (skills + tarball dependency)
branding/
  platform-settings.json       # Option B auth / product chrome seed
  theme-tokens.json            # design SoT only (_consumed_by_chatkit: false)
  assets/                      # your mark, wordmark, favicon, OG
  README.md
persona-templates.json         # starter pack (pin + one-shot replace)
deploy/
  compose/                     # mounts, PERSONA_TEMPLATE_CONFIG_PATH, sync profile
  helm/                        # values + ConfigMap stubs
  monitoring/                  # Prometheus / Alertmanager / Grafana snippets
  oauth-provider.env.example   # opt-in OAuth only
docs/
  assets/                      # README hero GIFs, MP4s, architecture and product visuals
  platform.md                  # customer tour of the platform (en / zh-CN / zh-TW)
  acceptance.md                # deploy check-off table (en / zh-CN / zh-TW)
  capabilities.md              # operator inventory (en / zh-CN / zh-TW)
  agent-deploy-runbook.md      # zero-to-running (en / zh-CN / zh-TW)
  operations/
    install.md                 # bundle → license stop → fleet.sh up -d → apply-whitelabel
    env-reference.md           # auto-generated vs human-supplied secrets
    email-channel.md           # optional Reloop email channel (off by default)
    monitoring.md              # optional Prometheus / Alertmanager / Grafana
    finops-staff.md            # optional supervised self-heal
    finops-notifications.md    # alert channels
    day-2-ops.md               # upgrade, backup, teardown
    honeytokens.md             # optional bait + scanners (off by default)
  persona-pack-pin.md
  admin-and-whitelabel.md      # admin logo/copy + preset skills vs seeds
  customize.md
  smoke-checklist.md
  brand-preview.md             # post-deploy screenshot comparison
skills/
  finhub-deploy/SKILL.md       # primary agent entrypoint (this repo)
  finhub-verify/SKILL.md       # Core rows in docs/acceptance.md
  finhub-monitoring/SKILL.md   # optional metrics + finops-staff wiring
  finhub-honeytokens-setup/SKILL.md
  finhub-honeytokens-verify/SKILL.md
  finhub-brand/SKILL.md        # brand validate + static login preview
scripts/
  validate-artifacts.sh        # presence + JSON + branding validator
  validate-branding.py
  preview-login.py
  capture-preview-screenshots.py
tests/                         # pytest for the branding validator
artifacts/
  brand-preview/               # generated preview HTML + PNGs (committed after generation)
```

## Reference deploy

A finished FinHub skin is live at [finhub.finaios.ai](https://finhub.finaios.ai) (Finogeeks reference — not a required hostname for your fork). Product page: [FinHub on finaios.ai](https://finaios.ai/en/products/finhub/).

## Admin UI and this repo

Logo, product copy, and **Sync preset skills** stay available in the FinHub admin console after a white-label deploy. `apply-whitelabel.sh` writes the product copy and logo, keeps later Admin edits on re-run, and never touches the skill catalog. See [`docs/admin-and-whitelabel.md`](./docs/admin-and-whitelabel.md).

## Pack sync (summary)

Persona **replace** uses `/app/bin/sync-platform-persona-templates` inside the **offline release** image — not reimplemented in this repo. After `doctor.sh` is clean, `./scripts/apply-whitelabel.sh "$WL_REPO"` pins the pack and runs that sync. What the pin means: [`docs/persona-pack-pin.md`](./docs/persona-pack-pin.md).

## What this repo does not contain

- No FinHub-named patches inside the upstream `chatkit-web` or `chatkit-middleware` images
- No required `finhub.finaios.ai` host defaults in deploy config
- No application source — seeds, mounts, and deploy overlays only
- No offline release images or bundle scripts (`finhub-install-bundle.sh`, `init-env.sh`, `gen-secrets.sh`, `preflight-env.sh`, `load-images.sh`, `fleet.sh`, `doctor.sh`, `apply-whitelabel.sh`) — those ship in the vendor release (see [`AGENTS.md`](./AGENTS.md))

## Hosted edge

finai-os-site (the marketing site at [finaios.ai](https://finaios.ai/en/products/finhub/)) and finaios-embed ([embed.finaios.ai](https://embed.finaios.ai/)) are Finogeeks' hosted edge. They are not part of this on-prem download. Cloning this template and running the release does not deploy that site or that embed worker.

## Support path

Customize artifacts here → `./scripts/release/finhub-install-bundle.sh` in the unpacked release → the start sequence in [`docs/operations/install.md`](./docs/operations/install.md) → `./scripts/apply-whitelabel.sh` → [`skills/finhub-verify`](./skills/finhub-verify/SKILL.md). Optional finops-staff alerting is off by default ([`docs/operations/finops-staff.md`](./docs/operations/finops-staff.md)). OAuth stays off unless you ask for it ([`deploy/oauth-provider.env.example`](./deploy/oauth-provider.env.example)).
