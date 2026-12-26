[English](./day-2-ops.md) | [简体中文](./day-2-ops.zh-CN.md) | [繁體中文](./day-2-ops.zh-TW.md)

# 日常运维（Day-2）

首次 `fleet.sh up` 成功后的维护任务。命令位于**发布树**；下列名称与当前 FinHub 离线发布一致。

## 升级

1. 向供应商获取新离线 tarball，阅读发行说明。
2. 变更前按下方**备份**。
3. 停止：`./scripts/fleet.sh down`（仅当发布说明要求时使用 `--keep-tenant-claws`）。
4. 替换镜像：`load-images.sh` 或按 README 拉取 registry。
5. 合并 `.env.example` 新增键——执行 `./scripts/init-env.sh`（已有 `.env` 时不覆盖）、`./scripts/gen-secrets.sh` 仅填新占位符。
6. `./scripts/preflight-env.sh` 后 `./scripts/fleet.sh up -d`。
7. `./scripts/doctor.sh` 与 [`smoke-checklist.md`](../smoke-checklist.zh-CN.md)。

每次升级后按 [`skills/finhub-deploy/SKILL.md`](../../skills/finhub-deploy/SKILL.md) 重新执行 `./scripts/apply-whitelabel.sh "$WL_REPO"`，随后运行 `./scripts/fleet.sh up -d --force-recreate` 并重建租户 claw 以使 `AI_INFRA_RS_DURABILITY_D1` 生效。在支持 `config/features.yaml` 的 **`<MIN_FEATURES_YAML_RELEASE>`+** 离线发布版上，`./scripts/upgrade-offline-release.sh` 会依据 `config/.features.yaml.shipped` 对 `config/features.yaml` 做三方合并：未改动的默认值采纳新版本默认（`UPDATE_DEFAULT`），自定义取值与 `# whitelabel-defaults-applied: durable_execution` 标记一并保留（`CARRY_FEATURE`），再次运行升级时保留升级后的修改（`KEEP_TARGET_EDIT`），并在 `config/features.yaml` 变化时附加 `--force-recreate`。旧的按服务 YAML 按打包后的发布 Compose（`docker-compose.yml` 加 `docker-compose.override.yml`，后者把整个 `./config` 挂进 ag-ui-server、identity-service、skill-service 和 persona-service）以及 `main` 当时的完整优先级迁移：只有该部署真正把变量传进进程时，非空的旧 `.env` 才算进程环境；否则看该部署注入的非空 Compose/Helm 默认值；然后是该服务挂载且当时会读取的旧 YAML；最后是默认值。共享的 `config/features.yaml` 只在所有运行时读者在 `main` 上得到同一值时才写入该值。读者不一致时，共享文件保持未见过该文件的服务的 `main` 值，升级会写入按服务的 `CHATKIT_PIN_<SERVICE>_<ENV>`（`PIN_SERVICE_ENV`）。文档中的环境变量优先于 `CHATKIT_PIN_*`；修改 `config/features.yaml` 不会盖过 pin。要改用共享值，删除对应的 pin 行。Helm 会写出 `config/.legacy-helm-service-env.yaml`，并由 chart 自己应用其中的 `bundleOn` 和 `bundleOff`。白标 Helm 默认 `configBundle.enabled` 为 false，chart 使用 `bundleOff`。操作者写在 `servicesEnv` 里的同名键仍然优先。`upgrade-env.sh` 也会保留 `.env` 中的 `DURABLE_EXECUTION_MANAGED_ADMISSION`、`DURABLE_EXECUTION_DP_CHAT_START` 与运行时固定值（`FINCLAW_GUEST_FLAT_WORKSPACE`、`PLATFORM_POOL_ISOLATION_READY`）。升级会注释掉不是 `mixed` 的 `AUTH_MODE` 行以及 `AGENT_MODE=emulated`，并匹配 `export` 与行首空白形式，因此 `export AUTH_MODE=oidc`、`export AGENT_MODE=emulated` 以及 ` AUTH_MODE=oidc` 也会被注释掉，因为这些行原先无效（Compose 以 `mixed` 运行 identity-service；`fleet.sh` 强制 `orchestrator`）。升级还会注释掉 `A2A_GATEWAY_EXTERNAL_ALLOW_PRIVATE_HOSTS` 与 `A2A_GATEWAY_EXTERNAL_ALLOW_HTTP`，因为 Compose 原先没有传递这两行。`AUTH_MODE=local` 也会被注释掉，站点保持 `mixed`，与 `main` 相同：旧 Compose 没有把该行传给 identity-service，所以当时本地登录和 OIDC 都可用。升级报告会输出 `COMMENTED_INERT_FLAG`，`doctor.sh` 会重复这两条警告。若站点确实使用 OIDC，请在升级后取消 `AUTH_MODE=oidc` 的注释（需要至少一个已启用的身份提供方）；若确实使用 emulated agent，请取消 `AGENT_MODE=emulated` 的注释（会切到 mock agent）。除非有意改为仅本地登录，否则请保持 `AUTH_MODE=local` 为注释状态。`doctor.sh` 会查询 `identity.identity_providers` 中是否存在已启用的 OIDC 提供方：有效 `AUTH_MODE=oidc` 且找到已启用提供方时，不再发出崩溃循环警告；若无法检查数据库，该警告为条件性提示。其他旧 Compose 曾忽略、现已生效的 `.env` 行仍输出 `NEWLY_ACTIVE_FLAG`。若无法读取 `config/.features.yaml.shipped`，三方合并会输出 `WARN_BASELINE_UNREADABLE`，且不会采纳新默认值。修改 `config/features.yaml` 后，请用 `./scripts/fleet.sh up -d --force-recreate` 重建整个栈。注意：从早于 `features.yaml` 的旧版本升级而来的既有白标站点，其 `.env` 仍保留 `DURABLE_EXECUTION_MANAGED_ADMISSION=1` 和 `DURABLE_EXECUTION_DP_CHAT_START=1`；由于 `.env` 优先于 `config/features.yaml`，在从 `.env` 删除这两行或改为 `0` 之前，YAML 中的 `false` 不会生效。若手工升级而未走 `upgrade-offline-release.sh`，请迁移自定义 `config/features.yaml` 修改（在 YAML 中关闭 durable execution 时保留 `# whitelabel-defaults-applied: durable_execution` 标记），并执行 `./scripts/fleet.sh up -d --force-recreate` 重建容器（如 `AI_INFRA_RS_DURABILITY_D*` 有变动则同时重建租户 claw）。

**Helm：** `helm upgrade` 更新 chart/values（站点 values 文件中保留 `servicesEnv.<service>` 开关覆盖）；`finopsStaff.enabled=true` 时单独滚动 finops-staff。

## 备份与恢复

| 资产 | 建议 |
|-------|----------|
| `.env` | 异地加密备份；含内联 JWT——**机密** |
| `services/platform/identity-service/keys/` | PEM；与 `.env` 一并备份 |
| Postgres / 会话数据 | 卷快照或发布包数据库运维说明 |
| 人设/品牌 | 以 `finhub-whitelabel` fork（git）为准 |
| 租户 claw 工作区 | `CLAW_FLEET_DOCKER_WORKSPACES_VOLUME` 命名卷（compose 默认常 `chatkit_workspaces`） |

恢复：停舰队 → 恢复卷/库 → 恢复 `.env` 与密钥 → `preflight` → `fleet up` → doctor。

## 日志

```bash
./scripts/fleet.sh logs -f
./scripts/fleet.sh ps
./scripts/doctor.sh --logs
```

Linux 管道缓冲时可：`LOG_FILES=./fleet.log ./scripts/fleet.sh up -d`。

可观测性（Prometheus、Alertmanager）为选配；仅启用 [finops-staff](./finops-staff.zh-CN.md) 时配置 finops Webhook。

## 密钥轮换

| 密钥 | 做法 |
|--------|----------|
| 机器密钥（`INTERNAL_SERVICE_TOKEN`、Cookie 密钥等） | 在 `.env` 写入新值，按发布说明顺序重启服务；复杂场景遵循供应商轮换手册 |
| `USER_SECRETS_KEK` | 若支持，使用 `USER_SECRETS_KEK_PREVIOUS` 与版本字段重加密 |
| JWT PEM | 按 init-env 流程重生成；用户需重新登录 |
| finops Webhook 令牌 | 更新 `.env`；占位符可再跑 `gen-secrets.sh`；重启 finops-staff |
| 部署许可证 | 升级时随包许可证会换成新发布包的（`upgrade-offline-release.sh`） |

`gen-secrets.sh` **不会覆盖**非占位符的运维取值。

## finops-staff 生命周期

- 仅停 finops overlay 即可，不影响对话。
- 升级后保持 `FINOPS_STAFF_AUTO_ACT_DISABLED=true`、`FINOPS_STAFF_CLOSED_LOOP_ENABLED=false`（客户文档不提供启用 auto-act/closed-loop）。

## 拆除

```bash
./scripts/fleet.sh down
docker volume ls | grep chatkit   # 清理前确认
```

## 故障排查

| 现象 | 检查 |
|---------|--------|
| identity-service 退出/不健康 | `DEPLOYMENT_LICENSE_*` 已设；预检通过 |
| 预检失败 | `./scripts/preflight-env.sh` 输出**变量名** |
| 仍为占位符密钥 | 重跑 `gen-secrets.sh` |
| Claw 长期 `starting` | `doctor.sh`；按发布说明调 `CLAW_FLEET_MANAGER_*` 超时 |
| LLM 错误 | 管理端模型 `api_key` 或 `LLM_API_KEY`、`LLM_BASE_URL`、模型名 |
| finops Webhook 401 | Alertmanager Bearer 与 `FINOPS_STAFF_ALERT_WEBHOOK_TOKEN` 一致 |
| 无通知 | `FINOPS_STAFF_NOTIFY_CHANNELS` 列出通道但 URL 为空 → 启动警告；或告警 `severity` 低于 `FINOPS_STAFF_NOTIFY_MIN_SEVERITY`（默认 `warning`）— 诊断成功、跳过通知 |
| 预检未通过 | 确认发布包已内置 `DEPLOYMENT_LICENSE_*`，然后执行 `./scripts/preflight-env.sh`。预检不要求 `LLM_API_KEY`。预检失败时不要启动舰队。 |

启用 finops-staff 时，用 `GET http://<host>:26116/internal/doctor`（认证方式见发布包说明）核对姿态。客户环境应看到 `auto_act_disabled: true`、`closed_loop_enabled: false`，以及与 `.env` 一致的通知通道列表。

## 相关

- [安装](./install.zh-CN.md) · [环境参考](./env-reference.zh-CN.md) · [代理部署手册](../agent-deploy-runbook.zh-CN.md)
