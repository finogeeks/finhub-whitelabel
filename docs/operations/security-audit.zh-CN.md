[English](./security-audit.md) | [简体中文](./security-audit.zh-CN.md) | [繁體中文](./security-audit.zh-TW.md)

# 安全审计日志

管理台「审计日志」有两个 tab：执行日志（原有）和安全日志（FinSafe 代理出站与内核拒绝）。采集默认关闭。开关只认 `config/security-audit.yaml` 的 `enabled`。不要用 `FLEET_COMPOSE_PROFILES=security-audit` 单独打开。

## 开启

1. 使用 Linux 宿主机和 `./scripts/fleet.sh`。
2. 宿主机前提：`auditd` 在运行，并且审计日志分区有剩余空间；Landlock ABI ≥ 7，否则内核拒绝记录可能缺失，部分内核上文件拒绝也可能没有记录；读取器需要 host pid、host net 和 `CAP_AUDIT_READ`。
3. 把 `config/security-audit.yaml` 的 `enabled` 设为 `true`。按写出 JSONL 的进程在宿主机上的 `stat` 结果填写 `ai_infra_host_uid` 和 `adapter_host_uid`。未开 dockerd `userns-remap` 时预期都为 `0`。
4. 从发布包加载镜像 `finsafe-audit-agent`。
5. 运行 `./scripts/fleet.sh up -d`，再跑 `./scripts/doctor.sh`。

关闭时把 `enabled` 改回 `false`，再执行 `./scripts/fleet.sh up -d`。表会保留。

## 目录

```text
<host_dir>/
├── kernel/
└── proxy/
    ├── ai-infra/<容器名>/
    └── adapters/<容器名>/
```

三个外送器分开运行。默认 24 小时后删除已送完且空闲的 `proxy-*.jsonl`。内核读取器文件保留。

每条事件大约 0.5 KiB。增量主要来自放行的出站连接：`每轮出站连接数 × 日轮数 × 0.5 KiB`。

## 限制

- 没有 TLS 内容检查，因此没有 pii / dlp / 改写 / 未检查。网络事件只有域名和端口。
- 会话的第一次执行日志入库前，该会话的安全事件不显示。
- FinClaw 短期模式的内核拒绝只计数、不列表，因为这些 cell 没有带标签的 cgroup 叶子。
- 姿态为 `naked` 的 FinClaw 租户不经过 FinSafe，没有安全事件。
- Hermes、Codex、DSH 的生产 broker 策略使用 host 网络，这些常驻 broker 本身不写代理 JSONL。
- macOS 无内核拒绝。

## 排障

目录属主 → 读取器 `--check` → 三个外送器 `--check` → 生成的外送 URL → conversation-store 日志 → 未关联计数 → 管理员是否有 `security_events:read`。

## 保留期

默认不删除。需要删除旧分区时：

```sql
SELECT drop_chunks('security_event', older_than => INTERVAL '180 days');
```

执行日志保留期不要短于安全日志。
