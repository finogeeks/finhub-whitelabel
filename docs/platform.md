[English](./platform.md) | [简体中文](./platform.zh-CN.md) | [繁體中文](./platform.zh-TW.md)

# What FinHub gives you

**FinHub is the control center for your company's AI agents.** People talk to agents in the browser, on a phone-sized web app, and in the chat tools your company already uses. Your team decides who may use which agent, which skills are allowed, which models are in the catalogue, and what record is left behind. The stack runs on your own servers, with Docker or Kubernetes.

This page is the product tour. It is written for the people who will use FinHub and for the people who decide whether to try a white-label deploy. Operator defaults, switches, and smoke checks live in the [capability catalog](./capabilities.md).

Product page: [FinHub on finaios.ai](https://finaios.ai/en/products/finhub/). A finished skin is live at [finhub.finaios.ai](https://finhub.finaios.ai). Clone this template, put your name and mark on it, and bring up your own instance from the vendor release.

## Why teams pick it

- **One place for many agents.** Templates, skills, and tools are governed together. Loosening one does not quietly undo the others.
- **Your models, your catalogue.** The model list lives in your database. Mix providers, including models you host, and pick a model per conversation.
- **A record that stays put.** Every conversation is appended to a store the database will not edit or delete. Summaries and memory are derived from that record.
- **A runtime you can swap.** FinClaw is the agent server FinHub runs today. Hermes, Codex, dsh, and openclaw sit on the same adapter, so policy and audit stay put when the harness changes.
- **Confinement by default on the server.** Each server-side execution can run in a FinSafe cell: its own filesystem, network, and resource rules.
- **Your brand.** Product name, login hero, logo, and persona pack are yours. The admin console stays available after the white-label seed.

## For the people who chat

The user app is the site root. A mobile web app is served at `/mobile/`. Both speak the same AG-UI stream: replies arrive as chunks, tool steps show up as they happen, and rich MCP-UI cards can render inside the thread.

| What you can do | Where it shows up |
|-----------------|-------------------|
| Sign in, register, and bind Feishu | Auth screens. Public signup can add a Cloudflare Turnstile check when you set it. |
| Chat, scroll history, and pick up a thread | Chat and history |
| Approve a step the agent is waiting on | Approvals. The approval is a separate call, so the agent cannot approve itself. |
| See what arrived while you were away | Inbox and push |
| Upload files and download what the agent produced | Uploads and download cards in the thread |
| Walk through first-run setup | Onboarding, including the persona you pinned |
| Install skills and see the ones that are yours | Skills and My skills |
| Work with more than one agent | Agents and workspace |
| Ask the agent to clarify | A multiple-choice question, up to eight options, in the same turn |
| Search earlier sessions | Session search inside the runtime |

When a request is ambiguous, the agent asks before it spends the rest of the turn. Files it writes in the workspace come back as download cards.

## For the people who administer

The admin console is at `/admin/`. It is in English and Chinese. Two roles sign in: a **platform admin** (listed by email when you bootstrap) and a **tenant admin**. A custom skill role does not by itself open this console.

| Console job | What it controls |
|-------------|------------------|
| Tenants and deployments | Create tenants, start and stop a runtime, sync policy into a running claw, set replica count on Kubernetes |
| Members | Accounts, workspaces, and who is a tenant admin |
| Models | Provider, model, and key in your catalogue, plus generation defaults (max tokens, temperature) |
| Domain allowlist | Which external hosts the HTTP and web-fetch tools may call |
| Skills | Upload, approve, activate, disable, and delete. Sync the preset catalog when you want the market refreshed |
| Channels | Feishu and DingTalk connector settings in the console. WeCom and email are platform connectors you enable with the stack |
| Logo and wording | Product name and login hero. The logo is an upload in this screen, not a file path in git |

Identity can also act as an OAuth provider for an embedded or third-party app. That switch stays off until you ask for it.

## Agents that keep working

A chat turn is not the only way work starts.

- **Schedules.** An agent can run at a set time. On the server the clock is Restate, so a restart does not drop the job. Each run is recorded under that agent's policy and can resume from a durable checkpoint when checkpoints are on.
- **Open loop.** A person, or the agent, can leave a commitment that wakes later. Nothing is sent until that channel has consent. Quiet hours defer the wake to the end of the window. Renew and cancel are part of the same list. The wake is signed, and it only fires on a runtime that advertises open-loop wake (FinClaw, the tenant's harness, or Hermes).
- **Long work.** The agent loop can take many tool steps inside a token and cost budget. A parent agent can hand a slice to a sub-agent with its own workspace and session, then hear back when that slice finishes.
- **Agent to agent.** Delegation is signed. One agent can pass work to another without copying a user's password into the callee.
- **Documents.** The platform stores workspace documents and can fetch, extract, validate, and export them. PDF export uses Marp. Slides-to-PDF through LibreOffice is not part of the current stack.

## Skills, reviewed before they run

Agents install skills the way people once installed browser extensions. FinHub checks them first.

The built-in skill service is the catalog, the install list, and the moderation queue. **FinSkills Hub** is the enterprise catalogue you can drop in on the same HTTP contract, on your own Postgres, with no extra message broker:

- Every submission is scanned in tiers: hash blocklists, fast static scanners (secrets, manifest shape, permission drift), and optional deeper scanners you turn on.
- Your risk policy maps findings to auto-approve, human review, or reject. Hard-coded secrets and similar findings can reject a skill outright.
- Reviewers see the queue, the diff against the last approval, a partial permission approval, quarantine, rollback, and site allow/block lists.
- Findings are grouped with the OWASP Agentic Skills Top 10.
- You can plug in a private scanner without forking the hub. AGPL scanners stay unloaded unless you explicitly allow them.
- The hub publishes the approved permission manifest for the runtime. A quarantined skill answers gone.

Preset skills sync from the release catalog in the admin console. Persona templates are a separate pack: they choose the starter role, they do not replace the skill market.

## Memory, search, and the record

- **Write-once conversations.** TimescaleDB plus NATS. Auditors read what was written.
- **Memory that is scoped.** Semantic search (embeddings, hybrid vector and text, diversity ranking) and episodic recall stay inside the tenant and the user. A dedicated tenant can use its own memory database.
- **Web search.** The runtime can search through SearXNG, which the Kubernetes chart can run in-cluster, or through a commercial search key you supply. Air-gapped installs leave SearXNG off.
- **Learning.** The runtime can stage and consolidate what it learned, still inside that user's scope.
- **Redaction.** Tool output and audit lines pass through redaction before they are stored. Sensitive paths and sensitive tools are called out in policy.

## Channels

| Channel | How it reaches people |
|---------|------------------------|
| Web and AG-UI | The main app. Structured events, not a single blocking blob. |
| Mobile web | Same stack, `/mobile/` |
| Inbox and push | Delivery keeps a durable inbox and can push when the person is away |
| Feishu / Lark | Connector in the stack, configured in admin |
| DingTalk | Connector in the stack, configured in admin |
| WeCom | Connector in the stack |
| Email | Optional Reloop mailbox per person and agent, one verified sending domain for the deployment |
| Agent-to-agent | A2A gateway when you enable it |

Slack in this template is an incident webhook for operators, not a place your staff chat with agents.

## The runtimes

A fleet manager starts, routes, and restarts the instance that does the work. Placement is shared, one runtime per tenant, or mixed. On Kubernetes that is a shared Service for a proof, or a StatefulSet per tenant when you are ready to scale. Chat is refused while a tenant's runtime has zero ready replicas.

| Runtime | What your users get |
|---------|---------------------|
| **FinClaw** | The agent server FinHub runs today. Multi-user from the first request. Tools, memory, skills, cron, MCP, sub-agents, and a CLI for a staff computer. |
| **Hermes** | Same claw API, with Hermes as the loop, each broker confined by FinSafe. |
| **Codex** | Same claw API in front of the Codex app server, with FinSafe around the child process. |
| **dsh** | Same claw API in front of DeepSeek Harness, one harness process per session, FinSafe around the child when that mode is on. |
| **openclaw** | An adapter slot on FinClaw for teams that already run that harness. |

All of them speak the same contract, so the admin console, the audit record, and the skill rules do not move when you change harness. Hermes, Codex, and dsh advertise health on the same port FinClaw uses. Session inbox on dsh can queue, steer, or interrupt a live turn.

FinClaw's own tools include web search, browser, HTTP (honor the domain allowlist), files, cron, skills, clarification questions, follow-ups, finance checks, A2A, and A2UI. Coding-style runs get a larger iteration and token budget than a short chat. Reasoning effort defaults to medium, and the chat UI can offer a picker when the model supports it.

## FinSafe

FinSafe is the box around the action. On Linux that is bubblewrap, seccomp, cgroup v2, and optional Landlock. On macOS it is Seatbelt. On Windows it is AppContainer, with a desktop console for staff machines. The same policy idea covers a local command, a managed fleet with signed policy, and sandbox-as-a-service for the platform.

Server runtimes in FinHub use that confinement for tool calls and for the Hermes, Codex, and dsh child processes. Credentials used on the proxy path stay outside the cell. An audit mode can record what would have been denied before you tighten the rules.

FinSafe decides *how* a process runs. When you later put FinGuard in front of a CRM or ERP, FinGuard decides *whether that business write happens*.

## Deploy it your way

Both tracks ship. They use the same images. Docker customers are not blocked by Kubernetes chart changes, and the Kubernetes chart does not remove the Compose path.

| Track | Fits | What you run |
|-------|------|----------------|
| **Docker Compose** | A VM, an air-gapped room, a first proof | `fleet.sh up` from the offline release, or from source. One default stack. Doctor and health checks included. |
| **Kubernetes (Helm)** | A private cluster, many tenants, scale-out | The chart renders the platform. Shared claw for a proof, or per-tenant StatefulSets. Ingress timeouts are set for long streams. Workspaces want shared storage; each claw pod wants its own disk. |
| **Offline** | No registry at install time | Load the tarball, or install the chart from the bundle and push images into your cluster registry. |

Infrastructure the stack expects: PostgreSQL, TimescaleDB, NATS, Redis, and Restate for schedules. Search and embeddings are optional. The chart can run SearXNG. Databases often stay outside the chart, pointed at by values.

Upgrades keep usable secrets. You bump the image tag, run migrations on boot, and restart tenant runtimes. On Kubernetes, replica counts reconcile without a stop-the-world restart.

White-label overlays from this repository — branding, persona pack, Compose and Helm values — apply on either track. See [install](./operations/install.md) and the [deploy skill](../skills/finhub-deploy/SKILL.md).

## Security you can explain to a buyer

- Tenant and user on every request. There is no single-user mode.
- Quotas: concurrency, requests per minute, loop iterations, token budget, cost.
- Tool policy: read-only, supervised, or full. Supervised writes wait for a person.
- Prompt-injection checks wrap untrusted content before it reaches the model.
- Domain allowlists for outbound HTTP.
- Skill scan before install, then human review.
- Honeytokens: decoy credentials a scanner can watch. The release ships them off, with an empty tenant list, which registers no routes. Turning the flag on without a scanner and a real tenant list does not watch anything. The first mode to use is shadow or alert. Deny, which can refuse the next model call, waits until false positives have been reviewed.
- Optional bot check on public registration.
- Operator self-heal (finops-staff) can diagnose alerts. Unattended repair and closed-loop ticks stay off unless your security team has a separate agreement. Stopping that service does not stop chat.

## Try the white-label

1. Clone this repository and put your product name, login hero, logo, and persona pack in place. [Customize](./customize.md).
2. Point a deploy at your offline release. Docker or Helm, same branding.
3. Sign in, send a message, and watch the reply stream. [Smoke checklist](./smoke-checklist.md).

The [capability catalog](./capabilities.md) is the matching operator list: what is on, what stays opt-in, and how to tell that a control is actually watching.
