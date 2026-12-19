# Operations guides

English-first runbooks for install, optional monitoring, finops-staff, and day-2 tasks. Your **offline release tarball** remains the source of truth for compose service names, ports, and bundled files.

| Guide | Purpose |
|-------|---------|
| [Acceptance table](../acceptance.md) | Check-off list for a white-label deploy (en / zh-CN / zh-TW) |
| [Platform tour](../platform.md) | Customer-facing feature list, including Docker and Kubernetes (en / zh-CN / zh-TW) |
| [Capability catalog](../capabilities.md) | What FinHub supports, and which controls stay off (en / zh-CN / zh-TW) |
| [Install](./install.md) | tarball in [tarball.md](../tarball.md) → `init-env.sh` → `gen-secrets.sh` → license (`LLM_API_KEY` optional) → `preflight-env.sh` → `load-images.sh` → `fleet.sh up -d` → `doctor.sh` → `apply-whitelabel.sh` |
| [Environment reference](./env-reference.md) | Auto-generated vs operator-supplied `.env` keys |
| [Monitoring](./monitoring.md) | Optional Prometheus / Alertmanager / Grafana; reuse (A) or deploy (B) |
| [FinOps staff](./finops-staff.md) | Optional supervised self-heal (off by default) |
| [FinOps notifications](./finops-notifications.md) | Outbound alert channels |
| [Day-2 ops](./day-2-ops.md) | Upgrade, backup, logs, teardown |
| [Email channel](./email-channel.md) | Optional Reloop email-connector (off by default) |
| [Honeytokens](./honeytokens.md) | Optional tenant bait + scanner layer (deployment opt-in; host-side bundle command pending) |
| [Security audit logs](./security-audit.md) | Optional FinSafe proxy and kernel denial collection (off by default) |

Each guide has [简体中文](./install.zh-CN.md) / [繁體中文](./install.zh-TW.md) siblings (language bar at top of each English page).

Agent skills: [`skills/finhub-deploy/SKILL.md`](../../skills/finhub-deploy/SKILL.md), [`skills/finhub-verify/SKILL.md`](../../skills/finhub-verify/SKILL.md), [`skills/finhub-monitoring/SKILL.md`](../../skills/finhub-monitoring/SKILL.md), [`skills/finhub-honeytokens-setup/SKILL.md`](../../skills/finhub-honeytokens-setup/SKILL.md), [`skills/finhub-honeytokens-verify/SKILL.md`](../../skills/finhub-honeytokens-verify/SKILL.md).

Example monitoring configs (no secrets): [`deploy/monitoring/`](../../deploy/monitoring/).
