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
| 4 | `preflight-env.sh` | 仍有占位符或许可证缺失则失败 |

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

## Durable 执行（白标 Compose 默认）

白标部署 `durable-execution` Compose profile（Restate + 协调器），并打开从对话发起的后台任务。`apply-whitelabel.sh` 在键未设置时把下列默认值写入 `deploy/.env`，并保留显式值。它不读取 [`deploy/durable-execution.env.example`](../../deploy/durable-execution.env.example)，该文件只是参考副本。1.1.37 及更早的发布包不会设置这些默认值：请对照你的发布包中的 `scripts/apply-whitelabel.sh`。Helm durable-execution 工作负载：**不在本模板内**（Phase 1 仅 Compose）。

| 变量 | 密钥 | 何时 | 说明 |
|------|------|------|------|
| `FLEET_COMPOSE_PROFILES` | 否 | 白标 Compose | 逗号分隔 profile；默认协调器栈须含 `durable-execution`。白标同时加入 `finops-staff`（只读） |
| `DURABLE_EXECUTION_MANAGED_ADMISSION` | 否 | 白标默认 `1` | `0`/`1`；托管准入主门控；需要 `AI_INFRA_RS_DURABILITY_D1` |
| `DURABLE_EXECUTION_DP_CHAT_START` | 否 | 白标默认 `1` | `0`/`1`；从对话发起的后台任务；需托管准入开启 |
| `AI_INFRA_RS_DURABILITY_D1` | 否 | 白标默认 `1` | `0`/`1`；FinClaw 声明支持 durable run。`AI_INFRA_RS_DURABILITY_D2` / `AI_INFRA_RS_DURABILITY_D3` 保持未设置（关） |
| `OPEN_LOOP_PUBLICATION_EFFECT_KEYS` | 否 | 可选 | `0`/`1`；OpenLoop publication effect keys |
| `OPEN_LOOP_DURABLE_OUTBOX_HANDOFF` | 否 | 可选 | `0`/`1`；OpenLoop durable outbox handoff。保持 `0`：设为 `1` 会使定时跟进（OpenLoop 唤醒）无法送达 |
| `A2A_GATEWAY_DELEGATED_TASK_CONTROL` | 否 | 可选 | `0`/`1`；开启时须 `A2A_DELEGATED_TASK_STORE_PATH` |
| `A2A_DELEGATED_TASK_STORE_PATH` | 否 | A2A 委派控制开启时 | 部署主机上的持久化文件路径 |
| `G5_HOST_TOOL_INVOCATION` | 否 | 可选 | `0`/`1`；host tool（Admin 只读至接线完成） |
| `RESTATE_CRON_CUTOVER_PROTOCOL` | 否 | 仅部署 | `0`/`1`；claw-fleet-manager cron 切换 — 非 Admin 运行时开关 |

Phase 1 优先级修复后，显式 `.env` 的 `0`/`false` 可覆盖发布 YAML 的 `true`。修改门控后执行 `./scripts/fleet.sh up -d`，再重建租户 claw。见 [Durable 执行](../capabilities.zh-CN.md#durable-执行)。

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
