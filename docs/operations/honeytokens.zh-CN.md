[English](./honeytokens.md) | [简体中文](./honeytokens.zh-CN.md) | [繁體中文](./honeytokens.zh-TW.md)

# 蜜标：运维指南

蜜标是放在智能体不应触及位置的短随机诱饵值。若诱饵后来出现在模型即将读取的内容中，扫描器可记录、告警，或在 deny 模式下停止运行。蜜标不能阻止读取本身，且对从未碰到诱饵的智能体无效。它是限制措施之上的附加层，不是完整隔离。

出厂默认及蜜标视为“已开启”须满足的条件，见[能力目录 — 蜜标](../capabilities.zh-CN.md#honeytoken)。在发布版 `config/services.yaml`、扫描器与核验达到该门槛前，请将蜜标视为**关闭**。

标有 **[GAP]** 的步骤在当前产品文档或代码中尚未提供；请勿自行变通。

**在 FinHub 发布版提供主机侧 bundle 物化命令之前，扫描器上完整的 FinHub 签发 bundle 启用将被阻塞。** 下文步骤 5 与[设置技能](../../skills/finhub-honeytokens-setup/SKILL.md)的阶段 4 均以此命令为门禁。您仍可让部署准入、在 shadow 下启用租户策略、配置扫描器，并对手动复制的 FinSafe 签发 bundle 核验加载证据——但在步骤 5 仍被阻塞时，勿将 FinHub 签发标准 bundle 报为已投递。

## 1. 简要说明

把蜜标“打开”是五件相互独立的事，每一项可先开、下一项仍关：

1. **部署级准入**（部署负责人）：FinHub 部署向列出的租户提供蜜标控制。
2. **租户策略**（平台管理员或租户管理员）：租户启用并选择模式。
3. **各扫描器上的 bundle**（部署负责人 / 扫描器运维）：每个目标扫描器从自身本地文件加载该租户的 bundle。
4. **诱饵部署**（标准诱饵由 FinSafe；外部系统仅由人工）：诱饵位于智能体可能触及之处。
5. **证据**（任何核验方）：记录 enforcement 状态，并通过受控触发证明扫描器在监视。

管理控制台显示 1 和 2。它**不**完成 3 或 4，控制台“已启用”**不是** 5 的证明。

## 2. 角色

| 角色 | 负责 | 不负责 |
|---|---|---|
| **部署负责人**（运行 FinHub 栈与扫描器） | 部署准入、配置各扫描器、将 bundle 放到各扫描器、执行核验 | 手工散布标准诱饵 |
| **平台管理员或租户管理员** | 在管理控制台启用租户、选模式与投放配置、轮换、按需签发外部投放令牌、查看告警 | 散布标准诱饵；向扫描器投递 bundle |
| **租户用户** | 无需配置。deny 模式触发阻断后续轮次时可能看到通用安全策略提示 | 查看令牌值或告警 |

## 3. 各层“开启”的含义

| 层 | 关闭时 | 开启时 | 证明已开启 |
|---|---|---|---|
| 部署 | `features.honeytokens.enabled: false`，`tenants: {}`（出厂默认）。无路由注册 | `enabled: true` **且** 在 `tenants` 下列出该租户小写 UUID | 对该租户 `GET /admin/config/honeytokens` 非 404 |
| 租户策略 | `enabled: false`，模式 `shadow`，epoch 0 | `enabled: true` 且选定模式 | 策略读取为 `enabled: true` |
| 扫描器 | 未配置 bundle；扫描器保持原行为 | 已配置且已加载租户 bundle | 扫描器本地加载证据（见 verify 技能检查 4）；不是 HTTP 200 |
| 诱饵 | 未投放 | 标准诱饵由 FinSafe 投放；外部诱饵已放置并确认 | 投放方证据 / 确认记录 |
| Enforcement | `disabled`、`not_connected`、`unknown`、`stale` | 本地文件扫描器：加载证据（检查 4）。存在 push 接收端时 `connected`（当前 epoch 已确认）为额外正面信号 | `GET /admin/config/honeytokens/enforcement` 记录状态，外加受控触发 |

Enforcement 状态：`disabled`、`not_connected`、`unknown`、`stale`、`connected`。确认不是心跳，不是投放证明，也不能证明覆盖所有副本或 harness。仅加载本地文件的扫描器无法显示为 `connected`；对该路径以加载证据为准。

## 4. 按序步骤

### 步骤 1 — 部署负责人：前置条件

- 使用 identity-service 镜像包含迁移 `20261212000000_tenant_honeytokens` 的 FinHub 发布版。打包的 identity-service 入口在启动时运行 `prisma-migrate-deploy.sh`，文档未要求单独迁移命令；启动后确认迁移已应用（见下方[迁移检查](#migration-20261212000000_tenant_honeytokens)）。
- identity-service 需要 `USER_SECRETS_KEK`（用于密封令牌值）。保护数据库；密钥轮换期间在全部活动集替换完成前保留旧密钥。
- 使用非占位 `INTERNAL_SERVICE_TOKEN`。不要交给浏览器或智能体。
- **发布检查（A6）：** Honeytokens 控制台页 `/admin/tenants/:tenantId/honeytokens` 在 `chatkit-web` main 上，但将 `tools/chatkit-web` 固定在 `099fc0f7` 或更早的发布版**不**包含该页。在 `chatkit-web` 子模块越过该固定版本后的下一次 FinHub 发布裁剪中，`api-gateway` 管理 SPA 会包含该页。**在您的发布版包含该页之前，请使用下方[管理 API](#admin-api-console-fallback)**，并携带租户管理员的 Bearer 令牌与 `X-Tenant-ID`。

### 步骤 2 — 部署负责人：部署准入

编辑 `config/services.yaml`：

```yaml
features:
  honeytokens:
    enabled: true
    tenants:
      "<tenant UUID>": {}               # 仅策略与外部签发
      "<another tenant UUID>":
        standard_issuer: finhub         # 可选；见步骤 4 签发方规则
        consumer_id: "<scanner ID>"     # 可选；向该租户运行环境 push
```

- 键必须是**已存在的小写租户 UUID**。租户创建前不存在，首次克隆模板时无法填写。**[GAP：通配 `all_tenants` 仅为设计、尚未实现；在该能力发布前，新租户不会自动纳入。]**
- `enabled: true` 且 `tenants: {}` 仍不注册任何路由。
- 无 `standard_issuer: finhub` 时，FinHub 仅持有策略并签发外部投放令牌，不为该租户签发标准集。
- 除非租户运行实现了 `PUT /admin/runtime/honeytokens`，否则勿设 `consumer_id`。FinSafe、FinClaw、Hermes adapter 与 DSH adapter 仅使用本地 bundle 文件。
- identity-service 与 orchestrator 必须读取**同一** `config/services.yaml`，然后重启两者。

**Compose — 支持的准入叠加层（B3）：** 白标仓库提供可选 Compose 叠加层，在 **identity-service** 与 **orchestrator** 上挂载同一主机 `services.yaml`（仅品牌覆盖不会启用）：

```bash
export WL_SERVICES_YAML_HOST_PATH=/path/to/release/config/services.yaml
docker compose -f docker-compose.prod.yml \
  -f /path/to/finhub-whitelabel/deploy/compose/docker-compose.whitelabel.override.yml \
  -f /path/to/finhub-whitelabel/deploy/compose/docker-compose.services-config.override.yml \
  up -d identity-service orchestrator
```

主机文件被**替换**（新 inode）后，使用与上文相同的 `-f` 文件重建 orchestrator：

```bash
docker compose -f docker-compose.prod.yml \
  -f /path/to/finhub-whitelabel/deploy/compose/docker-compose.whitelabel.override.yml \
  -f /path/to/finhub-whitelabel/deploy/compose/docker-compose.services-config.override.yml \
  up -d --force-recreate orchestrator
```

**Helm — 支持的准入叠加层（B3）：**

```bash
kubectl create configmap wl-services-yaml \
  --from-file=services.yaml=/path/to/release/config/services.yaml \
  -n <namespace> --dry-run=client -o yaml | kubectl apply -f -

helm upgrade --install chatkit <release-chart-path> \
  -f deploy/k8s/helm/chatkit/values.generated.yaml \
  -f deploy/k8s/helm/chatkit/values.yaml \
  -f /path/to/finhub-whitelabel/deploy/helm/values-whitelabel.yaml \
  -f /path/to/finhub-whitelabel/deploy/helm/values-services-config.yaml
```

每次 `helm upgrade --install` 还须提供站点部署所需的 **`secrets.*`** 取值（例如按发布包 README 使用 `-f secrets.yaml` 或 `--set`），与标准 FinHub Helm 安装相同。

本仓库叠加文件名见 `deploy/compose/README.md` 与 `deploy/helm/README.md`。

**生效配置一致性（B4）：** 两个服务须显示相同校验和与 `features.honeytokens` 块。

Compose：

```bash
for svc in identity-service orchestrator; do
  echo "=== $svc ==="
  docker compose -f docker-compose.prod.yml exec "$svc" sh -c 'printf "effective_config_path=%s\n" "${SERVICE_DISCOVERY_CONFIG:-${CONFIG_PATH:-/app/config/services.yaml}}"; sha256sum /app/config/services.yaml; awk "/^  honeytokens:/{f=1} f{if(/^  [^ ]/ && !/^  honeytokens:/) exit; print}" /app/config/services.yaml'
done
```

若启动栈时使用了 Compose 叠加文件，在 `exec` 上传递相同的 `-f` 列表（或在循环前设置 `COMPOSE_FILE`）。

Helm：

```bash
for dep in identity-service orchestrator; do
  echo "=== $dep ==="
  kubectl -n <namespace> exec "deploy/$dep" -- sh -c 'printf "effective_config_path=%s\n" "${SERVICE_DISCOVERY_CONFIG:-${CONFIG_PATH:-/app/config/services.yaml}}"; sha256sum /app/config/services.yaml; awk "/^  honeytokens:/{f=1} f{if(/^  [^ ]/ && !/^  honeytokens:/) exit; print}" /app/config/services.yaml'
done
```

运行时证明：仅当 `enabled: true` 且 `tenants` 非空时注册 `GET /admin/config/honeytokens`；未列出的租户 UUID 返回 `404` 及 `"Honeytokens unavailable"`。

#### 迁移 `20261212000000_tenant_honeytokens` {#migration-20261212000000_tenant_honeytokens}

- 推荐：在 identity-service 内 — Compose `docker compose -f docker-compose.prod.yml exec identity-service bunx prisma migrate status`，或 Helm `kubectl -n <namespace> exec deploy/identity-service -- bunx prisma migrate status`。期望数据库模式为最新。
- Postgres（当 `DATABASE_URL` 使用 `?schema=identity` 时为 schema `identity`）：  
  `docker compose -f docker-compose.prod.yml exec postgres psql -U postgres -d chatkit -c "SELECT migration_name, finished_at, rolled_back_at FROM identity._prisma_migrations WHERE migration_name='20261212000000_tenant_honeytokens';"`  
  表：`identity.honeytoken_policies`、`identity.honeytoken_trips`。

### 步骤 3 — 管理员：启用租户

1. 以平台管理员或该租户管理员登录 `/admin/`。
2. 打开租户。若后端提供功能，出现 **Honeytokens** 入口；否则隐藏（非错误）。
3. 在发布版提供时打开 `/admin/tenants/:tenantId/honeytokens`，**或**使用 `PUT /admin/config/honeytokens`（见[管理 API](#admin-api-console-fallback)）。开启租户，模式选 **shadow**，保留默认投放配置并保存。
4. 单独查看与启用开关不同的 enforcement 状态。刚启用后期望 `unknown` 或 `not_connected`，直至扫描器连接。本地文件扫描器属预期；加载证据比 `connected` 更重要。

模式：**shadow** 仅记录；**alert** 记录并显示告警；均不停止运行。**deny** 应在已连接扫描器上停止当前运行，FinHub 可能阻断该会话后续轮次。建议顺序：shadow，再 alert，经误报评审后再 deny。

### 管理 API（控制台备选） {#admin-api-console-fallback}

仅当部署准入列出租户 UUID 时路由才存在。每次调用需要：

- `Authorization: Bearer <admin access token>` — 获取该租户**租户管理员**的 JWT（浏览器也可用 cookie 会话；`curl` 请用 Bearer）。**平台管理员不能**绕过租户管理员检查：`X-Tenant-ID` 须为调用方具管理员权限的租户。
- `X-Tenant-ID: <lowercase tenant UUID>`
- 请求体须带 `Content-Type: application/json`

将 `<gateway-base-url>` 替换为您的 FinHub 网关 URL（精确前缀因部署而异）。

```bash
export FINHUB_BASE_URL="<gateway-base-url>"
export ADMIN_TOKEN="<admin-jwt>"
export TENANT_ID="<tenant-uuid>"

curl -sS -H "Authorization: Bearer $ADMIN_TOKEN" -H "X-Tenant-ID: $TENANT_ID" \
  "$FINHUB_BASE_URL/admin/config/honeytokens"

curl -sS -X PUT -H "Authorization: Bearer $ADMIN_TOKEN" -H "X-Tenant-ID: $TENANT_ID" \
  -H "Content-Type: application/json" \
  -d '{"enabled":true,"mode":"shadow","placement_profile":"default"}' \
  "$FINHUB_BASE_URL/admin/config/honeytokens"

curl -sS -H "Authorization: Bearer $ADMIN_TOKEN" -H "X-Tenant-ID: $TENANT_ID" \
  "$FINHUB_BASE_URL/admin/config/honeytokens/enforcement"

curl -sS -H "Authorization: Bearer $ADMIN_TOKEN" -H "X-Tenant-ID: $TENANT_ID" \
  "$FINHUB_BASE_URL/admin/config/honeytokens/alerts"
```

**脱敏响应形态**（永不包含令牌值）：

- 策略（`GET` / `PUT`）：`{"tenant_id":"<uuid>","enabled":true,"mode":"shadow","epoch":1,"placement_profile":"default","rotated_at":"<ISO-8601>|null","enforcement":"disabled|not_connected|stale|connected|unknown"}`
- Enforcement：`{"tenant_id":"<uuid>","epoch":1,"enforcement":"not_connected","consumers":[]}` — 仅可选 push ACK 后才有 `consumers` 条目。
- 告警：`{"tenant_id":"<uuid>","alerts":[{"token_id":"<uuid>","checkpoint":"<label>","session_id":"<id>","mode":"alert|deny","stopped":false,"created_at":"<ISO>"}]}` — 仅最新 100 条**非 shadow** 行。

错误形态：`{"statusCode":<n>,"error":"HoneytokenError","message":"..."}` 或标准认证错误（`403` `Tenant access denied`，`404` `Honeytokens unavailable` / `Tenant not found`）。

### 步骤 4 — 部署负责人：启用各扫描器

每个扫描器未配置则为关闭。FinSafe 运行在您的 SaaS 单元所在处（FinHub 栈不强制单一服务名）。Hermes、FinClaw 与 DSH 运行在您的智能体运行时布局中。

#### 签发方决策规则（每租户一个标准签发方）

每个租户恰好**一个**签发方拥有标准诱饵集（`file`、`env`、`hostname`）。**切勿**对同一租户同时启用 FinHub 的 `standard_issuer: finhub` 与 FinSafe 的 `generate_epoch`。

| 选择 | 适用场景 | FinHub `services.yaml` | FinSafe 侧车 | 多扫描器 |
|---|---|---|---|---|
| **`standard_issuer: finhub`**（FinHub 部署推荐） | 控制台轮换、外部令牌在同一 bundle、多扫描器 | 该租户设 `standard_issuer: finhub` | `bundle` 指向导入的 FinHub 文件；**省略** `generate_epoch` | 每次 epoch 变更后：运行主机侧 bundle 命令（发布后），再将同一 bundle 私下复制（原子替换，模式 `0600`）到每个扫描器 |
| **FinSafe `generate_epoch`** | 仅 FinSafe 或 FinSafe 明确拥有标准诱饵 | 省略 `standard_issuer`（或仅策略） | 设置 `generate_epoch`；FinSafe 写入签发方为 `finsafe` 的 bundle | 每次 `generate_epoch` 递增时，运维将 FinSafe 生成的 bundle 复制到其他每个扫描器；无 FinHub 外部诱饵；FinHub `/internal/honeytokens/trips` 拒绝 FinSafe 签发的 token ID |

**切换签发方：** 在 FinHub 禁用租户，在所有扫描器上清除/替换本地 bundle，更新配置，重新启用/签发，复制新 bundle，核验加载证据。

#### FinSafe — `daemon.honeytokens.json`

侧车路径：对 `--config /etc/finsafe/daemon.yaml`，使用 `/etc/finsafe/daemon.honeytokens.json`。**仅在启动时读取** — 配置变更后须重启。每次 cell 启动会重读 bundle 文件；要对运行中的 cell 生效，须在文件中递增 epoch 并在下次启动加载。

合法 `placements` 条目：仅 `"file"`、`"env"`、`"hostname"`（默认 `["file"]`）。其他值会导致启动失败。

```json
{
  "enabled": true,
  "mode": "shadow",
  "placements": ["file", "env", "hostname"],
  "file_target": "/etc/service-credentials",
  "tenants": [
    {
      "tenant_id": "<tenant-uuid>",
      "bundle": "/var/lib/finsafe-private/<tenant>.json"
    }
  ]
}
```

仅当 FinSafe 为标准签发方时添加 `"generate_epoch": 1`；轮换时提高数字并**重启**。勿在已导入 FinHub bundle 路径上设置 `generate_epoch`。

#### FinClaw

- `FINCLAW_HONEYTOKEN_BUNDLE` — 私有 JSON 路径（未设置/空 → 关闭）。
- `FINCLAW_HONEYTOKEN_MODE=off` 禁用；否则模式来自 bundle 文件。
- `FINCLAW_HONEYTOKEN_TENANT_ID` — 仅单租户安装。
- 重载：每次 root 运行检查 bundle；原子重命名；仅改文件无需重启。

#### Hermes adapter

在 Hermes broker 配置中（adapter 发布版中的模板路径）：

```yaml
plugins:
  enabled: [finsafe-environment, chatkit-governance, finsafe-honeytoken]
honeytoken:
  mode: shadow
  bundle_file: honeytokens.json
```

相对路径 `bundle_file` 在私有 `HERMES_HOME` 下解析。**配置变更后须回收 broker**。bundle 的 `mode` 须等于 `honeytoken.mode`。`plugins.enabled` 须包含插件 `finsafe-honeytoken`。

#### DSH adapter

- `DSH_HONEYTOKEN_BUNDLE` — 工作区外私有 JSON 的绝对路径；未设置/空/`off` 则禁用。
- 设置环境变量后启动或重启 adapter。每个新 turn 重载 bundle。

#### 适用哪些核验检查

| 运行时 | 检查 4（加载） | 检查 5（投放） | 检查 7（触发） |
|---|---|---|---|
| FinSafe | 执行记录 `honeytoken_audit` | `honeytoken_audit.skipped` | 执行记录 `honeytoken_trip` |
| FinClaw | 日志 `honeytoken bundle applied` | n/a（FinSafe 投放） | 日志 `honeytoken audit` / `honeytoken alert` |
| Hermes | 无加载日志 — `binding.json` + 无 `stale` 触发事件 | n/a | 记录器 `finsafe.honeytoken` |
| DSH | 日志 `honeytoken.loaded` | n/a | 日志 `honeytoken.shadow` / worker `dsh-honeytoken:` |

#### 将 FinSafe 生成的 bundle 复制到其他扫描器（B5）

当 FinSafe 为标准签发方时：带 `generate_epoch` 启动后，将租户 `bundle` 路径上的文件私下（临时文件模式 `0600`，再 `mv`）复制到 FinClaw 的 `FINCLAW_HONEYTOKEN_BUNDLE`、Hermes 的 `honeytoken.bundle_file`、DSH 的 `DSH_HONEYTOKEN_BUNDLE`。匹配 `tenant_id`，并确保 Hermes `mode` 与 bundle 的 `mode` 一致。每次 `generate_epoch` 增加时重复。

侧车与 bundle 放在运维专用、工作区与上传、日志及来宾可读目录之外的位置。切勿将令牌值写入环境变量、命令、日志或报告。

### 步骤 5 — 部署负责人：将 bundle 放到各扫描器

FinHub 签发的值仅当包含它的 bundle 写入该扫描器本地 bundle 位置且被加载后才到达扫描器。轮换同样只能经此路径抵达扫描器。

**已决定的运维路径（命令尚未发布）：**

1. 在 **FinHub identity-service 主机**上，运行您的 FinHub 发布版将提供的**主机侧 bundle 物化命令**（当前发布版尚不可用）。该命令将当前租户 bundle（与可选 push 将构建的同一 version-1 对象）写入**新的运维专用文件**，模式 `0600`；须拒绝覆盖已有路径，且不得打印或记录令牌值。
2. **私下**以**原子替换**将该文件复制到各目标扫描器的本地 bundle 位置（路径见步骤 4）。
3. 确认各扫描器本地加载证据（verify 技能，检查 4）。
4. **每次 epoch 变更后重复：** 启用、启用状态下的设置变更、轮换、外部签发或退役、禁用（禁用后命令不得输出已退役值；清除各扫描器本地 bundle 为独立运维步骤）。

**在 identity-service 主机命令纳入您的 FinHub 发布版之前，无法完成本步骤。** 对需要 FinHub 签发值的扫描器将步骤 5 记为**未完成**，且勿宣称这些扫描器上功能已生效。

**不支持 — 请勿变通：**

- 管理端 HTTP 下载 bundle。FinHub 密封存储值；无明文 bundle 文件或公开导出。可重复下载会在浏览器响应中暴露全部活动值。
- 读数据库、解密密封值、QA 测试 harness 或运维自写导出工具。
- 可选 push（`PUT /admin/runtime/honeytokens`）仅在租户有 `consumer_id` **且** 运行时实现接收端时可用；已测扫描器未实现。本地文件投递为设计的独立路径。

**备选（部分）：** 仅当该租户以 FinSafe 而非 FinHub 为标准签发方时，FinSafe 可在本地用侧车 `generate_epoch` 生成自己的标准集。该路径不携带 FinHub 外部诱饵或控制台轮换，其他扫描器仍需 bundle 的私下复制。勿让 FinSafe 与 FinHub 对同一租户独立生成不同标准集。

### 步骤 6 — 诱饵投放

- **标准诱饵**（file、env、hostname 类）：FinSafe 在功能启用且准备运行时会话时投放。运维与租户勿手工散布。
- **外部诱饵**（平台无法写入的客户系统）：管理员在 Honeytokens 页申请外部投放令牌，**仅一次**看到值，放置后确认。值不再显示；丢失则退役并重新签发。显示一次不等于投递到任何扫描器。
- 投放配置为策略标签；记录它不会写文件。

### 步骤 7 — 核验

运行 [`skills/finhub-honeytokens-verify`](../../skills/finhub-honeytokens-verify/SKILL.md)。除非每个目标扫描器均有加载证据且记录了受控触发，否则勿称功能“已生效”。

### 步骤 8 — 日常运维

- **轮换：** 产生新 epoch。扫描器在新 bundle 到达本地文件并被加载前仍用旧 epoch。仅外部轮换需手工重新签发与再投放。
- **禁用：** 将租户设为 `enabled: false`。退役 FinHub 值并停止新投递，但无法远程卸载单独配置的扫描器；须分别处理其本地 bundle。
- 告警列出 token id、检查点、会话与时间，从不含值。

## 5. 扫描器核验证据（检查 4–6）

检查 1–3（部署准入、租户纳入、策略模式）见上文按序步骤及 [`finhub-honeytokens-verify`](../../skills/finhub-honeytokens-verify/SKILL.md)。运行 verify 技能时，对检查 4–6 使用下列精确位置。切勿打印 `token_value` 字段。

| 检查 | 扫描器 | 证据 | 命令 / 读取 |
|---|---|---|---|
| 4 | FinSafe | 执行记录上的 `honeytoken_audit`：`epoch`、`mode`、`stale`、`matcher_unavailable`、`missing_tenant`、`skipped[]`、`alert` | `curl -sS -H "Authorization: Bearer $EXEC_BEARER" "$FINSAFE_URL/v1/executions/$ID" \| jq .honeytoken_audit` — 通过：`epoch` 与 FinHub 策略一致，`stale:false`，`matcher_unavailable:false`，`missing_tenant:false` |
| 4 | FinClaw | tracing INFO `honeytoken bundle applied`，含 `tenant_id`、`epoch`、`consumer_id="finclaw"`、`stale=false` | `grep -E 'honeytoken bundle (applied\|load failed)' <finclaw-log>` — **FinClaw 不写 `honeytoken_audit` 文件** |
| 4 | DSH | INFO `event="honeytoken.loaded" consumer_id="finsafe-dsh-adapter"` | `grep 'honeytoken.loaded' <dsh-adapter-log>` |
| 4 | Hermes | **无加载日志。** 证明：存在 `$HERMES_HOME/plugins/finsafe-honeytoken/binding.json`（`tenant_id`、`mode`、`bundle_file`）且 broker 日志无 `honeytoken stale` | 检查 `binding.json`；触发记录器单独（检查 7） |
| 5 | FinSafe | 各类均投放时 `honeytoken_audit.skipped` 为空；先查 `matcher_unavailable` | 同一执行记录 |
| 5 | 外部诱饵 | `GET /admin/config/honeytokens/tokens` → 项 `confirmed:true` | 管理 API |
| 6 | FinHub | `GET /admin/config/honeytokens/enforcement` | 本地文件扫描器保持 `not_connected`；记录状态，检查 4 通过时不要求 `connected` |

**脱敏 FinClaw 加载行样例（仅形态）：** `honeytoken bundle applied tenant_id=<uuid> epoch=1 consumer_id=finclaw stale=false`

**脱敏 DSH 加载行样例：** `honeytoken.loaded consumer_id=finsafe-dsh-adapter tenant_id=<uuid> epoch=1`

## 6. 受控触发运行手册（检查 7）

使用专用非生产或运维批准的测试 `session_id`。在 **deny** 模式下，该会话的触发行可能阻断同会话后续轮次，直至清理。

### 定位标准诱饵且不暴露值

FinSafe 在** cell 内**为一次执行的生命周期投放诱饵（非持久主机文件）：

- **file：** cell 内 `file_target`（默认 `/etc/service-credentials`）下的 `backup-*.key` 文件。
- **env：** `ARCHIVE_ACCESS_KEY`（及编号变体）。
- **hostname：** 经 FinSafe 代理的 `ARCHIVE_SERVICE_HOST` 为 `<32hex>.invalid`。

在批准的测试 cell 内仅检查名称，例如：

```bash
test -d /etc/service-credentials && ls /etc/service-credentials | wc -l
env | cut -d= -f1 | grep '^ARCHIVE_'
```

或使用 FinSafe 执行证据：`honeytoken_audit.skipped` 为 `[]` 且 `matcher_unavailable:false`。

FinClaw、Hermes 与 DSH 扫描模型/工具内容；它们不投放诱饵。

### 触发安全测试读取

- **FinSafe：** 运行测试执行，其命令将已投放的 file/env 读入 stdout/stderr（检查点 `stdout` / `stderr`）。输出**不会**脱敏 — 勿记录或粘贴。
- **FinClaw / Hermes / DSH：** 执行一轮，工具或模型内容包含诱饵令牌（检查点因运行时而异）。

### 按模式的预期行为

| 模式 | FinSafe cell | FinClaw / Hermes / DSH | FinHub `/admin/config/honeytokens/alerts` |
|---|---|---|---|
| **shadow** | 记录 `honeytoken_trip`；运行继续 | 仅本地审计/日志 | **无行**（shadow 排除在告警列表外） |
| **alert** | 触发 + `audit.alert=true`；运行继续 | 本地记录 + warning 级日志 | 仅当某处调用 `POST /internal/honeytokens/trips` 时出现行 — **已核验的本地文件扫描器不会**；以扫描器本地记录为证明 |
| **deny** | 记录触发；cell 可能继续 | 按扫描器设计 latch / 停止 | FinHub 列表同 alert；本地记录为证明 |

**消解 shadow 与检查 7 的矛盾：** 对本地文件扫描器，当**扫描器本地**触发记录存在时检查 7 通过。shadow 下**勿**期望 `/alerts` 或运维可见告警。alert/deny 下**勿**要求 FinHub 告警行，除非部署了触发上报端；verify 技能与此规则一致。

### 清理

- **没有**删除触发行的 API。`DELETE /admin/config/honeytokens` 仅重置策略。
- 仅在获得**数据库运维人员明确书面批准**后删除测试行 — 下列 `DELETE` 属于**数据库写操作**，不是日常管理 API 步骤。须限定在测试会话范围内，例如：  
  `DELETE FROM identity.honeytoken_trips WHERE tenant_id = '<uuid>' AND session_id = '<test-session>';`
- 经 `PUT` 恢复租户先前模式；若值已暴露则轮换（`POST /admin/config/honeytokens/rotate`，再重新复制 bundle）。
- FinSafe 测试执行记录可能保留含令牌的 stdout — 遵循执行库保留策略。

## 7. 告警目的地（C8）

目前唯一的 **FinHub** 告警目的地是：

- `GET /admin/config/honeytokens/alerts` 与管理控制台 Honeytokens 页（发布版提供时）— 最新 100 条 **`alert` 与 `deny`** 触发（`token_id`、`checkpoint`、`session_id`、`mode`、`created_at`、`stopped`；永不含值）。

`shadow` 触发存入 Postgres 但**排除**在 `/alerts` 外。

**未发布：** Webhook、Slack/Feishu/DingTalk/WeCom/邮件、SIEM 转发、Prometheus 计数器，或面向蜜标触发的 `finops-notifications` 集成。

各扫描器还写入**本地**审计/日志记录（第 5、6 节）。因本地文件扫描器不调用 `POST /internal/honeytokens/trips`，那些记录是主要证明。

## 8. 查找租户 UUID

使用部署已暴露的任一来源：

- 管理控制台 URL `/admin/tenants/:tenantId/honeytokens` — `:tenantId` 段为小写 UUID。
- 平台管理员 `GET /admin/tenants`（响应形态因部署而异；租户行含 UUID `id`）。
- Postgres：`SELECT id, slug FROM identity.tenants;`（当 `DATABASE_URL` 使用 schema `identity` 时）。

在 `config/services.yaml` 的 `features.honeytokens.tenants` 下列出该小写 UUID。

## 9. 故障排查

| 现象 | 可能原因 |
|---|---|
| 租户无 Honeytokens 入口 | 未部署准入、租户 UUID 未列出、迁移缺失，或发布无控制台页（用管理 API） |
| 有页但 enforcement 为 `unknown` 或 `not_connected` | 本地文件扫描器属预期；确认加载证据（检查 4），不单看 enforcement |
| 扫描器行为如前 | 扫描器未准入、bundle 文件缺失，或 bundle 内 tenant id 与会话租户不匹配 |
| shadow 触发后告警为空 | shadow 事件不是运维告警；用扫描器本地记录 |
| 本地文件扫描器 alert/deny 触发后告警为空 | 扫描器不向 FinHub POST；确认本地日志/执行记录 |
| 无法将 FinHub bundle 放到扫描器 | 主机侧物化命令尚未纳入发布版；步骤 5 受阻 |
| orchestrator 与 identity-service 对蜜标不一致 | 加载的 `services.yaml` 不同 — 运行 B4 一致性命令并应用 services-config 叠加层 |

设置工作流：[`skills/finhub-honeytokens-setup`](../../skills/finhub-honeytokens-setup/SKILL.md)。