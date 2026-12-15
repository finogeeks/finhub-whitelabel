[English](./agent-deploy-runbook.md) | [简体中文](./agent-deploy-runbook.zh-CN.md) | [繁體中文](./agent-deploy-runbook.zh-TW.md)

# 代理部署运行手册

面向运维人员与编码代理的端到端路径：从离线发布包拉起**已授权**的 FinHub 堆栈，再叠加本白标仓库。

## 前置条件

| 项目 | 说明 |
|------|------|
| 主机 | Docker Engine + Compose v2（或按发布包使用 Kubernetes + Helm） |
| 主机工具 | `openssl`、`bun`（部分离线包已内置） |
| 部署许可证 | `DEPLOYMENT_LICENSE_KEY`、`DEPLOYMENT_LICENSE_CIPHER`：默认发布包的 `.env.example` 已内置。不可自行生成。 |
| LLM | `LLM_API_KEY` 安装时可选；真实推理在管理端或 `.env` 配置 |
| 白标 fork | 克隆 [`finogeeks/finhub-whitelabel`](https://github.com/finogeeks/finhub-whitelabel)；执行 `./scripts/validate-artifacts.sh` |

本地部署：除非公网注册需要 Cloudflare Turnstile，否则**不要**设置 `TURNSTILE_*`。见[环境变量参考](./operations/env-reference.zh-CN.md)。

可选：Identity OAuth、finops-staff、**Reloop 邮件渠道**、**蜜标（honeytokens）**、监控（自建或复用 Prometheus 栈）、Turnstile、Slack — 均为 **opt-in**。监控接线见 [`docs/operations/monitoring.zh-CN.md`](./operations/monitoring.zh-CN.md)、[`skills/finhub-monitoring/SKILL.md`](../skills/finhub-monitoring/SKILL.md)。邮件见 [`docs/operations/email-channel.zh-CN.md`](./operations/email-channel.zh-CN.md)。堆栈支持什么（含 honeytoken 与适配器后的运行时）：[`docs/capabilities.zh-CN.md`](./capabilities.zh-CN.md)。蜜标运维步骤：[`docs/operations/honeytokens.zh-CN.md`](./operations/honeytokens.zh-CN.md)、[`skills/finhub-honeytokens-setup/SKILL.md`](../skills/finhub-honeytokens-setup/SKILL.md)、[`skills/finhub-honeytokens-verify/SKILL.md`](../skills/finhub-honeytokens-verify/SKILL.md)。

## 阶段 A — 发布包运行时（`deploy/`）

**形态 A（默认）：** 解压 pack-release 离线包，工作目录为 `…/chatkit-offline-release-…/deploy`。**不要**要求 `finhub-install-bundle.sh`。

**形态 B（可选）：** 仅当你有 manifest + bundle + arch + trusted-keys 时：

```bash
./scripts/release/finhub-install-bundle.sh \
  --manifest <manifest> \
  --bundle <bundle> \
  --arch amd64 \
  --trusted-keys <trusted-keys>
```

然后在 `deploy/` 下执行唯一启动顺序。确认随包 `DEPLOYMENT_LICENSE_*`；`LLM_API_KEY` 可留空。不要跳过预检。

```bash
./scripts/init-env.sh
./scripts/gen-secrets.sh
./scripts/preflight-env.sh
./scripts/load-images.sh
./scripts/fleet.sh up -d
./scripts/doctor.sh
```

`./scripts/fleet.sh up -d` 是唯一启动命令。已解压发布包的 README 只在 compose 文件名上优先。细节见[安装与首次启动](./operations/install.zh-CN.md)。

## 阶段 B — 白标（一条发布命令）

`doctor.sh` 干净之后：

```bash
./scripts/apply-whitelabel.sh "$WL_REPO"
```

该命令挂载品牌、同步人设包、引导管理员、PUT 平台设置，并上传 Logo。不要手工合并 compose 覆盖层，也不要手工 PUT。Kubernetes 不是这条路径。

## 阶段 C — 可选 finops-staff

受监督的诊断与**人工审批**修复，默认关闭。这不是启动命令。`./scripts/fleet.sh up -d` 之后，仅在运维要求时、按已解压发布包 README 中的 compose 文件名启用。未经安全确认前保持 `readonly`。见 [finops-staff](./operations/finops-staff.zh-CN.md)。

## 阶段 C.5 — 邮件渠道（可选）

可选 Reloop 智能体邮件；**默认关闭**。自建 Reloop；在 Reloop 控制台手动注册 Webhook。**Compose：** `email` profile + `.env` 对端 URL，重启 identity-service 与 delivery（connector 未运行前邮件路径 502）。**Helm：** 仅 `--set services.email-connector.enabled=true`（chart 接线对端与 nginx；关闭时不渲染路由）。见 [邮件渠道](./operations/email-channel.zh-CN.md)。

## 阶段 D — 验收

[`skills/finhub-verify/SKILL.md`](../skills/finhub-verify/SKILL.md) 给 [`docs/acceptance.zh-CN.md`](./acceptance.zh-CN.md) 的每一行打分。每一行核心都是 Pass，其余每一行是 Pass 或 N/A，部署才算完成。[`docs/smoke-checklist.zh-CN.md`](./smoke-checklist.zh-CN.md) 是登录与流式对话的短清单，不代替这些分数。

## 代理核对清单

- [ ] 交付形态：A（仅 `deploy/`）或 B（先跑签名 install-bundle）
- [ ] 仅形态 B：`./scripts/release/finhub-install-bundle.sh`（manifest、bundle、arch、trusted keys）
- [ ] `init-env.sh` → `gen-secrets.sh`（幂等；`.env` 权限 600）
- [ ] `.env` 中已有 `DEPLOYMENT_LICENSE_KEY`、`DEPLOYMENT_LICENSE_CIPHER`（发布包内置；非脚本生成）
- [ ] `LLM_API_KEY` 可选（安装时可空）
- [ ] 已跑 `preflight-env.sh`，无 LLM 停顿
- [ ] `load-images.sh`，然后 `./scripts/fleet.sh up -d`；`doctor.sh` 干净
- [ ] `./scripts/apply-whitelabel.sh "$WL_REPO"`
- [ ] `finhub-verify`：每一行核心为 Pass
- [ ] 密钥未进入 git、聊天记录或日志

## 相关文档

- [`AGENTS.md`](../AGENTS.md) — 代理入口索引
- [`docs/operations/day-2-ops.md`](./operations/day-2-ops.zh-CN.md) — 升级与维护
