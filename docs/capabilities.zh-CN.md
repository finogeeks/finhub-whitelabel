[English](./capabilities.md) | [简体中文](./capabilities.zh-CN.md) | [繁體中文](./capabilities.zh-TW.md)

# FinHub 功能目录

面向使用者的产品导览：[platform.zh-CN.md](./platform.zh-CN.md)。这是一份面向运维的清单，说明一套 FinHub 部署支持什么。FinHub 是治理与工作平面。它集成 **FinClaw**（当前实际运行的运行时），以及适配器上的 **Hermes**、**Codex**、**dsh**、**pi-agent**、**openclaw** 槽位，并以 **FinSafe** 作为隔离边界。更换框架时，策略、身份、审计和技能仍留在 FinHub。

本仓库是白标模板（品牌、人设包、部署覆盖层和这些文档）。应用镜像、`config/features.yaml` 和 `config/services.yaml` 在供应商离线发布包中。某项控制的默认值若在发布包里，本页会写明。本页不负责把功能打开。

产品页：[finaios.ai 上的 FinHub](https://finaios.ai/zh-hans/products/finhub/)。发布镜像仍可能使用旧名 `chatkit`。

## 默认值怎么取

只有在不依赖外部账户、且一个开关就足以让能力真正生效时，模板才适合默认打开。本模板还没有自己的生产租户，这个标准是合理的。它不是把每个可选项都打开的理由。

下列各项保持可选。每一项都需要本模板无法自行生成的账户或密钥：

| 控制项 | 保持可选的原因 |
|--------|----------------|
| 把 Identity 当作 OAuth 提供方 | 需要依赖方，以及公开的 issuer URL |
| Reloop 邮件渠道 | 需要自建 Reloop、已验证域名和 API 密钥 |
| Slack、飞书、钉钉、企业微信、SMTP、通用 webhook | 需要运维方自己的端点 |
| Cloudflare Turnstile | 公网注册需要 site key 和 secret |

**finops-staff** 可以作为有人值守的诊断运行。无人值守的自动处置和闭环修复保持关闭：`FINOPS_STAFF_AUTO_ACT_DISABLED=true`，`FINOPS_STAFF_CLOSED_LOOP_ENABLED=false`。停掉 finops-staff 不会停掉对话。

**Honeytoken** 是「只拨一个 `enabled` 开关并不够」的那一项。见 [Honeytoken](#honeytoken)。

## 功能索引

| 能力 | 私有化默认姿态 | 需要外部账户？ | 详见 |
|------|----------------|----------------|------|
| 身份、会话、租户，以及平台 / 租户 / 审核角色 | 随发布包堆栈开启 | 发布包许可证（随包内置） | [治理](#治理身份与审计) |
| 流式对话 | 开启 | 真实推理：管理端模型密钥或 `LLM_API_KEY` | [冒烟清单](./smoke-checklist.zh-CN.md) |
| 人设包 | 一次替换之后开启 | 否 | [人设包](./persona-pack-pin.zh-CN.md) |
| 产品名、登录主文案、表单文案 | 由 `apply-whitelabel.sh` 写入；重复执行保留管理端修改 | 否 | [管理端与本仓库](./admin-and-whitelabel.zh-CN.md) |
| Logo | 由 `apply-whitelabel.sh` 从 `branding/assets/` 上传；管理端替换后保留 | 否 | 同上 |
| 预置技能目录同步 | 管理端操作 | 发布包中的目录 URL | 同上 |
| 安装前技能检查、人工审核、FinSkills Hub | 产品路径 | 否 | [技能](#技能模板与工具) |
| 一次写入的对话记录 | 开启 | 否 | [治理](#治理身份与审计) |
| 自有数据库中的模型目录 | 开启 | 模型提供方密钥 | [治理](#治理身份与审计) |
| 任务授权、审批、静默时段、用量上限、急停 | 产品控制 | 否 | [治理](#治理身份与审计) |
| AG-UI 流、消息送达、收件箱、推送 | Web 路径开启；其他渠道可选 | 按渠道 | [渠道](#渠道oauth-与人机校验) |
| FinClaw 运行时 | 平台当前运行的运行时 | 否 | [运行时](#运行时) |
| 服务端运行时的 FinSafe 隔离 | 默认开启，每次执行一个单元 | `FINSAFE_AUTH_TOKEN` 由脚本生成 | [FinSafe](#finsafe) |
| Hermes 槽位与 confined 姿态 | 缺失时由 `init-env.sh` 补默认值 | 否 | [运行时](#运行时) |
| Codex、dsh、pi-agent、openclaw 槽位 | 适配器槽位 | 否 | [运行时](#运行时) |
| 集群管理（共享、按租户或混合） | 发布包舰队 | 否 | [运行时](#运行时) |
| 工具策略、定时运行、检查点 | FinClaw | 否 | [FinClaw](#finclaw) |
| A2A 委托签名密钥 | 生成 | 否 | [异步 Actor 模式](#异步-actor-模式) |
| 审批解析令牌 | 为空时生成 | 否 | [异步 Actor 模式](#异步-actor-模式) |
| 开环唤醒密钥 | 生成 | 否 | [开环](#开环) |
| Super Agent 工作层 | 平台的工作模型；以你的发布包管理说明确认界面 | 否 | [Super Agent](#super-agent-工作层) |
| Durable 执行（协调器 + Restate） | 白标 Compose **默认部署**（`durable-execution` profile）；`apply-whitelabel.sh` 在 `config/features.yaml` 中开启 `managed_admission` 与 `dp_chat_start` 并在 `.env` 中设 `AI_INFRA_RS_DURABILITY_D1=1`；G4/D2/D3/租约门控保持 **关** | 否 | [Durable 执行](#durable-执行) |
| Honeytoken | 出厂 `enabled: false`，`tenants: {}` | 不需要外部账户，但必须有扫描器和非空租户列表 | [Honeytoken](#honeytoken) |
| OAuth 提供方 | 关闭 | 依赖方 | [部署技能](../skills/finhub-deploy/SKILL.md) Phase 1.5 |
| Reloop 邮件 | 关闭 | 自建 Reloop | [邮件渠道](./operations/email-channel.zh-CN.md) |
| Turnstile | 关闭 | Cloudflare | [环境变量](./operations/env-reference.zh-CN.md) |
| Prometheus / Alertmanager / Grafana | 关闭，或复用已有栈 | 可选监控栈 | [监控](./operations/monitoring.zh-CN.md) |
| finops-staff | 关闭；若启用则为只读 | 仅诊断时不需要 | [finops-staff](./operations/finops-staff.zh-CN.md) |
| 事件通知渠道 | 关闭 | 是 | [通知](./operations/finops-notifications.zh-CN.md) |
| FinGuard 动作网关 | 你部署后再接入 | FinGuard 自己的安装 | [相邻产品](#相邻产品) |
| 网站嵌入小组件 | 托管伴侣，不在本仓库 | embed.finaios.ai | [渠道](#渠道oauth-与人机校验) |

## 声明部署启用了什么

本页列出可以打开的能力。[`deploy/enabled-capabilities.json`](../deploy/enabled-capabilities.json) 记录**本次**部署承诺的能力，用 [acceptance.zh-CN.md](./acceptance.zh-CN.md) 里的验收 ID 表示。打开某项控制仍按本页对应章节操作。发布包的 `./scripts/finhub-verify.sh` 会读取该声明：声明了的 「可选」或「看本版」行必须达到 Pass，未声明的保持 N/A，未知 ID 会让运行失败。

## 各层怎么摆

```mermaid
flowchart LR
  surfaces[FinDesk / 浏览器 / 渠道]
  hub[FinHub 治理]
  work[Super Agent 工作层]
  adapter[运行时适配器]
  finclaw[FinClaw]
  slots[Hermes / Codex / dsh / pi-agent / openclaw]
  safe[FinSafe]
  surfaces --> hub
  hub --> work
  work --> adapter
  adapter --> finclaw
  adapter --> slots
  finclaw --> safe
  slots --> safe
```

界面是对话、FinDesk，以及你打开的渠道。FinHub 决定谁可以运行什么。Super Agent 工作层把工作组织起来。适配器把它交给运行时。服务端运行时在 FinSafe 中执行。

## 治理、身份与审计

FinHub 决定谁可以使用哪些智能体和工具，在何种任务授权与审批之下运行，并设置静默时段、用量上限、审计、急停，以及账户、密钥与用量。

- **身份。** 认证和会话区分租户。平台、每个租户、审核人员各自有管理角色。
- **租户。** FinClaw 没有单用户模式。工作区、会话、记忆和定时任务按租户和用户分隔。
- **模型目录。** 目录在你自己的数据库里。你可以切换或混用提供方，包括自建模型，而不必挪动治理或审计。共享推理服务给平台上的智能体用。FinDesk 可以用同一批模型。
- **一次写入记录。** 与平台智能体的每段对话都追加到数据库拒绝修改、拒绝删除的存储。摘要和记忆从这份记录派生。
- **配额。** 并发和每分钟请求可以按进程、按用户封顶。迭代次数、token 预算和费用的租户默认值来自配置。用户级覆盖来自身份服务。
- **白标。** 本仓库播种产品文案和 Logo，挂载品牌资源，固定人设包，并声明启用的能力。上线后的 Logo、文案和预置技能同步在管理端完成；重新应用本仓库会保留这些修改。见 [admin-and-whitelabel.zh-CN.md](./admin-and-whitelabel.zh-CN.md) 与 [customize.zh-CN.md](./customize.zh-CN.md)。

许可证字段：`DEPLOYMENT_LICENSE_KEY` 与 `DEPLOYMENT_LICENSE_CIPHER`。默认发布包在 `.env.example`（Helm 为 `values-license.bundled.yaml`）里内置一份。本模板不会生成它们。许可证缺失或无效时，identity-service 拒绝启动。

## 技能、模板与工具

管理员在同一个控制台决定大家可以使用哪些智能体模板、可以安装哪些技能、智能体可以调用哪些工具。智能体真正能触及的范围，是这三者的交集。

每个技能在安装前都先接受检查。结果按 OWASP Agentic Skills Top 10 归类。硬编码密钥或路径穿越一类问题会直接拒绝该技能。审核人员可以批准、拒绝或停用，每项决定都有记录。

FinSkills Hub 是产品内的技能目录：部分权限批准、隔离、回滚，以及升级时的版本差异。获批准的技能与智能体使用同一套 FinSafe 单元。接入 FinGuard 后，技能对企业系统的动作经过它。

这条扫描路径与 [honeytoken](#honeytoken) 不是一回事。技能审核在安装前检查技能。Honeytoken 扫描器在运行时监视诱饵凭据是否被使用。

人设模板是 `persona-templates.json` 里的入门角色。**同步预置技能**是 `POST /admin/skills/sync-preset`，不会改那个文件。Compose profile 名 `persona-skill` 是人设栈，不是技能同步按钮。

## 运行时

集群管理器启动、路由并重启运行时实例。按租户策略，实例可以共享、按租户独立，或混合。服务端运行时默认在 FinSafe 沙箱服务中运行。

| 运行时 | 在 FinHub 上的角色 |
|--------|-------------------|
| **FinClaw** | 平台今天运行的运行时，服务端和 FinDesk 本地都是它。 |
| **Hermes** | 适配器槽位。上述键缺失时，`init-env.sh` 会写入 `FINSAFE_SKIP_LOCAL_SERVER=0` 和 `HERMES_EXECUTION_POSTURE=confined`。 |
| **Codex** | 适配器槽位。策略、身份、审计和技能留在 FinHub。 |
| **dsh** | 适配器槽位，同一契约。 |
| **pi-agent** | 适配器槽位，同一契约。 |
| **openclaw** | 观察器可能会探测的适配器槽位。指标可能只有健康检查。见 [监控](./operations/monitoring.zh-CN.md)。 |

采用另一种框架，不必 fork 本仓库，也不必搬走一次写入记录。挂接点是发布包里的运行时适配器。观察器后端打开时，FinClaw 的 Prometheus `/metrics` 在端口 `26450`。Hermes 和 openclaw 可能只暴露健康检查；探测失败的告警名是 `FinHubFinOpsAdapterProbeFailed`。

### FinClaw

FinClaw 是智能体循环、工具执行、记忆、技能和配额。它可以只对着一个模型提供方独立运行，也可以作为 FinHub 管理的运行时。它自己没有操作系统沙箱。边界是 FinSafe。在平台上，工具调用默认在隔离中执行。

- **工具策略。** 只读、有人监督，或完全。监督模式下，写操作和命令等待人工。批示从另一条通道返回，并使用单独的令牌，因此智能体不能批准自己。接入 FinGuard 后，对企业系统的写操作经过该网关。
- **定时与长时间运行。** 智能体可以在设定时间运行。每次定时运行都记在所绑定智能体的策略下。开启时，运行可以从持久检查点恢复。
- **追问与文件。** 请求含糊时，智能体可以在同一轮提出最多八个选项的选择题。它在工作区产出的文件以下载卡片出现在对话里。
- **契约。** HTTP 与 SSE，FinClaw 侧有一致性测试套件。macOS、Linux、Windows 有 CLI。本地第一次运行是 `finclaw init`、`finclaw setup`、`finclaw chat`。

产品页：[FinClaw](https://finaios.ai/zh-hans/products/finclaw/)。

## FinSafe

FinSafe 把智能体的每个动作放进自己的单元。在服务器上，这是沙箱即服务：使用内核控制（命名空间及该平台上的对应机制），每次执行一个沙箱，而不是在步骤之间闲置一台长期虚拟机。同一套策略和审计形态也覆盖桌面基底（macOS 上的 Seatbelt；Windows 上默认是受限令牌）。

网络按策略设置：拒绝、主机、代理或允许列表。策略走代理路径时，凭据留在单元外，以占位符注入。意图编译成带策略哈希的确定性计划。执行产生证明和审计记录。可以先用审计（学习）模式记录，再收紧强制执行。

`gen-secrets.sh` 生成 `FINSAFE_AUTH_TOKEN`。除非运维设置 `FINSAFE_SKIP_LOCAL_SERVER`，Hermes 使用本地 FinSafe 服务。

FinSafe 约束的是进程。它不决定某次业务写入该不该发生。那是接入后的 FinGuard 的决定。

产品页：[FinSafe](https://finaios.ai/zh-hans/products/finsafe/)。

## Super Agent 工作层

FinHub 的工作层与超级智能体工作台同一类交互。由 Finogeeks 实现。它不是 DeepSeek 的代码，也不构成与 DeepSeek 的合作或从属关系。

工作按这些对象组织：

| 对象 | 作用 |
|------|------|
| Mandate（任务授权） | 一件工作的权限和边界 |
| Ticket（工单） | 工作单元 |
| Assignment（指派） | 由谁或哪个运行时承接工单 |
| Eval（评估） | 如何判断结果 |
| 审批收件箱 | 策略拦住的步骤由人在此接受或拒绝 |

工作层把指派交给适配器后面的运行时。治理（审批、审计、用量上限、急停）留在 FinHub，运行时是 FinClaw、Hermes、Codex、dsh 或 pi-agent 时也一样。

[FinHub 产品页](https://finaios.ai/zh-hans/products/finhub/)写明：这里说明的是工作层的设计方式，不是托管参考部署上已经上线的界面。私有化部署以你这份发布包的管理说明为准，确认该构建暴露了哪些界面。本模板不添加这些界面。

## 异步 Actor 模式

一次智能体运行是一个异步承接工作的 actor。运维看得到的是下面这些契约。循环本身在发布镜像里。

- **流式。** 对话回复随时间以片段到达。[冒烟清单](./smoke-checklist.zh-CN.md)把一次性阻塞的整段回复视为未通过。
- **持久。** 开启时，FinClaw 的定时和长时间运行可以从检查点恢复。每次运行留下审计记录。
- **独立的审批通道。** 监督模式下的工具调用会等待。审批是另一次调用，使用自己的令牌。`INTERNAL_APPROVAL_RESOLVE_TOKEN` 为空时，`gen-secrets.sh` 会填上。正在执行的智能体不持有这个令牌。
- **智能体之间的委托。** `init-env.sh` 和 `fleet.sh` 保证 `A2A_DELEGATION_SIGNING_KEY`（至少 32 字节）。已有密钥会保留。委托经过签名，这样一个智能体可以把工作交给另一个，而不必把用户凭据复制给被调用方。
- **安置。** 集群管理器负责启动、路由和重启承载这个 actor 的实例。

收件箱、推送和渠道送达，是把结果交给当时没有守着这一轮的人。这些是送达，不是第二个智能体循环。

## Durable 执行

白标安装默认在 **Docker Compose** 上**部署** durable-execution 栈：Restate（已在基础舰队中）加上 `durable-execution` Compose profile 的 host 协调器。**Phase 1 范围内 Helm 不在本模板内** — 没有 durable-execution 工作负载 Chart；Kubernetes 运维另按发布包说明处理。

### 共享 `config/features.yaml` 与优先级

> **最低发布版本：** `config/features.yaml` 自 FinHub 离线发布版 **`<MIN_FEATURES_YAML_RELEASE>`** 起支持（见 [`docs/tarball.md`](./tarball.md)）。`1.1.36` / `1.1.37` 等更早版本**不**包含也不读取 `config/features.yaml`，请继续通过 `.env`（Compose）或 `servicesEnv`（Helm）控制。

在 **`<MIN_FEATURES_YAML_RELEASE>`+** 版本中，运行时 rollout 与 operator 开关统一由离线发布包提供的单一 **`config/features.yaml`** 管理（参考模板：[`deploy/features.yaml.example`](../deploy/features.yaml.example)）。在 Compose 上**不要**在 `.env` 中锁定默认开关值。在 Helm 上，镜像内置 `config/features.yaml` 默认值（保持 `configBundle.enabled: false`），运维覆盖请使用 **`servicesEnv.<service>.<FLAG>`**（见 [`deploy/helm/README.zh-CN.md`](../deploy/helm/README.zh-CN.md)）。

- **优先级：** 显式非空 env 覆盖 **>** `config/dev.yaml`（仅本地开发 `NODE_ENV !== "production"`，可叠加 `services.ag-ui-server.enforce_registered_agent`、`services.ag-ui-server.mcp_ui_proxy.require_mcp_servers_allowlist` 与 `services.conversation-store.multi_tenant`）**>** `config/features.yaml` **>** 旧版单服务 YAML 回退 **>** 代码默认值。
- **校验与失败语义：** `preflight-env.sh` 与 `doctor.sh` 会校验 `config/features.yaml`，缺失、无法解析或含未知键时返回非零。预检还会拒绝无效的 `.env` `AUTH_MODE`（必须为 `local`、`oidc` 或 `mixed`，含 `export` 与行首空白形式），并在有效模式为 `oidc` 时发出警告（预检无法检查 PostgreSQL）。`doctor.sh` 会查询 `identity.identity_providers` 中是否存在已启用的 OIDC 提供方：有效 `AUTH_MODE=oidc` 且找到已启用提供方时，不再发出崩溃循环警告；若无法检查数据库，该警告为条件性提示。当 `config/features.yaml` 无法解析时（例如空文件或未闭合引号），读取该文件的服务会拒绝启动。预检更严格：还会拒绝运行时加载器仍可能接受的文件，包括使用 Tab 缩进的文档。
- **YAML 1.1 引号规则：** YAML 中 `"off"`、`"on"`、`"yes"`、`"no"` 枚举字符串必须加双引号（如 `conversation_lease_mode: "off"`、`claw_contract_handshake: "warn"`）。
- **`config/services.yaml` 边界：** 服务发现以及 `features.honeytokens`、`features.auth_fabric`（`enabled`、`mode`、`enforcement_proxy_enabled`）保留在 `config/services.yaml`。
- **`.env` 边界：** 密钥、公开 URL、`FLEET_COMPOSE_PROFILES`、Rust FinClaw 的 `AI_INFRA_RS_DURABILITY_D1`（FinClaw 仍读 env）、`FINOPS_STAFF_*`、豁免运行时固定值（`FINCLAW_GUEST_FLAT_WORKSPACE=1`；Compose 通过 `init-env.sh` 与 Compose 文件默认值 `${PLATFORM_POOL_ISOLATION_READY:-1}` 共同启用 `PLATFORM_POOL_ISOLATION_READY=1`），以及临时应急覆盖。

### Compose profile 与 `apply-whitelabel.sh`

`./scripts/fleet.sh` 从 `deploy/.env` 读取 `FLEET_COMPOSE_PROFILES`。若**未设置**，发布默认只有 `persona-skill` 与 `claw-fleet-manager`。离线发布中的 [`./scripts/apply-whitelabel.sh`](./operations/install.zh-CN.md) 会保留你已选的 profile（`email`、`monitoring`、`auth-fabric` 等），并完成以下操作：

1. 将 `durable-execution`（以及 `readonly` 模式的 `finops-staff`，保持 `FINOPS_STAFF_AUTO_ACT_DISABLED=true` 与 `FINOPS_STAFF_CLOSED_LOOP_ENABLED=false`）合并进 `deploy/.env` 的 `FLEET_COMPOSE_PROFILES`。见 [`deploy/durable-execution.env.example`](../deploy/durable-execution.env.example)。
2. 在 `${DEPLOY_ROOT}/config/features.yaml` 的 `rollout.durable_execution:` 下方写入 `# whitelabel-defaults-applied: durable_execution` 标记，并将无行内注释的 `managed_admission: false` / `dp_chat_start: false` 翻为 `true`（白标站点上 `dp_chat_start: true` 仍对 ag-ui-server、durable-execution 与 identity-service 生效；orchestrator 会忽略 `config/features.yaml` 与共享 `.env` 中的该开关。已启用 Host MCP 与轮次上下文绑定；本版本中 orchestrator 对话轮次路由提示默认保持关闭） — 除非 `.env` 显式关闭（`DURABLE_EXECUTION_MANAGED_ADMISSION=0`/`false`/`no`/`off` 或 `DURABLE_EXECUTION_DP_CHAT_START=0`/`false`/`no`/`off`），此时 `.env` 与对应 YAML 键均保持 `false`。重复执行时，只要该标记存在（或任一键已为 `true`），`apply-whitelabel.sh` **绝不会**把 `false` 翻回 `true`；在没有标记时，某一行上的行内注释**只保护该行本身**，不会保护另一个键。**在 YAML 中手动关闭时请保留该标记行** — 删除标记会在下次应用时重新开启白标默认。从早于 `features.yaml` 的旧版本升级而来的既有白标站点，其 `.env` 中仍保留 `DURABLE_EXECUTION_MANAGED_ADMISSION=1` 和 `DURABLE_EXECUTION_DP_CHAT_START=1`（`upgrade-env.sh` 刻意保留）；由于 `.env` 优先于 `config/features.yaml`，在将这些行从 `.env` 删除或改为 `0` 之前，在 YAML 中设为 `false` 不会生效。
3. 未设置时在 `.env` 中写入 `AI_INFRA_RS_DURABILITY_D1=1`，供 Rust FinClaw 广播 D1 持久能力。
4. 其余 G4 OpenLoop/A2A、cron 切换、FinClaw D2/D3 及会话租约门控在 `config/features.yaml` 中保持**关闭**（若旧版 `.env` 曾打开，仅提示不改写）。

绑定挂载的 `config/features.yaml` 改动后，普通 `up -d` 不会重建已运行的容器。执行 `apply-whitelabel.sh` 后，请运行 `./scripts/fleet.sh up -d --force-recreate`，随后重建租户 claw 以使 `AI_INFRA_RS_DURABILITY_D1` 生效。单独修改 `config/features.yaml` 中某个开关后，请运行 `./scripts/fleet.sh up -d --force-recreate`（或显式列出所有读取该开关的服务；`identity-service` 会实时重读 YAML，因此管理端可能在其他服务重建前就已显示新值）。

```yaml
# config/features.yaml 节选（完整结构见 deploy/features.yaml.example）
rollout:
  durable_execution:
    # whitelabel-defaults-applied: durable_execution
    managed_admission: true            # DURABLE_EXECUTION_MANAGED_ADMISSION
    dp_chat_start: true                # DURABLE_EXECUTION_DP_CHAT_START
  open_loop:
    publication_effect_keys: false     # OPEN_LOOP_PUBLICATION_EFFECT_KEYS
    durable_outbox_handoff: false      # OPEN_LOOP_DURABLE_OUTBOX_HANDOFF（G4 outbox 消费者接线前必须保持 false）
  a2a_gateway:
    delegated_task_control: false      # A2A_GATEWAY_DELEGATED_TASK_CONTROL
  claw_fleet:
    restate_cron_cutover_protocol: false # RESTATE_CRON_CUTOVER_PROTOCOL（仅部署）
  finclaw:                             # Rust FinClaw 读取环境变量；此处为文档与校验对齐
    durability_d1: false               # AI_INFRA_RS_DURABILITY_D1（apply-whitelabel.sh 在 .env 写 =1）
    durability_d2: false               # AI_INFRA_RS_DURABILITY_D2
    durability_d3: false               # AI_INFRA_RS_DURABILITY_D3
  conversation_lease_mode: "off"       # CONVERSATION_LEASE_MODE（"off" | "log_only" | "enforce"）
  conversation_store:
    session_runtime_switch: false      # SESSION_RUNTIME_SWITCH
```

| `config/features.yaml` 路径 | 应急 env 覆盖 | 作用 |
|-----------------------------|--------------|------|
| `rollout.durable_execution.managed_admission` | `DURABLE_EXECUTION_MANAGED_ADMISSION` | G1/G2 主开关 — 托管 durable-run 准入（白标默认 `true`） |
| `rollout.durable_execution.dp_chat_start` | `DURABLE_EXECUTION_DP_CHAT_START` | G3（`chat-background-v1`；白标默认 `true`）。对 ag-ui-server、durable-execution 与 identity-service 生效。orchestrator 会忽略 `config/features.yaml` 与共享 `.env` 中的该开关。已启用 Host MCP 与轮次上下文绑定；本版本中 orchestrator 对话轮次路由提示默认保持关闭。 |
| `rollout.open_loop.publication_effect_keys` | `OPEN_LOOP_PUBLICATION_EFFECT_KEYS` | G4 OpenLoop inbox effect keys（默认 `false`） |
| `rollout.open_loop.durable_outbox_handoff` | `OPEN_LOOP_DURABLE_OUTBOX_HANDOFF` | G4 OpenLoop durable outbox 交接 — outbox 消费者接线前保持 `false` |
| `rollout.a2a_gateway.delegated_task_control` | `A2A_GATEWAY_DELEGATED_TASK_CONTROL` | G4 A2A 委派任务控制；启用前须设置 `A2A_DELEGATED_TASK_STORE_PATH` |
| `rollout.claw_fleet.restate_cron_cutover_protocol` | `RESTATE_CRON_CUTOVER_PROTOCOL` | **仅部署** — claw-fleet-manager 上的 cron 切换协议，非 Admin 运行时开关 |
| `rollout.finclaw.durability_d1` / `d2` / `d3` | `AI_INFRA_RS_DURABILITY_D1` / `D2` / `D3` | Rust FinClaw 持久性门控（从 env 读取；`apply-whitelabel.sh` 设 `D1=1`，`D2`/`D3` 保持关） |
| `rollout.conversation_lease_mode` | `CONVERSATION_LEASE_MODE` | M1 会话租约模式：`"off"`、`"log_only"` 或 `"enforce"`（默认 `"off"`；`"enforce"` 对重叠对话轮次返回 HTTP 409 并延后重叠唤醒） |
| `rollout.conversation_store.session_runtime_switch` | `SESSION_RUNTIME_SWITCH` | 多运行时会话切换（默认 `false`） |

`config/features.yaml` 中的关键永久 **`operator`** 开关（完整列表见 [`deploy/features.yaml.example`](../deploy/features.yaml.example) 与 [env-reference.zh-CN.md](./operations/env-reference.zh-CN.md#功能开关与-durable-执行configfeaturesyaml--env)）：
- `operator.proactive_super_agent.enabled`（`PROACTIVE_SUPER_AGENT_ENABLED`，默认 `true`）— 唯一主动式总开关。
- `operator.open_loop.wake_worker_enabled`（`OPEN_LOOP_WAKE_WORKER`，默认 `true`）— 控制唤醒轮询循环，同时保持 OpenLoop HTTP 接口可用。
- `operator.claw_fleet.finclaw_guest_flat_workspace`（`FINCLAW_GUEST_FLAT_WORKSPACE`，YAML 默认 `false`；在 FinClaw/Hermes 切换二进制默认值前，Compose 与 Helm 仍向 claw 运行时注入 `=1`）。
- `operator.identity.platform_pool_isolation_ready`（`PLATFORM_POOL_ISOLATION_READY`，YAML 默认 `false`，使未主动启用的 K8s 集群保持平台池副本为 `0`；Compose 通过 `init-env.sh` 与 Compose 文件默认值 `${PLATFORM_POOL_ISOLATION_READY:-1}` 共同启用）。

详见离线包内 `docs/operations/durable-execution.md`。

### 管理端可见性（只读）

**管理端 → System Capabilities**（平台管理员）展示部署状态、门控生效状态（全新安装的 `<MIN_FEATURES_YAML_RELEASE>`+ 站点上，由 `config/features.yaml` 管理的开关显示 `source: "yaml"`、`locked_by_env: false`；从旧版升级而来且 `.env` 仍保留 `DURABLE_EXECUTION_MANAGED_ADMISSION=1` 或 `DURABLE_EXECUTION_DP_CHAT_START=1` 的白标站点，或任何在 `.env` / Helm `servicesEnv` 中显式覆盖的开关，在移除这些 `.env` 行之前均显示 `source: "env"`、`locked_by_env: true`）以及多模式行的可选 `effective_mode`（如 `conversation_lease` 的 `"off"` | `"log_only"` | `"enforce"`）。接口为 identity-service `GET /admin/capabilities`（经网关 `/admin/config/capabilities`），包含 `proactive_super_agent` 与 `conversation_lease` 等精选能力行。Phase 1 **只读** — 请修改 `config/features.yaml`（或临时 `.env` 应急覆盖）并重建容器。实时 DB 开关（`deploy/system-capabilities.json`）属 **Phase 2**，不在本模板内。

## 开环

开环指一次经过签名的唤醒去恢复正在等待的工作。平台不会把结果送回一套无人值守的修复循环。

- `OPEN_LOOP_WAKE_JWT_SECRET` 为空时，`gen-secrets.sh` 会生成它（至少 32 个字符）。
- 发布镜像校验这次唤醒。本仓库不公布唤醒路由。工单里写变量名，不要粘贴值。
- 开环唤醒不是 finops 闭环。`FINOPS_STAFF_CLOSED_LOOP_ENABLED` 保持 `false`。闭环会让 finops-staff 自行推进修复。开环唤醒只认证对智能体工作的一次唤醒。

FinClaw 内部的日程、一次渠道事件，或一个人，都可以是发出唤醒的原因。密钥让这次调用可归属。它本身不会启动一次运行。

## Honeytoken

Honeytoken 是诱饵凭据。有东西试图使用它们时，扫描器上报。模式为 `shadow`、`alert` 和 `deny`。

`deny` 可以拒绝下一次模型调用。设计上，`deny` 放在有人复核过误报之后。最初的模式是 `shadow` 或 `alert`。

### 发布包出厂状态

出厂设置是 `enabled: false`，`tenants: {}`。

租户列表为空时不注册任何路由。`tenants` 仍为空时把 `enabled` 设为 `true`，也不会开始监视。文档中的启用方式是逐个写租户 id，而这些 id 要等租户创建之后才存在。

Honeytoken 配置在发布包文件 `config/services.yaml`。白标覆盖层不挂载这个文件。要改产品默认值，就改发布包配置，或改产品默认值本身。本仓库里的开关改不了它。

### 怎样才算真正打开

1. 控制项不依赖外部账户即可使用。
2. 新租户自动纳入。把每个租户 id 粘进配置不是稳态。
3. 模式默认是 `shadow` 或 `alert`。
4. 安装过程同时启用扫描器，并把包放到每个扫描器读取的位置。控制台显示已启用、但没有扫描器加载这个包，不算打开。
5. 除非某个扫描器已经加载该包，且一次受控触发出现在扫描器记录里，否则校验失败。控制台标志不是这项检查。

安装前的技能扫描不能满足第 4 项。那是另一类扫描器。

本模板写下这个标准。它不挂载 `config/services.yaml`，不登记租户，也不启动扫描器。在发布包配置和扫描器满足上面五项之前，把 honeytoken 视为关闭。

## 渠道、OAuth 与人机校验

| 路径 | 默认 | 说明 |
|------|------|------|
| Web 对话与 AG-UI | 随堆栈开启 | 结构化事件送到 FinDesk、浏览器和富客户端 |
| 送达、收件箱、推送 | 产品路径 | 把智能体消息送到这个人所用的渠道 |
| Reloop 邮件 | 关闭 | 整个部署共用一个已验证的发信域名。绑定模型 A：同一时间每个租户最多绑定一个发件地址。邮箱按 `(tenant, user, agent)` 开通。生产使用自建 Reloop。Reloop Cloud 仅用于实验。见 [email-channel.zh-CN.md](./operations/email-channel.zh-CN.md)。 |
| Identity OAuth 提供方 | 关闭 | `config/features.yaml` 中的 `operator.identity.oauth_provider_enabled`（可用 `OAUTH_PROVIDER_ENABLED` 覆盖）。issuer 和登录 URL 跟随你的主机。见[部署技能](../skills/finhub-deploy/SKILL.md) Phase 1.5。 |
| Turnstile | 关闭 | 隔离网络注册不要设置 `TURNSTILE_SECRET`、`TURNSTILE_HOSTNAMES`、`TURNSTILE_SITEKEY`。 |
| 网站嵌入 | 不在本仓库 | [embed.finaios.ai](https://embed.finaios.ai/) 用一个 script 标签加载已发布的 FinHub 智能体。发布令牌留在边缘保险库。嵌入边缘有自己的 Turnstile 检查。克隆本模板不会让私有化安装获得那条边缘。 |

本模板里的 Slack 是 **finops-staff 事件 webhook**，不是智能体对话渠道。同一套扇出可以使用飞书、邮件（SMTP）、钉钉、企业微信或通用 JSON webhook。没有渠道时，诊断仍会进行，只是不外发。见 [finops-notifications.zh-CN.md](./operations/finops-notifications.zh-CN.md)。

## 运维

| 范围 | 姿态 | 手册 |
|------|------|------|
| 安装 | [tarball.md](./tarball.md) 中的 tarball → `init-env` → `gen-secrets` → `preflight` → `load-images` → `fleet.sh up -d` → `doctor` → `apply-whitelabel.sh` | [install.zh-CN.md](./operations/install.zh-CN.md) |
| 监控 | 路径 A 复用已有 Prometheus。路径 B 自行部署。两者都可选。 | [monitoring.zh-CN.md](./operations/monitoring.zh-CN.md) |
| finops-staff | 关闭。若启用：未经安全确认前保持 `readonly`。自动处置关闭。闭环关闭。 | [finops-staff.zh-CN.md](./operations/finops-staff.zh-CN.md) |
| 通知 | 设置渠道 URL 之前关闭。严重级别下限默认 `warning`。 | [finops-notifications.zh-CN.md](./operations/finops-notifications.zh-CN.md) |
| 日常 | 升级、备份、日志、轮换、拆除 | [day-2-ops.zh-CN.md](./operations/day-2-ops.zh-CN.md) |

finops-staff 不在对话路径上。有人监督时的允许动作是 `log_rotate`、`fleet_restart` 和 `fleet_set_desired_replicas`（生产副本写入仍另有门闩）。它不删除卷、不做数据库故障转移、不缩到零，也不在节点上开 shell。

指标开始被采集后，运维会看到的告警名包括 `FinHubFinOpsAdapterProbeFailed`、`FinHubFinOpsCapabilityRegression` 和 `FinHubFinOpsComposeFinclawScrapeDown`。依赖集群级序列（kubelet、ingress、exporter）的表达式，只在这些序列存在时才会触发。

## 相邻产品

这些产品与 FinHub 相连。本模板不安装它们。

| 产品 | 关系 |
|------|------|
| **FinGuard** | 企业写入的动作网关。它保管系统凭据，检查这一次具体写入，抑制重复，并记录决定。FinSafe 约束进程；FinGuard 决定写入。 |
| **FinDesk** | 企业品牌桌面。本地智能体（FinClaw、Hermes、Codex、dsh、pi-agent 等）在设备上的 FinSafe 中运行。网络连接记在本机审计中心。模型和已审核技能可以来自 FinHub。 |
| **FinTether** | 把云端或桌面智能体连接到另一台电脑上的数据和工具。没有 FinHub 也可以用。 |
| **FinLore** | 智能体可通过 MCP 访问的知识库。 |
| **Fintology** | FinLore 知识所遵循的统一业务定义。 |
| **FinShield** | 限制助手在电脑上能做什么。基底是 FinSafe。 |
| **FinClip** | 给你的应用用的小程序运行时。 |

个人财富场景把 FinHub 用作顾问智能体的平台：对话、记忆和工具。公开方案页上的对话式 KYC 是示意图。适当性判断留在机构自己的模型和规则里，不在本产品中。

## 本目录点名的密钥

这些变量为空时，由 `gen-secrets.sh` 和 `init-env.sh` 填上。这里只写名字。不要把值提交进仓库。

| 名字 | 用途 |
|------|------|
| `FINSAFE_AUTH_TOKEN` | FinSafe 认证 |
| `OPEN_LOOP_WAKE_JWT_SECRET` | 开环唤醒 |
| `A2A_DELEGATION_SIGNING_KEY` | 智能体之间的委托 |
| `INTERNAL_APPROVAL_RESOLVE_TOKEN` | 审批通道 |
| `INTERNAL_SERVICE_TOKEN` | 舰队内部 API，包括 finops-staff 访问集群管理器 |
| `AI_INFRA_RS_CRON_INTERNAL_TOKEN` | FinClaw 定时工作；为空时镜像内部令牌 |

生成项与运维填写项的完整划分见 [env-reference.zh-CN.md](./operations/env-reference.zh-CN.md)。
