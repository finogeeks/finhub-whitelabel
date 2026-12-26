[English](./env-reference.md) | [简体中文](./env-reference.zh-CN.md) | [繁體中文](./env-reference.zh-TW.md)

# 环境变量参考

发布包提供 `.env.example`。经 `init-env.sh` 复制为 `.env`。**切勿**将真实取值提交到 git 或贴在工单里。

图例：**自动** = `gen-secrets.sh` 或 `init-env.sh` 在占位/空值时填充；**人工** = 运维；**机密** = 按凭据保管；**可选** = 预检不要求必填。

## 引导流程

| 步骤 | 脚本 | 作用 |
|------|------|------|
| 1 | `init-env.sh` | `.env`、JWT PEM 文件、缺失时的 A2A 密钥、舰队 URL 修正 |
| 2 | `gen-secrets.sh` | `.env` 中的机器密钥 |
| 3 | 运维 | 许可证、LLM、registry、公网 URL |
| 4 | `preflight-env.sh` | 仍有占位符或许可证缺失则失败；在 `<MIN_FEATURES_YAML_RELEASE>`+ 上还会拒绝无效 `AUTH_MODE` 与未知/损坏的 `config/features.yaml` 键，并在 `oidc` 时发出警告 |

## 自动生成（`gen-secrets.sh`）

仅在值为空、已知开发占位符或长度不足时替换（规则见发布包 `env-secrets.ts`）：

| 变量 | 机密 | 说明 |
|----------|--------|-------|
| `VERIFY_CODE_SECRET` | 是 | 至少 32 字节 |
| `INTERNAL_SERVICE_TOKEN` | 是 | 与舰队内部 API 共用；finops-staff 访问 claw-fleet-manager |
| `OPEN_LOOP_WAKE_JWT_SECRET` | 是 | 至少 32 字符 |
| `FINSAFE_AUTH_TOKEN` | 是 | |
| `USER_SECRETS_KEK` | 是 | base64 32 字节 KEK |
| `OIDC_STATE_COOKIE_SECRET` | 是 | |
| `SESSION_COOKIE_SECRET` | 是 | |
| `INTERNAL_APPROVAL_RESOLVE_TOKEN` | 是 | 空则生成 |
| `AI_INFRA_RS_CRON_INTERNAL_TOKEN` | 是 | 空则镜像 `INTERNAL_SERVICE_TOKEN` |
| `SERVICE_API_KEYS` | 是 | 替换开发占位映射 |
| `A2A_DELEGATION_SIGNING_KEY` | 是 | `init-env.sh` / `fleet.sh` 亦会保证（≥32 字节；已有则保留） |
| `FINOPS_STAFF_GENERIC_WEBHOOK_HMAC_SECRET` | 是 | 仅当 `.env` 中存在该键且值为空 |

**可选 finops 令牌**（仅当 `.env` 中**存在**该键时生成，含取消注释的 `KEY=` 存根）：

| 变量 | 机密 |
|----------|--------|
| `FINOPS_STAFF_ALERT_WEBHOOK_TOKEN` | 是 |
| `FINOPS_STAFF_INTERNAL_API_TOKEN` | 是 |
| `FINOPS_STAFF_APPROVAL_WEBHOOK_TOKEN` | 是 |

`gen-secrets` 完成后标准输出可能列出 `Optional finops filled: …`（**仅名称**）。

## 自动生成（`init-env.sh`，非 gen-secrets）

| 项 | 机密 | 说明 |
|------|--------|-------|
| `JWT_PRIVATE_KEY`、`JWT_PUBLIC_KEY`、`IDP_PUBLIC_KEY` | 是 | 自 `identity-service/keys/` PEM 写入 `.env` |
| Hermes 默认项 | 否 | 如缺失时 `FINSAFE_SKIP_LOCAL_SERVER=0`、`HERMES_EXECUTION_POSTURE=confined` |

## 必须人工

| 变量 | 机密 | 说明 |
|----------|--------|-------|
| `DEPLOYMENT_LICENSE_KEY` | 是 | 默认发布包内置（上方有 `# deployment-license-source=bundled` 注释）— 不生成 |
| `DEPLOYMENT_LICENSE_CIPHER` | 是 | 与 KEY 同源 — 不生成 |

许可证缺失或无效 → identity-service 拒绝启动。

## 生产常见（人工）

| 变量 | 机密 | 预检 |
|----------|--------|-----------|
| `LLM_API_KEY` | 否 | 可选（管理端模型密钥或 `.env`；安装时可空） |
| `CHATKIT_REGISTRY`、`CHATKIT_VERSION` | 否 | 拉取镜像 |
| `APP_URL`、Cookie 域 | 否 | 浏览器公网 URL |
| `ADMIN_EMAILS` | 否 | 初始管理员 |

## 可选人工（集成）

| 变量 | 机密 | 场景 |
|----------|--------|------|
| `TURNSTILE_SECRET`、`TURNSTILE_HOSTNAMES`、`TURNSTILE_SITEKEY` | 是（密钥） | 公网注册 |
| `FINOPS_STAFF_SLACK_WEBHOOK_URL` | 是 | Slack 通知 |
| `FINOPS_STAFF_NOTIFY_MIN_SEVERITY` | 否 | 通知门槛：`info`、`warning` 或 `critical`（默认 `warning`；无效或空 → `warning`）— 见 [finops-notifications](./finops-notifications.zh-CN.md) |
| 各通道 URL/密码 | 是 | 见 [finops-notifications](./finops-notifications.zh-CN.md) — 除上文 HMAC 外不由 gen-secrets 生成 |

## 可选邮件渠道（Reloop）

默认关闭（Compose：`docker-compose.prod.yml` 的 `email` profile；Helm：`services.email-connector.enabled: false`）。完整部署见 [邮件渠道](./email-channel.zh-CN.md)。

**email-connector** 容器：

| 变量 | 密钥？ | 必填 |
|------|--------|------|
| `DATABASE_URL` | 是 | 是（`?schema=email`） |
| `PORT` | 否 | 默认 `26464` |
| `ORCHESTRATOR_URL` | 否 | 是 |
| `IDENTITY_SERVICE_URL` | 否 | 是 |
| `INTERNAL_SERVICE_TOKEN` | 是 | 是（上文自动生成） |
| `EMAIL_CONNECTOR_TENANT_ID` | 否 | 可选 |

connector 上仅 dev：`RELOOP_*`、`EMAIL_CONNECTOR_AGENT_MAILBOX_DOMAIN`、`EMAIL_CONNECTOR_*` 别名（生产用 Admin）。

**对等服务**（**orchestrator 不设** `EMAIL_CONNECTOR_URL`）：

| 服务 | 变量 | Compose | Helm |
|------|------|---------|------|
| identity-service | `EMAIL_CONNECTOR_URL` | 运维在 `.env` 设 `http://chatkit-email-connector:26464`；重启服务 | `services.email-connector.enabled: true` 时 chart 注入 `http://email-connector:26464`；关闭时省略 |
| delivery | `EMAIL_CONNECTOR_URL`、可选 `CONFIG_EMAIL_CONNECTOR_URL` | 运维在 `.env` 设置；重启服务 | connector 启用时 chart 注入两 URL；关闭时省略 |

**勿**在 Helm `servicesEnv` 中手工设置对端 `EMAIL_CONNECTOR_*` — 由 chart 在启用 connector 时写入。

**Admin** → 渠道 → 邮件：`reloop_api_key`、`webhook_secret`、`domain_id`、`agent_mailbox_domain`、`api_base_url`（GET/PUT 脱敏）。

## 功能开关与 Durable 执行（`config/features.yaml` + `.env`）

> **最低发布版本：** `config/features.yaml` 自 FinHub 离线发布版 **`<MIN_FEATURES_YAML_RELEASE>`** 起支持（见 [`docs/tarball.md`](../tarball.md)）。`1.1.36` / `1.1.37` 等更早版本**不**包含也不读取 `config/features.yaml`，请继续通过 `.env`（Compose）或 `servicesEnv`（Helm）控制开关。

在 **`<MIN_FEATURES_YAML_RELEASE>`+** 版本中，共享运行时 rollout 与 operator 开关统一由 **`config/features.yaml`** 管理（参考模板：[`deploy/features.yaml.example`](../../deploy/features.yaml.example)）。在 Compose 上**不要**向 `.env` 写入非空默认开关值 — 否则会锁定为 `source: "env"`（`locked_by_env: true`）并遮蔽 YAML。在 **Helm** 上，镜像已内置发布包的 `config/features.yaml` 默认值（保持 `configBundle.enabled: false`）；Helm 修改开关的唯一支持方式是在站点 values 文件的 **`servicesEnv.<service>`** 下覆盖该环境变量（沿用默认值的开关省略即可；见 [`deploy/helm/README.zh-CN.md`](../../deploy/helm/README.zh-CN.md)）。

- **优先级：** 显式非空 env 覆盖 **>** `config/dev.yaml`（仅本地开发 `NODE_ENV !== "production"`）**>** `config/features.yaml` **>** 旧版单服务 YAML 回退 **>** 代码默认值。
- **YAML 1.1 引号规则：** YAML 中 `"off"`、`"on"`、`"yes"`、`"no"` 枚举字符串必须加双引号。
- **`config/services.yaml` 边界：** `features.honeytokens` 与 `features.auth_fabric`（`enabled`、`mode`、`enforcement_proxy_enabled`）保留在 `config/services.yaml`。
- **白标 Compose（`apply-whitelabel.sh`）：** 将 `durable-execution`（与 `readonly` 模式的 `finops-staff`）合并入 `FLEET_COMPOSE_PROFILES`，在 `${DEPLOY_ROOT}/config/features.yaml` 的 `rollout.durable_execution:` 下方写入 `# whitelabel-defaults-applied: durable_execution` 并将无行内注释的 `managed_admission: false` / `dp_chat_start: false` 翻为 `true`（除非 `.env` 显式关闭 `=0`/`false`/`no`/`off`），并在未设置时向 `.env` 写入 Rust FinClaw 所需的 `AI_INFRA_RS_DURABILITY_D1=1`。白标站点上 `dp_chat_start: true` 仍对 ag-ui-server、durable-execution 与 identity-service 生效；orchestrator 会忽略 `config/features.yaml` 与共享 `.env` 中的该开关。已启用 Host MCP 与轮次上下文绑定；本版本中 orchestrator 对话轮次路由提示默认保持关闭。在 YAML 中关闭时请保留 `# whitelabel-defaults-applied: durable_execution` 标记，防止重复执行重新打开。见 [`deploy/durable-execution.env.example`](../../deploy/durable-execution.env.example)。Helm durable-execution 工作负载：**不在本模板内**（Phase 1 仅 Compose）。
- **离线升级（`upgrade-env.sh` + `upgrade-offline-release.sh`）：** 仅在归一化值与最终生效的 `config/features.yaml` 一致时清理 `.env` 中未改动的旧版默认开关行（输出 `MIGRATE_FLAG <KEY>`）；对非默认值的已退役变量输出 `RETIRED_FLAG <KEY> -> <replacement>`；**绝不清理** `DURABLE_EXECUTION_MANAGED_ADMISSION`、`DURABLE_EXECUTION_DP_CHAT_START`、`FINCLAW_GUEST_FLAT_WORKSPACE` 与 `PLATFORM_POOL_ISOLATION_READY`。`upgrade-offline-release.sh` 会依据 `config/.features.yaml.shipped` 对 `config/features.yaml` 做三方合并：未改动的默认值采纳新版本默认（`UPDATE_DEFAULT`），客户修改连同 `# whitelabel-defaults-applied: durable_execution` 标记一并保留（`CARRY_FEATURE`），再次运行升级时保留升级后的修改（`KEEP_TARGET_EDIT`）。若无法读取 `config/.features.yaml.shipped`，合并会输出 `WARN_BASELINE_UNREADABLE`，且不会采纳新默认值。升级会注释掉不是 `mixed` 的 `AUTH_MODE` 行以及 `AGENT_MODE=emulated`，并匹配 `export` 与行首空白形式，因为这些行原先无效（输出 `COMMENTED_INERT_FLAG`）；`doctor.sh` 会重复这两条警告。`AUTH_MODE=local` 也会被注释掉，站点保持 `mixed`，与 `main` 相同。若站点确实使用 OIDC，请在升级后取消 `AUTH_MODE=oidc` 的注释；若确实使用 emulated agent，请取消 `AGENT_MODE=emulated` 的注释。除非有意改为仅本地登录，否则请保持 `AUTH_MODE=local` 为注释状态。`doctor.sh` 会查询 `identity.identity_providers` 中是否存在已启用的 OIDC 提供方，找到时不再发出崩溃循环警告；若无法检查数据库，该警告为条件性提示。旧的按服务 YAML 按打包后的发布 Compose 以及 `main` 当时的完整优先级迁移：只有该部署真正把变量传进进程时，非空的旧 `.env` 才算进程环境；否则看该部署注入的非空 Compose/Helm 默认值；然后是该服务挂载且当时会读取的旧 YAML；最后是默认值。打包后的 override 把整个 `./config` 挂进 ag-ui-server、identity-service、skill-service 和 persona-service。读者不一致时，共享 `config/features.yaml` 保持未见过该文件的服务的 `main` 值，升级会写入按服务的 `CHATKIT_PIN_<SERVICE>_<ENV>`（`PIN_SERVICE_ENV`）。文档中的环境变量优先于 `CHATKIT_PIN_*`；修改 `config/features.yaml` 不会盖过 pin。要改用共享值，删除对应的 pin 行。其他旧 Compose 曾忽略、现已生效的 `.env` 行（`PUBLIC_REGISTRATION_ENABLED`、`CONVERSATION_LEASE_MODE`、`CONVERSATION_STORE_MULTI_TENANT`、`SESSION_RUNTIME_SWITCH`、`CLAW_CONTRACT_HANDSHAKE`）仍输出 `NEWLY_ACTIVE_FLAG`。修改 `config/features.yaml` 后，请用 `./scripts/fleet.sh up -d --force-recreate` 重建整个栈。**从旧版升级的白标站点：** 早于 `features.yaml` 的旧版站点在 `.env` 中已有 `DURABLE_EXECUTION_MANAGED_ADMISSION=1` 和 `DURABLE_EXECUTION_DP_CHAT_START=1`（`upgrade-env.sh` 刻意保留）；由于 `.env` 优先于 `config/features.yaml`，在从 `.env` 删除这两行（交回 YAML 管理并恢复 `source: "yaml"`）或改为 `0` 之前，YAML 中的 `false` 不会生效。

### Compose profile 与 rollout 开关

| 变量（应急 `.env` 覆盖） | `config/features.yaml` 路径 | 密钥 | 说明 |
|--------------------------|-----------------------------|------|------|
| `FLEET_COMPOSE_PROFILES` | *（仅 env）* | 否 | 逗号分隔 profile；协调器栈须含 `durable-execution` |
| `DURABLE_EXECUTION_MANAGED_ADMISSION` | `rollout.durable_execution.managed_admission` | 否 | G1/G2 托管准入主门控（`apply-whitelabel.sh` 后为 `true`；`.env` 显式 `=0` 或 YAML 带 `# whitelabel-defaults-applied: durable_execution` 标记的 `false` 在升级/重跑后保留） |
| `DURABLE_EXECUTION_DP_CHAT_START` | `rollout.durable_execution.dp_chat_start` | 否 | G3（`chat-background-v1`；`apply-whitelabel.sh` 后为 `true`）。对 ag-ui-server、durable-execution 与 identity-service 生效。orchestrator 会忽略 `config/features.yaml` 与共享 `.env` 中的该行。已启用 Host MCP 与轮次上下文绑定；本版本中 orchestrator 对话轮次路由提示默认保持关闭。`.env` 显式 `=0` 或 YAML 带 `# whitelabel-defaults-applied: durable_execution` 标记的 `false` 在升级/重跑后保留 |
| `OPEN_LOOP_PUBLICATION_EFFECT_KEYS` | `rollout.open_loop.publication_effect_keys` | 否 | G4 OpenLoop publication effect keys（默认 `false`） |
| `OPEN_LOOP_DURABLE_OUTBOX_HANDOFF` | `rollout.open_loop.durable_outbox_handoff` | 否 | G4 OpenLoop durable outbox handoff — outbox 消费者接线前保持 `false` |
| `A2A_GATEWAY_DELEGATED_TASK_CONTROL` | `rollout.a2a_gateway.delegated_task_control` | 否 | G4 A2A 委派任务控制；开启时须设 `A2A_DELEGATED_TASK_STORE_PATH` |
| `A2A_DELEGATED_TASK_STORE_PATH` | *（仅 env）* | 否 | A2A 委派控制开启时的部署主机持久化文件路径 |
| `RESTATE_CRON_CUTOVER_PROTOCOL` | `rollout.claw_fleet.restate_cron_cutover_protocol` | 否 | **仅部署** — claw-fleet-manager cron 切换，非 Admin 运行时开关 |
| `AI_INFRA_RS_DURABILITY_D1` / `D2` / `D3` | `rollout.finclaw.durability_d1` / `d2` / `d3` | 否 | Rust FinClaw 持久性门控（读 env；`apply-whitelabel.sh` 设 `D1=1`，`D2`/`D3` 保持关） |
| `CONVERSATION_LEASE_MODE` | `rollout.conversation_lease_mode` | 否 | M1 会话租约模式：`"off"` \| `"log_only"` \| `"enforce"`（默认 `"off"`；`"enforce"` 对重叠对话轮次返回 HTTP 409 并延后重叠唤醒） |
| `SESSION_RUNTIME_SWITCH` | `rollout.conversation_store.session_runtime_switch` | 否 | 多运行时会话切换（默认 `false`） |

### 关键 `operator` 开关（唯一数据源：`config/features.yaml`）

| 变量（覆盖） | `config/features.yaml` 路径 | 默认值 | 说明 |
|--------------|-----------------------------|--------|------|
| `PROACTIVE_SUPER_AGENT_ENABLED` | `operator.proactive_super_agent.enabled` | `true` | 唯一主动式总开关 |
| `OPEN_LOOP_WAKE_WORKER` | `operator.open_loop.wake_worker_enabled` | `true` | 控制唤醒轮询循环，同时保留 OpenLoop HTTP 路由 |
| `FINCLAW_GUEST_FLAT_WORKSPACE` | `operator.claw_fleet.finclaw_guest_flat_workspace` | `false` | 豁免运行时固定值：FinClaw/Hermes 切换二进制默认值前，Compose/Helm 仍向 claw 运行时注入 `=1` |
| `PLATFORM_POOL_ISOLATION_READY` | `operator.identity.platform_pool_isolation_ready` | `false` | YAML 保持 `false` 使未启用的 K8s 集群平台池副本为 `0`；Compose 通过 `init-env.sh` 与 Compose 文件默认值（`${PLATFORM_POOL_ISOLATION_READY:-1}`）共同启用 |
| `CONVERSATION_STORE_MULTI_TENANT` | `operator.conversation_store.multi_tenant` | `false` | 本地开发与 Compose 默认单租户（与 `main` 一致）；Kubernetes/Helm 通过 `values.generated.yaml` 设为 `CONVERSATION_STORE_MULTI_TENANT=true` |
| `MCP_UI_REQUIRE_MCP_SERVERS_ALLOWLIST` | `operator.ag_ui.require_mcp_servers_allowlist` | `false` | Compose 下未挂载运行时 `mcp-servers.yaml` 前保持 `false`；Helm 开启 `configBundle.enabled=true` 时直接挂载 `mcp-servers.yaml` |
| `AUTH_MODE` | `operator.identity.auth_mode` | `"mixed"` | `"mixed"` \| `"local"` \| `"oidc"`。预检拒绝其他 `.env` 取值（含 `export` 与行首空白形式），并在 `oidc` 时发出警告（需要 `identity.identity_providers` 中已启用的 OIDC 提供方）。升级会注释掉不是 `mixed` 的行，包括 `export AUTH_MODE=...` 与行首空白形式，因为该行原先无效。`AUTH_MODE=local` 也会被注释掉，站点保持 `mixed`，与 `main` 相同。若站点确实使用 OIDC，请在升级后取消 `AUTH_MODE=oidc` 的注释。`doctor.sh` 会警告该注释行，并在有效 `AUTH_MODE=oidc` 时查询 `identity.identity_providers` 中是否存在已启用的 OIDC 提供方 |
| `OAUTH_PROVIDER_ENABLED` | `operator.identity.oauth_provider_enabled` | `false` | 按需启用的 Identity OAuth 提供方总开关（[`deploy/oauth-provider.env.example`](../../deploy/oauth-provider.env.example)） |
| `CLAW_CONTRACT_HANDSHAKE` | `operator.orchestrator.claw_contract_handshake` | `"warn"` | Host ↔ Claw 握手模式：`"off"` \| `"warn"` \| `"strict"` |

完整 `operator` 键见 [`deploy/features.yaml.example`](../../deploy/features.yaml.example) 与 [Durable 执行](../capabilities.zh-CN.md#durable-执行)。

## finops-staff 文档默认（客户姿态）

启用 finops-staff 时建议在 `.env` 保持：

```bash
FINOPS_STAFF_POLICY_MODE=readonly
FINOPS_STAFF_AUTO_ACT_DISABLED=true
FINOPS_STAFF_CLOSED_LOOP_ENABLED=false
```

Compose 覆盖（`${FINOPS_STAFF_AUTO_ACT_DISABLED:-true}` / `${FINOPS_STAFF_CLOSED_LOOP_ENABLED:-false}`）与 Helm（`finopsStaff.autoActDisabled: true`、`finopsStaff.closedLoopEnabled: false`，除非覆盖否则始终写入 Pod env）均与上表一致。已在发布语义 `cb3e6418` 核对。

## Helm 上的 finops-staff（认证与通知）

生产环境优先使用 **`finopsStaff.existingSecret`**，勿在 values 中写明文令牌。Chart 通过 **`finopsStaff.secretKeys`** 读取键名（默认如下）。**`finopsStaff.createSecret.enabled: true`** 仅用于开发/实验室（由 Chart 渲染 Secret）。**`finopsStaff.notifyMinSeverity`** 为 `info`、`warning` 或 `critical`（默认 `warning`），与 compose 的 `FINOPS_STAFF_NOTIFY_MIN_SEVERITY` 一致。

| Helm 值 | 默认 Secret 键 | 等效 compose `.env` |
|---------|----------------|---------------------|
| `secretKeys.alertWebhookToken` | `alert_webhook_token` | `FINOPS_STAFF_ALERT_WEBHOOK_TOKEN` |
| `secretKeys.internalApiToken` | `internal_api_token` | `FINOPS_STAFF_INTERNAL_API_TOKEN` |
| `secretKeys.approvalWebhookToken` | `approval_webhook_token` | `FINOPS_STAFF_APPROVAL_WEBHOOK_TOKEN` |

示例：[`deploy/helm/values-finops-staff-auth.example.yaml`](../../deploy/helm/values-finops-staff-auth.example.yaml)。Alertmanager 通过 `bearer_token_file` 挂载同一 Secret — 见 [`deploy/helm/values-alertmanager-finops.example.yaml`](../../deploy/helm/values-alertmanager-finops.example.yaml) 与 [finops-staff](./finops-staff.zh-CN.md#helm-认证密钥)。

## JWT 与许可证

- **JWT** — 磁盘 PEM + `.env`；轮换见发布包说明。
- **许可证** — 默认发布包在 `.env.example` 中内置一对。升级时随新发布包刷新。本包不提供许可证生成器。

完整存根列表：发布树 `.env.example` 第 11 节（finops）。
