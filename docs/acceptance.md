[English](./acceptance.md) | [简体中文](./acceptance.zh-CN.md) | [繁體中文](./acceptance.zh-TW.md)

# FinHub acceptance table

Use this list when you deploy a white-label FinHub and check the product off. **Users** sign in to the app at `/` or `/mobile/` and work with agents. **Administrators** sign in at `/admin/` (platform admin or tenant admin). The same ID in the Chinese pages means the same row.

Tick **Pass** only when the "Pass when" column is true on your build. **Default** tells you whether a fresh on-prem install is expected to show it:

| Default | Meaning |
|---------|---------|
| Core | Expected on a normal white-label bring-up (license, model key, fleet up). |
| Opt-in | Shipped, and off until you turn that channel, provider, or service on. |
| This release | Confirm against your release notes. If the screen is absent, write "not in this build" and continue. Do not fail the Core rows for that. |

List the Opt-in and This release IDs a deploy turns on in [`deploy/enabled-capabilities.json`](../deploy/enabled-capabilities.json). Those rows must then reach Pass; the rest of the non-Core rows are N/A.

Product tour: [platform.md](./platform.md). Operator switches: [capability catalog](./capabilities.md). Honeytoken steps: [honeytokens](./operations/honeytokens.md).

## Words that are easy to mix up

**Super Agent.** A job that is bigger than one reply. FinHub breaks it into five objects, then hands the work to a runtime (FinClaw, Hermes, Codex, dsh, or another adapter). Approvals, audit, caps, and the kill switch stay on FinHub.

| Object | Plain meaning |
|--------|----------------|
| Mandate | What this job is allowed to do, and what it must not do. |
| Ticket | One piece of that job. |
| Assignment | Which agent or runtime takes the ticket. |
| Eval | How you judge whether the result is good enough. |
| Approval inbox | The list where a person accepts or refuses a step the policy held back. |

The public product page describes this as how the work layer is built, and says the hosted reference site does not yet show it as a live screen. On your servers, check the screens named in your release notes (rows SA-01 to SA-06).

**Async actor.** One agent run is a worker for one session. It takes the next piece of work for that session, streams the reply, and can pause. A second message for the same session does not start a second worker over the top of the first. It waits, or it sits in the session mailbox when that capability is on. The worker can resume from a saved checkpoint, and a person can wake it later.

**Open loop.** A one-time follow-up on a chat, not a repeating calendar. A user, or the agent on that chat, sets a clock time within 30 days and an instruction. At that time the same chat wakes and runs the instruction, with tools, and writes the result back in that chat. A repeating job uses the schedule (cron) instead. Nothing goes out on a channel until that channel has consent. Quiet hours postpone the wake until the window ends. You can list and cancel follow-ups. You cannot cancel the follow-up that is waking right now.

**Mailbox.** Three different boxes:

| Name | What it is |
|------|------------|
| User inbox | Messages kept for a user until they are back. Status moves from pending, to delivered, to read. |
| Session mailbox | A line of messages for an agent that is already working in that chat. Send returns immediately. The runtime must advertise both session inbox and session events. Queue is the delivery mode testers should see first. Steer and interrupt, which change the turn already running, are a later step and only count when that runtime's health flags say so. |
| Email mailbox | An optional Reloop address for one user and one agent. The deployment shares one verified sending domain. |

## Users

| ID | Feature | What it is | Pass when | Default |
|----|---------|------------|-----------|---------|
| U-01 | Sign in | A user opens the app and signs in with an account this deployment created. | A user reaches the app after sign-in. An administrator is not required for this row. | Core |
| U-02 | Register | A new user can create an account when registration is open. | Registration completes, or the screen clearly says registration is closed. | Core |
| U-03 | Streamed reply | The assistant answer arrives in pieces over time. | Tokens or chunks appear before the full answer is finished. A single blocking blob fails this row. | Core |
| U-04 | History | Past conversations stay listed for that user. | The user opens an older thread and sees the earlier messages. | Core |
| U-05 | Continue a thread | The same session keeps its context. | A second message in the same chat uses the earlier turn, not a blank agent. | Core |
| U-06 | Tool approval | A supervised write or command waits for a person. The approval is a different call from the agent's own turn. | The user can approve or refuse, and the agent cannot approve itself. | Core |
| U-07 | User inbox | Messages are stored for the user if they are away, then shown when they return. | An item can be pending, then delivered or read, and it is not lost on refresh. | Core |
| U-08 | Push | The deployment can notify a device when a message is waiting. | With a device registered, a waiting item can be pushed. If no device is enrolled, mark N/A. | Opt-in |
| U-09 | Upload | The user can give the agent a file. | The file is accepted and the agent can refer to it in the thread. | Core |
| U-10 | Download card | A file the agent writes in the workspace comes back as a card the user can download. | The card downloads the file the agent produced. | Core |
| U-11 | Onboarding | First run walks the user through setup, including the persona pack you pinned. | A new user finishes onboarding and lands in chat with that persona available. | Core |
| U-12 | Skills for the user | The user can see skills they may install, and the ones already theirs. | Install, and "my skills", both list the right set for that user. | Core |
| U-13 | More than one agent | One user can have more than one agent, each with its own workspace. | Two agents for the same user do not share one workspace. | Core |
| U-14 | Clarifying question | On an ambiguous request the agent asks a multiple-choice question, up to eight options, in the same turn. | The user must answer before the work continues. | Core |
| U-15 | Session search | The user can search earlier sessions. | A known phrase from an old thread is found for that user only. | Core |
| U-16 | MCP-UI card | A tool can return a rich card inside the thread, not only plain text. | A configured MCP-UI resource renders in the thread. If none is configured, mark N/A. | Opt-in |
| U-17 | Mobile web | The same user app is usable at `/mobile/`. | Sign-in and a streamed reply work on a phone-sized browser. | Core |
| U-18 | Feishu bind | A user can bind a Feishu identity when that connector is on. | Bind succeeds and a later Feishu message reaches that user. | Opt-in |
| U-19 | Model choice | The user can pick a model from the catalogue the administrator published. | The chosen model is the one that answers. | Core |
| U-20 | English and Chinese UI | The user app can be shown in English or Chinese. | Switching language changes the chrome, not the agent's past messages. | Core |

## Administrators

| ID | Feature | What it is | Pass when | Default |
|----|---------|------------|-----------|---------|
| A-01 | Platform admin | An email listed at bootstrap can open `/admin/` and see tenants. | That account lands on tenants. A user who is not an admin is refused. | Core |
| A-02 | Tenant admin | An administrator can mark a member as tenant admin. That person administers one tenant, not the whole platform. | The tenant admin signs in at `/admin/` and cannot administer another tenant. | Core |
| A-03 | Tenants | An administrator creates a tenant. | The new tenant appears in the list and can receive users. | Core |
| A-04 | Start and stop a runtime | An administrator starts or stops that tenant's agent runtime. | Chat for that tenant works only while the runtime is running. | Core |
| A-05 | Sync policy | An administrator pushes runtime policy into a running claw. | Sync is refused while the runtime is stopped, and a running sync reports success or a visible error. | Core |
| A-06 | Members | An administrator manages accounts and workspaces. | Create, and a role change, show up for that user. | Core |
| A-07 | Model catalogue | Models, providers, and keys live in your database. | Adding a model makes it available to users without editing governance code. | Core |
| A-08 | Generation defaults | An administrator sets max tokens and temperature for the runtime. | A new chat uses those defaults. | Core |
| A-09 | Domain allowlist | An administrator lists the external hosts HTTP and web-fetch tools may call. | A host on the list works. A host off the list is refused. | Core |
| A-10 | Skill moderation | An administrator uploads, approves, activates, disables, or deletes a skill. | A skill the administrator has not approved is not installable by users. | Core |
| A-11 | Preset skill sync | An administrator refreshes the preset catalog from the release. | After sync, the market shows the pinned catalog. This does not replace the persona pack. | Core |
| A-12 | Channel settings | An administrator saves Feishu and DingTalk connector settings in the console. | A saved setting survives reload. WeCom and email are enabled with the stack, not only this form. | Opt-in |
| A-13 | Product name and login hero | The white-label seed, or a later edit here, sets the name and the login sentence users see. | The login screen shows your copy, not the upstream default. | Core |
| A-14 | Logo | The mark on the login screen comes from an upload in this console. | The uploaded file is the mark. A path in git alone does not change it. | Core |
| A-15 | Admin languages | The console itself is in English and Chinese. | The administrator can switch the console language. | Core |
| A-16 | Replica count | On Kubernetes, a platform admin sets how many copies of a tenant runtime should run. | The running copy count matches the number you set, up to the chart's ceiling. On Docker-only installs, mark N/A. | This release |
| A-17 | OAuth provider | Identity can sign users in for an embedded or third-party app. | With the switch on, the authorize URL does not say the provider is disabled. Left off, this row is N/A. | Opt-in |

## Super Agent

Check SA-01 to SA-06 against the screens your release actually ships. If the release notes say this work layer is not in the build, mark each row "not in this build" and continue.

| ID | Feature | What it is | Pass when | Default |
|----|---------|------------|-----------|---------|
| SA-01 | Mandate | The bounds of a large job: what the agents may do. | You can read the mandate for a job, and a step outside it is held or refused. | This release |
| SA-02 | Ticket | One unit of work inside that mandate. | A job shows more than one ticket, or a single ticket when the job is small. | This release |
| SA-03 | Assignment | Who or which runtime takes a ticket. | Changing the assignment sends the ticket to another agent or runtime without moving audit off FinHub. | This release |
| SA-04 | Eval | The judgment of the result. | A finished ticket shows how it was judged. | This release |
| SA-05 | Approval inbox | The queue of steps a person must accept or refuse. This is the work-layer inbox, not the tool-approval button in chat (U-06) and not the user inbox (U-07). | A held step appears here, and accepting it lets the job continue. | This release |
| SA-06 | Runtime handoff | The assignment runs on FinClaw or on an adapter (Hermes, Codex, dsh, openclaw) under the same mandate. | The audit record names the runtime, and the mandate text did not have to be rewritten for that runtime. | This release |

## Async actor

| ID | Feature | What it is | Pass when | Default |
|----|---------|------------|-----------|---------|
| AA-01 | One worker per session | The session has one run in flight. Further work for that session waits. | Two overlapping sends on one chat do not produce two unrelated answers at once. | Core |
| AA-02 | Streaming | The worker emits the reply as it is produced. | Same check as U-03. | Core |
| AA-03 | Checkpoint | A long run can continue from a saved point after a restart, when checkpoints are enabled. | After a restart, an enabled long run resumes instead of starting from zero. If checkpoints are off in this build, mark N/A. | This release |
| AA-04 | Separate approval | The person approves on a channel the acting agent does not hold. | Same check as U-06. | Core |
| AA-05 | Signed handoff | One agent passes work to another with a signature, not by copying the user's password. | A delegated task runs as the other agent, and the user's password is not in the callee's prompt. | Core |
| AA-06 | Sub-agent | A parent agent can give a slice of work to a child with its own workspace and session, then receive the result. | The parent thread shows the child finished, and the child's files are not written into the parent's private workspace. | Core |
| AA-07 | Schedule | A repeating or clock-time job uses cron. On the server the clock is Restate, so a process restart does not drop the job. | A scheduled run fires once at the set time and is listed under that agent. | Core |
| AA-08 | Budgets | Each run stops at an iteration, token, or cost cap. Coding-style runs may have a larger cap than a short chat. | A run that would exceed the cap stops with a visible limit, not a silent hang. | Core |

## Open loop

| ID | Feature | What it is | Pass when | Default |
|----|---------|------------|-----------|---------|
| OL-01 | One-time follow-up | A chat can carry one future instruction and a due time, within 30 days. | After you ask for a reminder, the chat confirms the due time and does not do the task in the current turn. | Core |
| OL-02 | Wake in the same chat | At the due time the same chat runs that instruction and writes the result there. | The result appears in the original thread, not in a new empty chat. | Core |
| OL-03 | Not cron | A repeating job is refused here and belongs on the schedule. | Asking for "every day" creates a cron job or an explanation, not a stack of open loops. | Core |
| OL-04 | List and cancel | The user can see active follow-ups for their tenant and cancel one. | Cancel removes that row. Cancelling the follow-up that is waking right now is refused. | Core |
| OL-05 | Consent | A channel does not send until that user has opted in. | With no consent, the follow-up stays a draft and nothing is delivered. | Core |
| OL-06 | Quiet hours | A wake that falls inside quiet hours waits until the window ends. | A due time inside the window is delivered after the window, not during it. | Core |
| OL-07 | Signed wake | The wake call is authenticated. A runtime that does not advertise open-loop wake is not used as a silent fallback. | Health for FinClaw or Hermes shows open-loop wake, and a runtime without that flag returns a clear unsupported error. | Core |

## Mailboxes

| ID | Feature | What it is | Pass when | Default |
|----|---------|------------|-----------|---------|
| MB-01 | User inbox | Durable storage of messages for a user, with pending, delivered, and read. | Same check as U-07. A duplicate send with the same dedupe key does not create a second item. | Core |
| MB-02 | Session mailbox, queue | While a turn is running, the user can send another text message. It is queued for this session and does not block on the current turn. | Send returns immediately, the text shows as waiting, and it is picked up on a later turn. Requires the runtime health flags for session inbox and session events. If those flags are absent, the legacy send path is correct and this row is N/A. | This release |
| MB-03 | Session mailbox, steer and interrupt | A queued message can redirect or stop the turn that is already running. | Only pass if that runtime's health flags advertise steer and interrupt and a test message changes the live turn. Otherwise N/A. | This release |
| MB-04 | Email mailbox | One Reloop address bound to one user and one agent. At most one sender address is bound per tenant at a time. | With the email connector on, inbound mail updates the binding and outbound mail leaves from the verified domain. Left off, N/A. | Opt-in |

## Skills

| ID | Feature | What it is | Pass when | Default |
|----|---------|------------|-----------|---------|
| SK-01 | Catalog | Administrators and users share one skill catalog. | The market lists skills for that tenant. | Core |
| SK-02 | Check before install | A skill is scanned before anyone can install it. Hard-coded secrets and path traversal reject it. | A skill with a hard-coded secret cannot be installed. | Core |
| SK-03 | Human review | A reviewer approves, rejects, or disables a skill, and the decision is stored. | The decision is visible later, and a rejected skill stays uninstalled. | Core |
| SK-04 | Persona pack | Starter roles come from the white-label persona file. They are not the skill catalog. | The persona picker lists your pack. Syncing preset skills does not wipe it. | Core |
| SK-05 | FinSkills Hub | The enterprise hub can replace the basic skill service on the same HTTP contract: tiered scan, risk policy, quarantine, rollback, partial permission approval, allow and block lists. | If you switch the skill URL to the hub, install and moderation still work, and a quarantined skill is gone. If you stay on the basic service, N/A. | Opt-in |
| SK-06 | OWASP grouping | Scan findings are grouped with the OWASP Agentic Skills Top 10. | A finding shows that grouping. On the basic service without the hub, N/A if the UI does not show the grouping. | Opt-in |
| SK-07 | Private scanner | You can add a scanner without forking the hub. AGPL scanners stay unloaded unless you allow them. | A test scanner runs in the pipeline, or this row is N/A because the hub is not deployed. | Opt-in |

## Memory and the record

| ID | Feature | What it is | Pass when | Default |
|----|---------|------------|-----------|---------|
| MR-01 | Write-once record | Conversations are appended. The database will not edit or delete them. | A stored turn is still there after refresh, and there is no user action that erases it. | Core |
| MR-02 | Scoped memory | Semantic and episodic memory stay inside the tenant and the user. | User A's fact is not recalled for user B. | Core |
| MR-03 | Web search | The agent can search the web through SearXNG or a search key you supply. | A search question returns results, or the feature is off in an air-gapped install and this row is N/A. | Opt-in |
| MR-04 | Redaction | Secrets in tool output and audit lines are masked before they are stored. | A planted fake secret in a tool result is masked in the stored record. | Core |
| MR-05 | Documents | Workspace documents can be fetched, extracted, validated, and exported. PDF export uses Marp. | A document export downloads. Slide-to-PDF through LibreOffice is not part of this stack. | Core |

## Channels

| ID | Feature | What it is | Pass when | Default |
|----|---------|------------|-----------|---------|
| CH-01 | Web and AG-UI | The main app streams structured agent events. | U-03 passes in the browser. | Core |
| CH-02 | Mobile web | `/mobile/` serves the user app. | U-17 passes. | Core |
| CH-03 | Feishu | The Feishu connector delivers agent messages. | A Feishu user receives a reply after A-12 and U-18. | Opt-in |
| CH-04 | DingTalk | The DingTalk connector delivers agent messages. | A DingTalk user receives a reply after the connector is saved. | Opt-in |
| CH-05 | WeCom | The WeCom connector delivers agent messages. | A WeCom user receives a reply after the connector is enabled. | Opt-in |
| CH-06 | Email | Reloop email, one verified domain for the deployment. | MB-04 passes. | Opt-in |
| CH-07 | Agent to agent | The A2A gateway lets one agent call another under a signed delegation. | AA-05 passes with the gateway enabled. Left off, N/A. | Opt-in |

## Runtimes and FinSafe

| ID | Feature | What it is | Pass when | Default |
|----|---------|------------|-----------|---------|
| RT-01 | FinClaw | The agent server this platform runs today: tools, memory, skills, schedules, and a CLI for a staff computer. | A user chat is answered by FinClaw, and its health URL responds. | Core |
| RT-02 | Hermes | The same API, with Hermes as the loop, each broker confined by FinSafe. | A tenant placed on Hermes answers a chat, and health names that adapter. If you did not place anyone on Hermes, N/A. | Opt-in |
| RT-03 | Codex | The same API in front of the Codex app server, child process confined by FinSafe. | Same shape as RT-02 for a Codex placement. | Opt-in |
| RT-04 | dsh | The same API in front of DeepSeek Harness, one process per session, FinSafe around the child when that mode is on. | Same shape as RT-02 for a dsh placement. Session mailbox on dsh follows MB-02 and MB-03. | Opt-in |
| RT-05 | openclaw | An adapter slot for teams that already run that harness. | Health or a chat succeeds on that placement. Otherwise N/A. | Opt-in |
| RT-06 | Fleet placement | Runtimes are shared, one per tenant, or mixed. | The tenant you created uses the placement you chose. | Core |
| RT-07 | Zero ready copies | Chat is refused while that tenant's runtime has no ready copy. | Stopping the runtime makes chat fail clearly, and starting it restores chat. | Core |
| RT-08 | FinSafe cell | A server tool call or an adapter child runs under filesystem, network, and resource rules. | A tool that the policy denies does not run on the host as an ordinary process. | Core |
| RT-09 | Tool policy | Read-only, supervised, or full. | Supervised matches U-06. Read-only refuses a write. | Core |
| RT-10 | Quotas | Concurrency, requests per minute, loop iterations, token budget, and cost are capped per user. | Exceeding a test cap stops the run with a visible limit. | Core |
| RT-11 | Prompt-injection wrap | Untrusted content is marked before it reaches the model. | Content from a tool or a web page is wrapped as untrusted in the trace you are allowed to see. | Core |
| RT-12 | Honeytokens | Decoy values a scanner watches for. Five things must all be true: deployment opt-in, tenant policy, a bundle loaded by each scanner, bait planted, and a controlled trip in the scanner record. The console flag alone is not a pass. | Follow [honeytokens](./operations/honeytokens.md). Until that guide's bar is met, this row stays off, not failed. | Opt-in |
| RT-13 | Domain allowlist | Outbound HTTP honors A-09. | Same check as A-09, from a user chat. | Core |

## Deploy

| ID | Feature | What it is | Pass when | Default |
|----|---------|------------|-----------|---------|
| DP-01 | Docker Compose | One default stack from the offline release or from source, via `fleet.sh up`. | `doctor` is clean and U-03 passes. | Core |
| DP-02 | Kubernetes | The Helm chart runs the same images: a shared runtime for a proof, or one StatefulSet per tenant. | The install profile you chose serves U-03. Ingress does not cut a stream at 60 seconds. | This release |
| DP-03 | Offline install | Images load from the release tarball, or the chart installs from the bundle into your registry. | A host without pulling public images still reaches U-03. | Core |
| DP-04 | White-label | Product name, login hero, logo, and persona pack are yours on either Docker or Kubernetes. | A-13, A-14, and SK-04 pass. | Core |
| DP-05 | Upgrade | A newer release keeps usable secrets and restarts runtimes. | Chat still works after upgrade, and you did not have to invent a new license. | Core |
| DP-06 | Turnstile | Public registration can require a Cloudflare check. | The widget shows only when the site key is set. Unset means this row is N/A and registration does not call Cloudflare. | Opt-in |
| DP-07 | finops-staff | Optional diagnosis of alerts. Unattended repair and closed-loop ticks stay off. Stopping it does not stop chat. | With the service on, a test alert is diagnosed and no repair runs by itself. Left off, N/A. Chat still passes U-03. | Opt-in |
| DP-08 | Monitoring | Prometheus, Alertmanager, and Grafana, either yours or a stack you deploy. | A FinClaw metrics URL returns data when you enable scrape. Left off, N/A. | Opt-in |
| DP-09 | Operator notify | Slack, Feishu, email, DingTalk, WeCom, or a generic webhook for operator incidents. This Slack path is not a user chat channel. | A firing test alert reaches the channel you configured. No channel configured means N/A. | Opt-in |
| DP-10 | Security audit logs | Optional FinSafe proxy and kernel denial collection, shown on Admin Audit logs → Security logs. Off until `config/security-audit.yaml` sets `enabled: true`. | Follow [security audit logs](./operations/security-audit.md). Left off, N/A. When on, a denied outbound host from FinClaw or a Hermes tool cell appears for that tenant and not for another tenant. Adapter brokers that use host networking do not write proxy rows. | Opt-in |

## How to score

- **Pass** — the "Pass when" cell happened on this deploy.
- **N/A** — the row is Opt-in or This release, and you did not enable it, or the release notes say it is not in this build.
- **Fail** — the row is Core, or you enabled it, and the "Pass when" cell did not happen.

A white-label acceptance is complete when every Core row is Pass and every other row is Pass or N/A. The agent skill that records these scores is [`skills/finhub-verify/SKILL.md`](../skills/finhub-verify/SKILL.md). It runs after `doctor.sh` is clean and `./scripts/apply-whitelabel.sh` has finished.
