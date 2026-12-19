[English](./security-audit.md) | [简体中文](./security-audit.zh-CN.md) | [繁體中文](./security-audit.zh-TW.md)

# Security audit logs

The admin **Audit logs** page has two tabs: **Execution logs** (existing) and **Security logs** (FinSafe proxy egress and kernel denials). Collection is off by default. The only switch is `enabled` in `config/security-audit.yaml`. Do not turn it on with `FLEET_COMPOSE_PROFILES=security-audit`.

## Turn it on

1. Use a Linux host and `./scripts/fleet.sh`.
2. Host prerequisites: `auditd` running, with free space on the audit log partition; Landlock ABI 7 or newer, otherwise kernel denial records may be missing, including file denials on some kernels; the reader needs host pid, host net, and `CAP_AUDIT_READ`.
3. Set `enabled: true` in `config/security-audit.yaml`. Set `ai_infra_host_uid` and `adapter_host_uid` from `stat` on the JSONL those writers produce. Without dockerd `userns-remap` the expected value is `0` for both.
4. Load image `finsafe-audit-agent` from the release bundle.
5. Run `./scripts/fleet.sh up -d`, then `./scripts/doctor.sh`.

To turn it off, set `enabled: false` and run `./scripts/fleet.sh up -d` again. Tables stay in place.

## Directories

```text
<host_dir>/
├── kernel/
└── proxy/
    ├── ai-infra/<container>/
    └── adapters/<container>/
```

Three shippers stay separate. Shipped idle `proxy-*.jsonl` files are removed after 24 hours by default. Kernel reader files are kept.

Each event is about 0.5 KiB. Growth is mostly allowed outbound connections: `outbound connections per turn × turns per day × 0.5 KiB`.

## Limits

- No TLS inspection, so no pii / dlp / rewritten / uninspected rows. Network events show host and port only.
- Security events for a session stay hidden until that session's first execution-log row is stored.
- Short-lived FinClaw kernel denials are counted, not listed, because those cells have no labeled cgroup leaf.
- FinClaw tenants in `naked` posture do not go through FinSafe and produce no security events.
- Hermes, Codex, and DSH production broker policies use host networking, so those resident brokers do not write proxy JSONL.
- macOS has no kernel denials.

## Troubleshooting

Directory owners → reader `--check` → three shipper `--check` results → generated shipper URLs → conversation-store logs → unresolved count → `security_events:read` on the admin account.

## Retention

Nothing is deleted by default. To drop old partitions:

```sql
SELECT drop_chunks('security_event', older_than => INTERVAL '180 days');
```

Keep execution-log retention at least as long as security-log retention.
