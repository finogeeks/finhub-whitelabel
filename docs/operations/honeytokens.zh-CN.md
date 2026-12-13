[English](./honeytokens.md) | [简体中文](./honeytokens.zh-CN.md) | [繁體中文](./honeytokens.zh-TW.md)

# 蜜标（Honeytokens）：运维指南

蜜标是放在智能体不应触及位置的短随机诱饵值。若诱饵后来出现在模型即将读取的内容中，扫描器可记录、告警，或在 deny 模式下停止运行。蜜标不能阻止读取本身，且对从未碰到诱饵的智能体无效。它是限制措施之上的附加层，不是完整隔离。

出厂默认及何谓“已开启”，见[能力目录 — Honeytoken](../capabilities.zh-CN.md#honeytoken)。在发布版 `config/services.yaml`、扫描器与核验达到该门槛前，请将蜜标视为**关闭**。

标有 **[GAP]** 的步骤在当前产品文档或代码中尚未提供；请勿自行变通。

## 1. 简要说明

把蜜标“打开”是五件相互独立的事，每一项可先开、下一项仍关：

1. **部署级准入**（部署负责人）：FinHub 部署向列出的租户提供蜜标控制。
2. **租户策略**（平台或租户管理员）：租户启用并选择模式。
3. **各扫描器上的 bundle**（部署负责人 / 扫描器运维）：每个目标扫描器从自身本地文件加载该租户的 bundle。
4. **诱饵部署**（标准诱饵由 FinSafe；外部系统仅由人工）：诱饵位于智能体可能触及之处。
5. **证据**（任何核验方）：记录 enforcement 状态，并通过受控触发证明扫描器在监视。

管理控制台显示 1 和 2，**不**完成 3 或 4；控制台“已启用”**不是** 5 的证明。

## 2. 角色

| 角色 | 负责 | 不负责 |
|---|---|---|
| **部署负责人**（运行 FinHub 栈与扫描器） | 部署准入、配置各扫描器、将 bundle 放到各扫描器、执行核验 | 手工散布标准诱饵 |
| **平台管理员或租户管理员** | 在管理控制台启用租户、选模式与投放配置、轮换、按需签发外部投放令牌、查看告警 | 散布标准诱饵；向扫描器投递 bundle |
| **租户用户** | 无需配置。deny 模式触发阻断后续轮次时可能看到通用安全策略提示 | 查看令牌值或告警 |

## 3. 各层“开启”的含义

| 层 | 关闭时 | 开启时 | 证明已开启 |
|---|---|---|---|
| 部署 | `features.honeytokens.enabled: false`，`tenants: {}`（出厂默认），无路由 | `enabled: true` **且** 在 `tenants` 下列出该租户小写 UUID | 对该租户 `GET /admin/config/honeytokens` 非 404 |
| 租户策略 | `enabled: false`，模式 `shadow`，epoch 0 | `enabled: true` 且选定模式 | 策略读取为 `enabled: true` |
| 扫描器 | 未配置 bundle；扫描器保持原行为 | 已配置且已加载租户 bundle | 扫描器本地加载证据（见 verify 技能检查 4）；不是 HTTP 200 |
| 诱饵 | 未投放 | 标准诱饵由 FinSafe 投放；外部诱饵已放置并确认 | 投放方证据 / 确认记录 |
| Enforcement | `disabled`、`not_connected`、`unknown`、`stale` | 本地文件扫描器：加载证据（检查 4）。存在 push 接收端时 `connected`（当前 epoch 已确认）为额外正面信号 | `GET /admin/config/honeytokens/enforcement` 记录状态，外加受控触发 |

Enforcement 状态：`disabled`、`not_connected`、`unknown`、`stale`、`connected`。确认不是心跳，不是投放证明，也不能证明覆盖所有副本或 harness。仅加载本地文件的扫描器无法显示为 `connected`；对该路径以加载证据为准。

## 4. 按序步骤

### 步骤 1 — 部署负责人：前置条件

- 使用 identity-service 镜像包含迁移 `20261212000000_tenant_honeytokens` 的 FinHub 发布版。打包的 identity-service 入口在启动时运行 `prisma-migrate-deploy.sh`，文档未要求单独迁移命令；启动后确认迁移已应用。
- identity-service 需要 `USER_SECRETS_KEK`（用于密封令牌值）。保护数据库；密钥轮换期间在全部活动集替换完成前保留旧密钥。
- 使用非占位 `INTERNAL_SERVICE_TOKEN`。不要交给浏览器或智能体。
- **发布检查：** 管理页 `/admin/tenants/:tenantId/honeytokens` 在 `chatkit-web` main 上，但其文档仍写“未合并或未发布”，且 `chatkit-middleware` main 将 `tools/chatkit-web` 子模块固定在 `099fc0f7`（2026-12-11 15:52 UTC+8），不含该页。确认您的发布版实际包含该页；否则以管理 API 为控制面。

### 步骤 2 — 部署负责人：部署准入

编辑 `config/services.yaml`：

```yaml
features:
  honeytokens:
    enabled: true
    tenants:
      "<tenant UUID>": {}               # 仅策略与外部签发
      "<another tenant UUID>":
        standard_issuer: finhub         # 可选；勿再使用独立标准签发方
        consumer_id: "<scanner ID>"     # 可选；向该租户运行时 push
```

- 键必须是**已存在的小写租户 UUID**。租户创建前不存在，首次克隆模板时无法填写。**[GAP：无“全部租户”或通配形式；新租户不会自动纳入。]**
- `enabled: true` 且 `tenants: {}` 仍不注册任何路由。
- 无 `standard_issuer: finhub` 时，FinHub 仅持有策略并签发外部投放令牌，不为该租户签发标准集。
- 除非租户运行实现了 `PUT /admin/runtime/honeytokens`，否则勿设 `consumer_id`。在已测扫描器中未发现该接收端实现。
- identity-service 与 orchestrator 必须读取**同一** `config/services.yaml`，然后重启两者。
  - **Compose [GAP / 注意]：** identity-service 将发布树 `./config` 挂载到 `/app/config`。`docker-compose.prod.yml` 中 orchestrator 无 `./config` 挂载，镜像构建时烘焙 `config/`。在依赖准入检查前确认 orchestrator 读取的文件（如 `SERVICE_DISCOVERY_CONFIG` / `CONFIG_PATH`）。
  - **Helm [GAP / 注意]：** 图表 config bundle 默认 `enabled: false`，仅列出 identity-service，未列 orchestrator。确认各服务如何获得 `services.yaml`。
- **模板 [GAP]：** 白标 Compose/Helm 叠加层仅挂载品牌、资产与 persona pack，不挂载 `config/services.yaml`。仅编辑本模板仓库文件不会改变该设置。

### 步骤 3 — 管理员：启用租户

1. 以平台管理员或该租户管理员登录 `/admin/`。
2. 打开租户。若后端提供功能，出现 **Honeytokens** 入口；否则隐藏（非错误）。
3. 打开 `/admin/tenants/:tenantId/honeytokens`，开启租户，模式选 **shadow**，保留默认投放配置并保存。
4. 单独查看与启用开关不同的 enforcement 状态。刚启用后期望 `unknown` 或 `not_connected`。Mac 控制台检查在启用租户 A 后见 “Enforcement unknown”。本地文件扫描器属预期；加载证据比 `connected` 更重要。

模式：**shadow** 仅记录；**alert** 记录并显示告警；均不停止运行。**deny** 应在已连接扫描器上停止当前运行，FinHub 可能阻断该会话后续轮次。建议顺序：shadow → alert → 经误报评审后再 deny。

### 步骤 4 — 部署负责人：启用各扫描器

每个扫描器未配置则为关闭：

| 扫描器 | 准入方式 | 说明 |
|---|---|---|
| FinSafe | 守护进程 YAML 旁可选 `daemon.honeytokens.json`（`--config /etc/finsafe/daemon.yaml` 时对应 `/etc/finsafe/daemon.honeytokens.json`） | 缺失、`enabled` 缺失或 `enabled: false` 保持原路径。侧车含 `mode`、`placements`、`tenants[]`（`tenant_id`、`bundle` 路径）。`generate_epoch` 让 FinSafe 本地签发；勿用于已导入 FinHub bundle 路径。变更后重启。 |
| FinClaw | `FINCLAW_HONEYTOKEN_BUNDLE` = 私有本地 JSON 路径 | 未设置/空或 `FINCLAW_HONEYTOKEN_MODE=off` 则禁用。bundle 内模式决定匹配。单租户才用 `FINCLAW_HONEYTOKEN_TENANT_ID`。 |
| Hermes adapter | 在 `plugins.enabled` 追加 `finsafe-honeytoken`，顶层 `honeytoken:` 设 `mode` 与 `bundle_file`；回收 broker | bundle 模式须与本地模式一致。相对 `bundle_file` 解析于私有 broker `HERMES_HOME` 下。 |
| DSH adapter | `DSH_HONEYTOKEN_BUNDLE` = 工作区外私有 JSON 绝对路径 | 未设置、空或 `off` 则禁用。 |

侧车与 bundle 放在运维专用位置，勿放入工作区、上传、日志或来宾可读目录。勿将令牌值写入环境变量、命令、日志或报告。

### 步骤 5 — 部署负责人：将 bundle 放到各扫描器

FinHub 签发的值仅当 bundle 写入该扫描器本地 bundle 位置且被加载后才到达扫描器。轮换同样依赖该路径。

**已决定的运维路径（命令尚未发布）：**

1. 在 **FinHub identity-service 主机**上，运行您的 FinHub 发布版将提供的**主机侧 bundle 物化命令**（当前发布版尚不可用）。该命令将当前租户 bundle（与可选 push 将构建的同一 version-1 对象）写入**新的运维专用文件**，模式 `0600`；须拒绝覆盖已有路径，且不得打印或记录令牌值。
2. **私下**以**原子替换**将该文件复制到各目标扫描器的本地 bundle 位置（见步骤 4）。
3. 确认各扫描器本地加载证据（verify 技能检查 4）。
4. **每次 epoch 变更后重复：** 启用、启用状态下的设置变更、轮换、外部签发或退役、禁用（禁用后命令不得输出已退役值；清除各扫描器本地 bundle 为独立步骤）。

**在 identity-service 主机命令纳入您的 FinHub 发布版之前，无法完成本步骤。** 对需要 FinHub 签发值的扫描器将步骤 5 记为**未完成**，且勿宣称功能已生效。

**不支持 — 请勿变通：**

- 管理端 HTTP 下载 bundle。FinHub 密封存储值；无明文 bundle 文件或公开导出。可重复下载会在浏览器响应中暴露全部活动值。
- 读数据库、解密密封值、QA 测试 harness 或运维自写导出工具。
- 可选 push（`PUT /admin/runtime/honeytokens`）仅在租户有 `consumer_id` **且** 运行时实现接收端时可用；已测扫描器未实现。本地文件投递为设计的独立路径。

**备选（部分）：** 仅当该租户以 FinSafe 而非 FinHub 为标准签发方时，FinSafe 可用侧车 `generate_epoch` 本地生成标准集。该路径不携带 FinHub 外部诱饵或控制台轮换，其他扫描器仍需 bundle 的私下复制。勿让 FinSafe 与 FinHub 对同一租户独立生成不同标准集。

### 步骤 6 — 诱饵投放

- **标准诱饵**（文件、环境、主机名等类）：FinSafe 在功能启用且准备运行时会话时投放。运维与租户勿手工散布。
- **外部诱饵**（平台无法写入的客户系统）：管理员在 Honeytokens 页申请外部投放令牌，**仅一次**看到值，放置后确认。值不再显示；丢失则退役并重新签发。显示一次不等于投递到任何扫描器。
- 投放配置为策略标签；记录它不会写文件。

### 步骤 7 — 核验

运行 [`skills/finhub-honeytokens-verify`](../../skills/finhub-honeytokens-verify/SKILL.md)。除非每个目标扫描器均有加载证据且记录了受控触发，否则勿称功能“已生效”。

### 步骤 8 — 日常运维

- **轮换：** 产生新 epoch。扫描器在新 bundle 到达本地文件并被加载前仍用旧 epoch。仅外部轮换需手工重新签发与再投放。
- **禁用：** 将租户设为 `enabled: false`。退役 FinHub 值并停止新投递，但无法远程卸载单独配置的扫描器；须分别处理其本地 bundle。
- 告警列出 token id、检查点、会话与时间，从不含值。

## 5. 故障排查

| 现象 | 可能原因 |
|---|---|
| 租户无 Honeytokens 入口 | 未部署准入、UUID 未列出、迁移缺失或发布无控制台页 |
| 有页但 enforcement 为 `unknown` 或 `not_connected` | 本地文件扫描器预期如此；确认加载证据（检查 4），不单看 enforcement |
| 扫描器行为如前 | 扫描器未准入、bundle 缺失或 bundle 内 tenant id 与会话租户不匹配 |
| shadow 触发后告警为空 | shadow 事件不是运维告警 |
| 无法将 FinHub bundle 放到扫描器 | 主机侧物化命令尚未纳入发布版；步骤 5 受阻 |

设置工作流：[`skills/finhub-honeytokens-setup`](../../skills/finhub-honeytokens-setup/SKILL.md).