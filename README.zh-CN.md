[English](./README.md) | [简体中文](./README.zh-CN.md) | [繁體中文](./README.zh-TW.md)

# FinHub

> **让编码智能体为你安装 FinHub。** 把下面这句话交给你的编码智能体：
>
> ```
> 运行 `curl -fsSL https://raw.githubusercontent.com/finogeeks/finhub-whitelabel/main/docs/agent-setup.md`，完整阅读全部内容，然后为我安装 FinHub。
> ```
>
> 智能体会按 [`docs/agent-setup.md`](./docs/agent-setup.md)（英文）操作，安装顺序与[快速开始](#快速开始)相同。安装过程中会停下来一次，等待供应商许可证和模型密钥，因此无法在无人参与的情况下完成。


### 企业级多租户智能体治理平台。适合在企业自己的服务器上本地部署。

<p align="center">
  <img src="./docs/assets/superagent-hero-zh-CN.gif" alt="FinHub Super Agent 工作流：请求变成任务授权、工单与指派，经过审批并留下证据，派发给 FinClaw（Codex、Hermes、DSH、pi-agent 就绪），再返回结果" width="100%">
</p>

<p align="center">
  <a href="./docs/assets/superagent-hero-v0.2.zh-hans.mp4"><b>观看 1080p Super Agent 演示视频（MP4）</b></a>
</p>

**FinHub 是企业级多租户智能体治理平台，适合在企业自己的服务器上本地部署。** 部署和本地定制都很简单：支持 Docker Compose 或 Kubernetes，并可启用可选的自监控。身份、策略、审批、技能与审计都留在 FinHub；智能体运行时通过统一的适配器契约接入。今天运行 FinClaw，之后接入 Hermes、Codex、DSH、OpenClaw 或 pi-agent，都不必重写治理。一个中枢治理多种智能体框架，并在你们自己的服务器上用 Super Agent 让 AI 扎根业务，同时使用你们自己的品牌。

本仓库是**公开白标模板**：fork 之后放上你们的名称、Logo 与人设包，再把部署流程（或编码智能体）指向供应商提供的离线发布包。

[为什么选 FinHub](#为什么选-finhub) · [运行时中立](#智能体运行时中立) · [智能体协作](#同一用户的智能体协作) · [Super Agent](#super-agent-工作层) · [FinSafe](#finsafe轻量级沙箱即服务) · [蜜标](#蜜标诱饵凭据) · [架构](#架构) · [白标](#白标与品牌) · [快速开始](#快速开始) · [产品页](https://finaios.ai/zh-hans/products/finhub/)

---

## 为什么选 FinHub

| | 能力 | 你得到什么 | 延伸阅读 |
|---|---|---|---|
| 1 | **智能体运行时中立** | 一个控制平面，任意智能体框架。FinClaw 随附为运行时；Hermes、Codex、DSH、OpenClaw、pi-agent 走同一套 claw API 接入。 | [运行时](./docs/capabilities.zh-CN.md#运行时) |
| 2 | **同一用户的智能体协作** | 如果你拥有多个智能体，你的 FinClaw 智能体知道其他智能体的存在，并能通过签名 A2A 把任务交给其中一个，即使它运行在不同框架上。只允许同一用户拥有的智能体。 | [协作](#同一用户的智能体协作) |
| 3 | **Super Agent 工作层** | 一个大请求会变成清晰的计划：允许做什么、拆成哪些工作、每件由谁做，策略要求时由人审批，并留下过程记录。它起源于 DeepSeek Super Agent 原型，由 FinHub 自行实现，不构成与 DeepSeek 的合作或从属关系。 | [Super Agent](./docs/capabilities.zh-CN.md#super-agent-工作层) |
| 4 | **FinSafe 沙箱即服务** | 每个智能体动作都在由操作系统强制执行、独立且短时的隔离空间中运行，出问题的工具无法随意触及服务器的其他部分。无需为每个沙箱起 microVM 或容器；服务端默认开启。 | [FinSafe](./docs/capabilities.zh-CN.md#finsafe) |
| 5 | **OpenLoop 主动跟进** | 让智能体稍后回来处理一件事，例如三小时后提醒你吃药，或在特斯拉发布季度业绩那天收盘后写一份市场研究报告。到了约定时间（30 天内），同一个会话被唤醒，执行一次跟进，并把结果写在原线程里。 | [开环](./docs/acceptance.zh-CN.md#开环) |
| 6 | **异步 Actor 模式与 A2A** | 和 Grok Bot 一样，智能体还在处理时，你可以继续发消息。每个会话由一个工作者按顺序处理，消息不会互相打架。回复边生成边显示，长任务可以从中断处继续，有风险的操作等人审批，智能体之间交接工作也不需要交出你的密码。 | [异步 Actor](./docs/capabilities.zh-CN.md#异步-actor-模式) |
| 7 | **E-mail Reloop** | 人们可以给智能体发邮件并收到它的邮件回复；每个用户与智能体在你们自建的邮件服务器和已验证域名上拥有独立邮箱。 | [邮件渠道](./docs/operations/email-channel.zh-CN.md) |
| 8 | **自监控与受监督自愈** | 可选的监控，在你们自己的服务器上关注 FinHub 的健康状况，把告警发到团队使用的聊天或邮件工具，并提出修复建议，经人工批准后才执行。 | [监控](./docs/operations/monitoring.zh-CN.md) |
| 9 | **蜜标** | 可选的假凭据，作为诱饵放置。智能体一旦取用，按模式记录、告警或停止运行。默认关闭。 | [蜜标](./docs/operations/honeytokens.zh-CN.md) |
| 10 | **默认即治理与安全** | 租户感知的角色、一次写入审计、独立通道审批、用量上限、急停、提示注入包裹与脱敏。 | [治理](./docs/capabilities.zh-CN.md#治理身份与审计) |
| 11 | **审过再跑的技能** | 安装前扫描并按 OWASP Agentic Skills Top 10 归类，人工审核，可插拔扫描器，FinSkills Hub。 | [技能](./docs/capabilities.zh-CN.md#技能模板与工具) |
| 12 | **轻松的本地部署与定制** | 你们的品牌与人设包，部署在企业自己的服务器上，支持 Docker Compose 或 Kubernetes（Helm）、离线安装，以及编码智能体部署技能。 | [产品导览](./docs/platform.zh-CN.md#按你们的方式部署) |

---

## 智能体运行时中立

<p align="center">
  <img src="./docs/assets/finhub-callout-hub.webp" alt="Super Agent 居中，连接 FinClaw、Codex、Hermes、DSH 与 pi-agent" width="88%">
</p>

**一个控制平面，任意智能体框架。** FinHub 把身份、策略、审批、技能与审计留在自己这一侧，通过统一的 claw API 契约把工作交给运行时。更换框架时，管理端、一次写入记录与技能规则都不用动。Fleet manager 负责启动、路由与重启运行时实例，部署方式可为共享、每租户独占或混合。

| 运行时 | 在 FinHub 上 |
|--------|-------------|
| **FinClaw** | FinHub 随附的运行时：从第一个请求起即多用户，具备工具、记忆、技能、cron、MCP、子智能体，以及员工电脑上的 CLI。 |
| **Hermes** | 同一套 claw API，以 Hermes 为循环；每个 broker 由 FinSafe 隔离。 |
| **Codex** | 同一套 claw API，前置于 Codex app server；子进程由 FinSafe 包住。 |
| **DSH** | 同一套 claw API，前置于 DeepSeek Harness（dsh）；每个会话一个框架进程。 |
| **OpenClaw** | 面向已在使用该框架团队的适配器插槽。 |
| **pi-agent 及其他** | 同一契约上的开放适配器插槽。 |

可以按租户切换或混用运行时，无需重写治理。详见 [`docs/capabilities.zh-CN.md#运行时`](./docs/capabilities.zh-CN.md#运行时) 与 [`docs/platform.zh-CN.md#运行时`](./docs/platform.zh-CN.md#运行时)。

## 同一用户的智能体协作

**如果你拥有多个智能体，它们能找到彼此并交接工作，即使运行在不同的智能体框架上。** 一个用户可以拥有多个智能体，各自运行在最合适的框架上：FinClaw、Hermes、OpenClaw、Codex、DSH，或外部 A2A 端点。每一轮对话中，FinHub 都会给 FinClaw 智能体一份同一用户名下其他智能体的兄弟列表（id、名称、框架、描述）。该智能体可以通过 FinHub 管理的网关，用签名 A2A 把任务委派给其中一个：对自身工作区对端调用 `a2a_send`，并携带按轮签发的委派令牌。

网关强制执行以下边界：

- **仅限同一所有者。** 只放行同一用户拥有的智能体。
- **禁止自调用。** 智能体不能回调自己。
- **跳数有上限。** 委派深度受限；随附配置为 4 跳。
- **会话相互隔离。** 被委派的会话按租户与用户分开。

**使用场景。** 你拥有两个智能体：一个用于日常问答的 FinClaw 智能体，一个用于写代码的 Codex 智能体。你请 FinClaw 智能体修复一个报错的脚本。它在自己的列表里看到你的 Codex 智能体，通过 FinHub 网关用签名 A2A 把编码任务交给它，工作始终留在你自己的智能体之间。它不能把任务交给其他用户的智能体，也不能调用自己。

由 FinClaw 智能体发起这类委派；其他框架上的智能体与外部 A2A 智能体负责接收。每次委派是一轮、只在一个用户之内。随附配置开启兄弟列表；它可以关闭，未设置时代码默认关闭。相关文档：[异步 Actor 模式](./docs/capabilities.zh-CN.md#异步-actor-模式)，以及 [`docs/acceptance.zh-CN.md`](./docs/acceptance.zh-CN.md#渠道) 中的 AA-05 与 CH-07 行。

## Super Agent 工作层

**Super Agent 接手一个大请求（需要不止一次回复才能完成的请求），把它变成有计划的工作，让人可以审批，事后也能核查。** 它把请求拆成若干部分，决定每部分由哪个智能体来做，把需要人工审批的步骤拦下来，并记录结果是如何评判的。

FinHub Super Agent 起源于 DeepSeek Super Agent 原型。它由 FinHub 自行实现，不是 DeepSeek 的代码，也不构成与 DeepSeek 的合作或从属关系。

**使用场景。** 经理要求对供应商合同做一次季度审查。Super Agent 记录这项工作中智能体可以做什么、不能做什么（任务授权），把工作拆成工单，例如收集合同、汇总风险，把每个工单指派给租户运行时上的智能体，并把策略拦下的步骤送到审批收件箱交给人处理。工作完成后，结果以及结果如何被评判（评估）都有记录。

请求的流转过程如下：

```
请求 ─▶ 任务授权 (Mandate) ─▶ 工单 (Ticket) ─▶ 指派 (Assignment) ─▶ 审批收件箱 + 证据 ─▶ /ai/wake ─▶ 运行时（FinClaw · Hermes · Codex · DSH · pi-agent）─▶ 结果 + 评估 (Eval)
```

| 对象 | 作用 |
|------|------|
| **Mandate（任务授权）** | 这项工作的授权与边界：智能体可以做什么、不能做什么。 |
| **Ticket（工单）** | 这项工作中的一个单元。 |
| **Assignment（指派）** | 由哪个智能体或运行时接手该工单。 |
| **Eval（评估）** | 如何评判结果。 |
| **审批收件箱** | 策略拦下的步骤，由人在这里接受或拒绝。 |

任务授权决定能否派发到适配器后面的租户运行时。无论哪个运行时执行工单，审批、审计、上限与急停都留在 FinHub。请用 [`docs/acceptance.zh-CN.md`](./docs/acceptance.zh-CN.md#super-agent) 中的 SA-01 至 SA-06 行，对照你们发布版本实际提供的界面打分。详见 [`docs/capabilities.zh-CN.md#super-agent-工作层`](./docs/capabilities.zh-CN.md#super-agent-工作层)。

## FinSafe：轻量级沙箱即服务

智能体运行命令或调用工具时，这个动作不应该碰到它无权接触的文件、网络或资源。许多智能体平台为每个沙箱单独起一台 microVM 或一个 Docker 容器来隔离工作。**FinSafe 走更轻的路线：** 每个智能体动作都在由操作系统强制执行的独立短时单元中运行，每次执行一个沙箱，而不是在步骤之间闲置的长驻虚拟机。在 FinHub 服务端，这些单元就是沙箱即服务（Sandbox-as-a-Service），并且**默认开启**。

**使用场景。** 智能体被要求总结一份报告，为此运行一个脚本。脚本在自己的 FinSafe 单元中运行。如果该单元的策略禁止联网，脚本就无法访问网络，并且只能看到策略允许的文件。这一步完成后，单元即被销毁。

| 平台 | 单元如何强制执行 |
|------|------------------|
| **Linux** | 命名空间（bubblewrap）、seccomp、cgroup v2、可选 Landlock |
| **macOS** | Seatbelt |
| **Windows** | AppContainer；桌面底座使用受限令牌 |

- **按策略控制网络。** 每条策略可选 deny、host、proxy 或白名单。走 proxy 路径时，凭据留在单元之外，只以占位符注入。
- **确定且可证明。** 意图编译为带策略哈希的确定性计划；每次执行都产生证明（attestation）与审计记录。
- **先学习，后收紧。** 审计（学习）模式会先记录本会被拒绝的操作，再由你收紧规则。
- **服务端与桌面同一形态。** 同一套策略与审计形态覆盖服务端单元与桌面底座。
- **每个框架都受约束。** FinClaw 的工具调用，以及 Hermes、Codex、DSH 子进程，都在单元中运行。

单元共享宿主机内核；边界来自上述操作系统控制，而不是硬件隔离。FinHub 本身仍以 Docker Compose 或 Helm 部署。FinSafe 决定进程*如何*运行；接入 [FinGuard](./docs/capabilities.zh-CN.md#相邻产品) 后，由它决定一次业务写入*是否*发生。详见 [`docs/capabilities.zh-CN.md#finsafe`](./docs/capabilities.zh-CN.md#finsafe) 与 [`docs/platform.zh-CN.md#finsafe`](./docs/platform.zh-CN.md#finsafe)。

## OpenLoop：主动跟进承诺

**OpenLoop 让你请智能体稍后回到同一会话，一次性处理某件事。** 用户，或该会话中的智能体，可以留下一个**一次性跟进**：一条指令和一个 **30 天内**的到期时间。到点后，FinHub 唤醒**同一个会话**，带着工具执行这条指令，并把结果写回原线程。

**使用场景。**

- “三小时后提醒我吃药。”智能体确认时间，不会现在提醒你。三小时后，同一个会话被唤醒，并在那里发出提醒。
- “特斯拉发布季度业绩那天收盘后，在这里给我一份特斯拉的市场研究报告。”你把这次跟进定在预计发布之后的某个时间，且在 30 天内。到点后，同一个会话被唤醒，查看特斯拉已发布的内容，并把报告写在那个线程里。OpenLoop 按你设定的时间唤醒，不会盯着业绩发布，在结果一出来时自行开始。如果你说的是“每周四”，这种重复性工作会交给定时任务（cron）。

- **签名唤醒。** 唤醒调用由 `OPEN_LOOP_WAKE_JWT_SECRET` 认证，该密钥由 `gen-secrets.sh` 生成。
- **不静默回退。** 没有声明支持开环唤醒的运行时会返回明确的不支持错误，而不是悄悄换个地方执行。
- **先征得同意。** 渠道未获同意前，不会向该渠道发送任何内容。
- **静默时段。** 落在静默时段内的唤醒会顺延到时段结束。
- **续期、列出与取消。** 跟进按租户列出；正在唤醒的那一条不能取消。
- **不是 cron。** 重复性的工作走持久化的定时任务。

详见 [`docs/acceptance.zh-CN.md#开环`](./docs/acceptance.zh-CN.md#开环)（OL-01 至 OL-07）与 [`docs/capabilities.zh-CN.md#开环`](./docs/capabilities.zh-CN.md#开环)。

## 异步 Actor 模式

**和 Grok Bot 一样，和智能体对话不会卡住你：它还在处理时，你可以继续发下一条消息。** 每个会话有一个工作者，按顺序处理这个会话的消息，即使涉及多条消息、审批和其他智能体，对话也保持有序。用技术术语说，每次智能体运行都是一个 actor，为一个会话异步承接工作。

**使用场景。** 你请智能体起草一份方案，在它完成之前又发了“再加上报价”，接着又发了另一件事，例如总结昨天的笔记。你不必等第一条回复出来再发下一条。后面这些消息不会另起一个工作者与前一个争抢。当运行时支持会话信箱时，发送会立即返回，消息排队等待。你会在这个会话里按顺序收到回复，回复边生成边显示。不同会话各有自己的工作者，一个对话里的工作不会挡住另一个对话。如果起草过程需要一个受监督的操作，例如把文件保存到共享位置，智能体会暂停，由人在独立通道上批准或拒绝。智能体无法自我批准。

- **每个会话一个工作者。** 第二条消息会等待，或进入会话信箱，而不会再起一个相互竞争的工作者。
- **流式与检查点。** 回复以分块流式到达；长任务与定时任务在启用后可从持久检查点恢复。
- **带外审批。** 受监督的工具调用会等待人工审批，审批走独立通道并使用独立令牌（`INTERNAL_APPROVAL_RESOLVE_TOKEN`）。执行中的智能体无法自我批准。
- **签名的智能体间委派（A2A）。** 每个委派令牌按轮签发，绑定用户、租户、来源智能体、会话与跳数深度，并用部署内的 `A2A_DELEGATION_SIGNING_KEY`（HMAC 共享密钥）签名。调用方自带的令牌会被剥离，用户凭据不会被复制给被调用方。委派可到达[兄弟智能体](#同一用户的智能体协作)与外部 A2A 智能体，且始终限于同一用户。
- **子智能体、定时任务与预算。** 父智能体可把一部分工作交给拥有独立工作区的子智能体；cron 任务跑在 Restate 上，重启不丢；每次运行都会在迭代、token 或成本上限处停下。

详见 [`docs/capabilities.zh-CN.md#异步-actor-模式`](./docs/capabilities.zh-CN.md#异步-actor-模式) 与 [`docs/acceptance.zh-CN.md#异步-actor`](./docs/acceptance.zh-CN.md#异步-actor)。

## E-mail Reloop：智能体邮箱渠道

**有了邮件 Reloop，人们可以通过邮件与智能体协作：给它发一封邮件，它在同一邮件线程中回复。** 可选的 `email-connector` 基于**自建 Reloop**，在一个已验证的发信域名上，为每个用户与智能体组合提供独立邮箱，即每个 `(tenant, user, agent)` 一个（**绑定模型 A**：每个租户同一时间最多绑定一个发件地址）。

- 入站邮件通过 **HMAC 签名的 Reloop webhook** 到达，并在该邮件线程中交给智能体。
- 出站回复经 FinHub delivery 从你们已验证的域名发出。
- 全部运行在你们自己的基础设施上。连接器默认关闭，停掉它也不会停掉网页对话。

**使用场景。** 一位习惯用邮箱的同事给自己的智能体发了一封提问邮件。智能体在该邮件线程中收到它，并从你们已验证的域名用邮件回复，同事无需打开网页对话。

部署、DNS 与验证见 [`docs/operations/email-channel.zh-CN.md`](./docs/operations/email-channel.zh-CN.md)。

## 自监控与受监督自愈

**FinHub 可以在你们的服务器上关注自身的健康状况，出问题时通知团队，并提出由人工批准的修复建议。** FinHub 支持在你们自己的服务器上自监控。监控栈是可选的：复用你们已有的 Prometheus，或随发布包部署 Prometheus、Alertmanager 与 Grafana。

- **指标与告警。** 复用你们的 Prometheus（路径 A），或部署 Prometheus、Alertmanager 与 Grafana（路径 B）。告警包括 `FinHubFinOpsAdapterProbeFailed` 与 `FinHubFinOpsCapabilityRegression`。见 [`docs/operations/monitoring.zh-CN.md`](./docs/operations/monitoring.zh-CN.md)。
- **诊断。** 发布包中的 `doctor.sh` 在每次启动与升级后检查整套服务。
- **事件路由。** Slack、飞书、SMTP 邮件、钉钉、企业微信或通用 JSON webhook。见 [`docs/operations/finops-notifications.zh-CN.md`](./docs/operations/finops-notifications.zh-CN.md)。
- **`finops-staff`。** 接收 Alertmanager webhook 并诊断，执行**经人工批准、在白名单内**的修复，例如 `log_rotate`、`fleet_restart` 与 `fleet_set_desired_replicas`。策略默认 `readonly`；自动执行与闭环保持关闭（`FINOPS_STAFF_AUTO_ACT_DISABLED=true`、`FINOPS_STAFF_CLOSED_LOOP_ENABLED=false`）。停掉它也不会停掉对话。见 [`docs/operations/finops-staff.zh-CN.md`](./docs/operations/finops-staff.zh-CN.md)。

**使用场景。** 夜里，某租户的智能体运行时不再响应健康检查。如果启用了监控，告警会被触发，并发送到团队选定的渠道，例如飞书或邮件。如果启用了 `finops-staff`，它会诊断告警，并从白名单中提出修复建议，例如重启该运行时。在人工批准之前不会执行任何修复；停掉 `finops-staff` 也不影响对话。

## 蜜标：诱饵凭据

**蜜标是作为诱饵放置的假凭据。智能体一旦取用，你就会知道。** 蜜标是可选的，随附时为关闭状态。FinSafe 把标准诱饵投放在智能体能触及的位置；一旦诱饵出现在模型即将读取的内容中，已接入的扫描器按租户模式响应。

**使用场景。** 智能体被要求查看一个工作区，过程中读取了 FinSafe 投放在那里的一个诱饵凭据。当这个诱饵出现在模型即将读取的内容中时，扫描器就会发现。在 `shadow` 模式下只记录这次触发，供团队事后查看；在 `alert` 模式下团队还会收到告警；在 `deny` 模式下，运行会在该扫描器中停止。无论哪种模式，你都能知道有智能体去了不该去的地方。

三种模式如下：

| 模式 | 结果 |
|------|------|
| `shadow` | 记录触发，运行继续。 |
| `alert` | 记录触发并发出告警。 |
| `deny` | 在该扫描器中停止运行；该会话之后的轮次可能被阻止。 |

蜜标随附时为**关闭**（`enabled: false`、`tenants: {}`），按部署与租户启用。先用 `shadow` 或 `alert`，复核误报后再用 `deny`。它是在 FinSafe 隔离之上的额外一层：不会阻止读取本身，也发现不了从未碰到诱饵的智能体。请按 [`docs/operations/honeytokens.zh-CN.md`](./docs/operations/honeytokens.zh-CN.md) 以及[设置](./skills/finhub-honeytokens-setup/SKILL.md)与[验证](./skills/finhub-honeytokens-verify/SKILL.md)技能操作。该指南同时注明发布前提：把 FinHub 签发的 bundle 交付到扫描器，需要等 FinHub 发布版本提供宿主机侧 bundle 命令。

## 更多企业级能力

- **默认即治理与安全。** 租户感知的身份，含平台、租户与审核员角色；任务授权与独立通道审批；并发、速率、token 与成本上限；急停；数据库拒绝修改、拒绝删除的一次写入对话记录；服务端运行时默认由 FinSafe 隔离；以及可选的[蜜标](#蜜标诱饵凭据)。
- **更安全的模型输入与记录。** 来自工具与网页的不可信内容在进入模型前被标记为不可信；工具输出与审计行中的密钥在存储前脱敏；语义与情景记忆限定在租户与用户之内；出站 HTTP 遵守域名白名单。见 [`docs/platform.zh-CN.md#可以讲给采购听的安全`](./docs/platform.zh-CN.md#可以讲给采购听的安全)。
- **你们的模型，你们的目录。** 模型目录存放在你们自己的数据库里，可混用提供方（包括自建模型），用户可按会话选择模型。见 [`docs/platform.zh-CN.md#团队为什么选它`](./docs/platform.zh-CN.md#团队为什么选它)。
- **OWASP 扫描的技能与 FinSkills Hub。** 每个技能安装前都会扫描，发现按 OWASP Agentic Skills Top 10 归类，之后是人工审核关口、隔离、版本差异与回滚。可接入私有扫描器而无需 fork；AGPL 扫描器默认不加载，除非你明确允许。见 [`docs/capabilities.zh-CN.md#技能模板与工具`](./docs/capabilities.zh-CN.md#技能模板与工具)。
- **丰富的交互轮次。** MCP-UI 卡片在线程内渲染；请求有歧义时，智能体会在同一轮提出最多八个选项的选择题；智能体写出的文件以下载卡片返回。见 [`docs/platform.zh-CN.md#用户`](./docs/platform.zh-CN.md#用户)。
- **多渠道触达。** 网页与 AG-UI、`/mobile/` 移动网页、收件箱与推送、飞书/Lark、钉钉、企业微信、Reloop 邮件，以及签名的 A2A。见 [`docs/platform.zh-CN.md#渠道`](./docs/platform.zh-CN.md#渠道)。
- **白标与自主部署。** 你们的品牌与人设包，Docker Compose 与 Helm，离线与物理隔离安装，以及 [`skills/`](./skills/) 中可直接使用的编码智能体部署技能。见 [`docs/platform.zh-CN.md#按你们的方式部署`](./docs/platform.zh-CN.md#按你们的方式部署)。

## 架构

<p align="center">
  <img src="./docs/assets/finhub-architecture.svg" alt="FinHub 架构：团队使用 FinHub 对话；治理与 Super Agent 工作层位于运行时适配器之上，适配器连接 FinClaw 以及 Hermes、Codex、DSH、pi-agent 插槽；FinSafe 与 FinGuard 守护执行与企业动作" width="100%">
</p>

团队通过网页、移动端、邮件与 IM 使用 FinHub 对话。FinHub 治理决定谁可以运行什么；Super Agent 工作层组织工作；运行时适配器把工作交给 FinClaw 或其他框架。服务端运行时在 **FinSafe** 单元内执行；接入 **FinGuard** 后，由它决定每一次企业系统写入。运维视角见 [`docs/capabilities.zh-CN.md#各层怎么摆`](./docs/capabilities.zh-CN.md#各层怎么摆)。

## 白标与品牌

<p align="center">
  <img src="./docs/assets/live-finhub-login.webp" alt="FinHub 白标登录页与人设卡片" width="88%">
</p>

FinHub 便于在本地定制。产品名、登录主文案、Logo 与人设包都属于你们，Docker 与 Kubernetes 均适用。种子放在本仓库（[`branding/`](./branding/)、[`persona-templates.json`](./persona-templates.json)）；日常修改在管理端完成。用 [`skills/finhub-brand/SKILL.md`](./skills/finhub-brand/SKILL.md) 校验品牌并生成静态登录预览；生成的预览位于 [`artifacts/brand-preview/`](./artifacts/brand-preview/)。指南：[`docs/customize.zh-CN.md`](./docs/customize.zh-CN.md) 与 [`docs/admin-and-whitelabel.zh-CN.md`](./docs/admin-and-whitelabel.zh-CN.md)。

---

## 延伸阅读

- 面向用户与管理员的产品导览：[`docs/platform.zh-CN.md`](./docs/platform.zh-CN.md)（另有 [English](./docs/platform.md)、[繁體中文](./docs/platform.zh-TW.md)）
- 运维功能目录与默认值：[`docs/capabilities.zh-CN.md`](./docs/capabilities.zh-CN.md)（另有 [English](./docs/capabilities.md)、[繁體中文](./docs/capabilities.zh-TW.md)）
- 白标部署验收表：[`docs/acceptance.zh-CN.md`](./docs/acceptance.zh-CN.md)（另有 [English](./docs/acceptance.md)、[繁體中文](./docs/acceptance.zh-TW.md)）
- 产品页：[finaios.ai 上的 FinHub](https://finaios.ai/zh-hans/products/finhub/)

**FinHub** 是对客户展示的产品名称。上游离线发布包中的镜像或 compose 名称仍可能使用 `chatkit`，这是预期行为。

## 快速开始

**编码智能体** — 从 [`AGENTS.md`](./AGENTS.md) 开始（技能顺序、tarball 依赖、密钥规则），然后加载 [`skills/finhub-deploy/SKILL.md`](./skills/finhub-deploy/SKILL.md)。供人阅读的部署流程：[`docs/agent-deploy-runbook.zh-CN.md`](./docs/agent-deploy-runbook.zh-CN.md)。

1. **前置条件** — Docker Engine + Compose v2；供应商提供的 manifest、bundle、架构与受信密钥，供 `./scripts/release/finhub-install-bundle.sh` 使用；`LLM_API_KEY`；`DEPLOYMENT_LICENSE_KEY`、`DEPLOYMENT_LICENSE_CIPHER` 在默认发布包中随包内置，否则由供应商提供。本仓库不生成这些值。
2. **克隆** — `git clone https://github.com/finogeeks/finhub-whitelabel`（或将本仓库用作 GitHub 模板）。
3. **定制** — 参阅 [`docs/customize.zh-CN.md`](./docs/customize.zh-CN.md)。
   - 产品文案 + 认证界面 → [`branding/platform-settings.json`](./branding/platform-settings.json)
   - Logo → [`branding/assets/`](./branding/assets/)
   - 人设入门包 → [`persona-templates.json`](./persona-templates.json)
   - 主机 / TLS → [`deploy/compose/`](./deploy/compose/) 或 [`deploy/helm/`](./deploy/helm/)
4. **校验与预览** — `./scripts/validate-artifacts.sh`（无需网络）；可选品牌预览见 [`skills/finhub-brand/SKILL.md`](./skills/finhub-brand/SKILL.md)。
5. **公开入口** — 在已解压的发布目录中（manifest、bundle、arch、trusted keys）：

   ```bash
   ./scripts/release/finhub-install-bundle.sh \
     --manifest <manifest> \
     --bundle <bundle> \
     --arch amd64 \
     --trusted-keys <trusted-keys>
   ```

   `--arch` 为 `amd64` 或 `arm64`。受信密钥来自供应商，不从 bundle 内部取出。
6. **启动** — 唯一启动命令是 `./scripts/fleet.sh up -d`，顺序为 `init-env.sh`、`gen-secrets.sh`、许可证检查与 `LLM_API_KEY`、`preflight-env.sh`、`load-images.sh`。智能体在 `DEPLOYMENT_LICENSE_KEY`、`DEPLOYMENT_LICENSE_CIPHER`、`LLM_API_KEY` 齐备前停下，然后从 `preflight-env.sh` 继续。见 [`skills/finhub-deploy/SKILL.md`](./skills/finhub-deploy/SKILL.md)。
7. **品牌** — `./scripts/doctor.sh` 干净之后：`./scripts/apply-whitelabel.sh "$WL_REPO"`（品牌挂载、人设同步、管理员引导、platform-settings PUT、Logo 上传）。
8. **验收** — [`skills/finhub-verify/SKILL.md`](./skills/finhub-verify/SKILL.md) 按 Pass / Fail / N/A 给 [`docs/acceptance.zh-CN.md`](./docs/acceptance.zh-CN.md) 的每一行核心打分。

首次安装细节：[`docs/operations/install.zh-CN.md`](./docs/operations/install.zh-CN.md)。环境变量：[`docs/operations/env-reference.zh-CN.md`](./docs/operations/env-reference.zh-CN.md)。升级、备份与拆除：[`docs/operations/day-2-ops.zh-CN.md`](./docs/operations/day-2-ops.zh-CN.md)。部署后检查：[`docs/smoke-checklist.zh-CN.md`](./docs/smoke-checklist.zh-CN.md)。

## 仓库结构

```
README.md
AGENTS.md                      # 编码智能体入口（技能顺序 + tarball 依赖）
branding/
  platform-settings.json       # Option B 认证 / 产品界面种子
  theme-tokens.json            # 仅设计来源 (_consumed_by_chatkit: false)
  assets/                      # 你们的标志、字标、favicon、OG
  README.md
persona-templates.json         # 人设入门包（固定 + 一次性替换）
deploy/
  compose/                     # 挂载、PERSONA_TEMPLATE_CONFIG_PATH、同步 profile
  helm/                        # values + ConfigMap 模板
  monitoring/                  # Prometheus / Alertmanager / Grafana 片段
  oauth-provider.env.example   # 仅按需启用的 OAuth
docs/
  assets/                      # README 动图、MP4、架构图与产品视觉
  platform.zh-CN.md            # 产品导览（en / zh-CN / zh-TW）
  acceptance.zh-CN.md          # 部署验收表（en / zh-CN / zh-TW）
  capabilities.zh-CN.md        # 运维功能目录（en / zh-CN / zh-TW）
  agent-deploy-runbook.zh-CN.md # 从零到运行（en / zh-CN / zh-TW）
  operations/
    install.zh-CN.md           # bundle → 许可证停顿 → fleet.sh up -d → apply-whitelabel
    env-reference.zh-CN.md     # 自动生成与人工提供的密钥
    email-channel.zh-CN.md     # 可选 Reloop 邮件渠道（默认关闭）
    monitoring.zh-CN.md        # 可选 Prometheus / Alertmanager / Grafana
    finops-staff.zh-CN.md      # 可选受监督自愈
    finops-notifications.zh-CN.md # 告警渠道
    day-2-ops.zh-CN.md         # 升级、备份、拆除
    honeytokens.zh-CN.md       # 可选蜜标 + 扫描器（默认关闭）
  persona-pack-pin.zh-CN.md
  admin-and-whitelabel.zh-CN.md # 管理端 Logo/文案、预置技能与种子的边界
  customize.zh-CN.md
  smoke-checklist.zh-CN.md
  brand-preview.md             # 部署后截图对比
skills/
  finhub-deploy/SKILL.md       # 本仓库的主要智能体入口
  finhub-verify/SKILL.md       # docs/acceptance.md 的核心行
  finhub-monitoring/SKILL.md   # 可选指标 + finops-staff 接线
  finhub-honeytokens-setup/SKILL.md
  finhub-honeytokens-verify/SKILL.md
  finhub-brand/SKILL.md        # 品牌校验 + 静态登录预览
scripts/
  validate-artifacts.sh        # 文件存在 + JSON + 品牌校验
  validate-branding.py
  preview-login.py
  capture-preview-screenshots.py
tests/                         # 品牌校验器的 pytest
artifacts/
  brand-preview/               # 生成的预览 HTML + PNG（生成后提交）
```

## 参考部署

已完成 FinHub 皮肤的线上实例：[finhub.finaios.ai](https://finhub.finaios.ai)（Finogeeks 参考示例 — 并非您 fork 的必选主机名）。产品页：[finaios.ai 上的 FinHub](https://finaios.ai/zh-hans/products/finhub/)。

## 管理端与本仓库

白标部署之后，管理端仍可改 Logo、文案，并使用**同步预置技能**。`apply-whitelabel.sh` 写入产品文案和 Logo，重复执行时保留管理端的修改，且从不改动技能目录。见 [`docs/admin-and-whitelabel.zh-CN.md`](./docs/admin-and-whitelabel.zh-CN.md)。

## Pack 同步（摘要）

人设 **replace** 使用**离线发布**镜像内的 `/app/bin/sync-platform-persona-templates` — 本仓库不重新实现该逻辑。`./scripts/doctor.sh` 干净之后，`./scripts/apply-whitelabel.sh "$WL_REPO"` 会固定 pack 并执行该同步。含义见 [`docs/persona-pack-pin.zh-CN.md`](./docs/persona-pack-pin.zh-CN.md)。

## 本仓库不包含

- 不在上游 `chatkit-web` 或 `chatkit-middleware` 镜像内的 FinHub 命名补丁
- 部署配置中无必需的 `finhub.finaios.ai` 主机默认值
- 无应用源代码 — 仅种子、挂载与部署覆盖层
- 无离线镜像与捆绑脚本（`finhub-install-bundle.sh`、`init-env.sh`、`gen-secrets.sh`、`preflight-env.sh`、`load-images.sh`、`fleet.sh`、`doctor.sh`、`apply-whitelabel.sh`）— 见供应商发布包与 [`AGENTS.md`](./AGENTS.md)

## Finogeeks 线上边缘服务

finai-os-site（[finaios.ai](https://finaios.ai/zh-hans/products/finhub/) 上的产品站）和 finaios-embed（[embed.finaios.ai](https://embed.finaios.ai/)）是由 Finogeeks 运营的线上边缘服务。它们不属于这份私有化下载。克隆本模板并运行离线发布包不会部署该站点或该嵌入 Worker。

## 支持路径

在此定制制品 → 在已解压的发布目录执行 `./scripts/release/finhub-install-bundle.sh` → [`docs/operations/install.zh-CN.md`](./docs/operations/install.zh-CN.md) 中的启动顺序 → `./scripts/apply-whitelabel.sh` → [`skills/finhub-verify`](./skills/finhub-verify/SKILL.md)。可选 finops-staff 默认关闭（[`docs/operations/finops-staff.zh-CN.md`](./docs/operations/finops-staff.zh-CN.md)）。除非明确要求，OAuth 保持关闭（[`deploy/oauth-provider.env.example`](./deploy/oauth-provider.env.example)）。
