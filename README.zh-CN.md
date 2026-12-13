[English](./README.md) | [简体中文](./README.zh-CN.md) | [繁體中文](./README.zh-TW.md)

# FinHub 白标客户模板

## FinHub 是什么

**企业智能体的管理中心。** FinHub 让 IT 团队决定谁能使用哪些智能体和工具，并为每次对话保留不可修改的记录。它运行在企业自己的服务器上，可使用我们的智能体引擎 FinClaw，也可使用你们自己的引擎。

了解更多：[finaios.ai 上的 FinHub 产品页](https://finaios.ai/zh-hans/products/finhub/)。面向使用者与决策者的产品导览（对话、管理端、技能、FinClaw、FinSafe、框架适配器，以及 Docker / Kubernetes）见 [`docs/platform.zh-CN.md`](./docs/platform.zh-CN.md)（另有 [English](./docs/platform.md)、[繁體中文](./docs/platform.zh-TW.md)）。对应的运维清单是 [`docs/capabilities.zh-CN.md`](./docs/capabilities.zh-CN.md)。白标部署验收表是 [`docs/acceptance.zh-CN.md`](./docs/acceptance.zh-CN.md)。

面向公开 fork 或克隆的模板，用于部署您自己的 **FinHub** 实例。在本仓库中定制品牌与人设包，然后将您的离线发布 tarball URL 与本目录树交给部署 **AI 代理**。

**FinHub** 是对客户展示的产品名称。上游离线发布包中的镜像或 compose 名称仍可能使用 `chatkit`，这是预期行为。

> **AI 代理：**从 [`AGENTS.md`](./AGENTS.md) 开始；安装与部署请参阅 [`skills/finhub-deploy/SKILL.md`](./skills/finhub-deploy/SKILL.md) 与 [`docs/agent-deploy-runbook.md`](./docs/agent-deploy-runbook.zh-CN.md)。

## 快速开始

1. **前置条件** — Docker Engine + Compose v2（或 Kubernetes + Helm）；来自供应商的离线 FinHub/chatkit 发布 tarball URL；堆栈就绪后用于平台设置种子的管理员凭据。
2. **克隆** — `git clone https://github.com/finogeeks/finhub-whitelabel`（或将本仓库用作 GitHub 模板）。
3. **定制** — 参阅 [`docs/customize.md`](./docs/customize.md)。
   - 产品文案 + 认证界面 → [`branding/platform-settings.json`](./branding/platform-settings.json)
   - Logo → [`branding/assets/`](./branding/assets/)
   - 人设入门包 → [`persona-templates.json`](./persona-templates.json)
   - 主机 / TLS → [`deploy/compose/`](./deploy/compose/) 或 [`deploy/helm/`](./deploy/helm/)
4. **校验** — `./scripts/validate-artifacts.sh`（无需网络）。
5. **运行时引导**（在发布包目录）— `init-env.sh` → `gen-secrets.sh` → 许可证与 `LLM_API_KEY` → `preflight-env.sh` → `fleet.sh up -d` → `doctor.sh`。见 [`docs/operations/install.zh-CN.md`](./docs/operations/install.zh-CN.md)。
6. **部署** — 向 **AI 代理** 提供发布 URL、本 fork 路径及凭据。加载 [`skills/finhub-deploy/SKILL.md`](./skills/finhub-deploy/SKILL.md) 并按 Phase 1 → Phase 2 执行（仅在需要时执行 Phase 1.5 OAuth 或 finops-staff）。
7. **冒烟** — [`docs/smoke-checklist.md`](./docs/smoke-checklist.zh-CN.md)。

## 仓库结构

```
README.md
branding/
  platform-settings.json       # Option B auth / product chrome seed
  theme-tokens.json            # design SoT only (_consumed_by_chatkit: false)
  assets/                      # your mark, wordmark, favicon, OG
  README.md
persona-templates.json         # starter pack (pin + one-shot replace)
deploy/
  compose/                     # mounts, PERSONA_TEMPLATE_CONFIG_PATH, sync profile
  helm/                        # values + ConfigMap stubs
  oauth-provider.env.example   # opt-in OAuth only
AGENTS.md
docs/
  platform.zh-CN.md            # 产品导览（en / zh-CN / zh-TW）
  acceptance.zh-CN.md          # 部署验收表（en / zh-CN / zh-TW）
  capabilities.zh-CN.md        # 运维功能目录（en / zh-CN / zh-TW）
  agent-deploy-runbook.zh-CN.md
  operations/                  # 安装、环境变量、finops、通知、日常运维、蜜标
  persona-pack-pin.md
  admin-and-whitelabel.md      # 管理端 Logo/文案、预置技能与种子的边界
  customize.md
  smoke-checklist.md
skills/
  finhub-deploy/SKILL.md       # primary agent entrypoint
  finhub-honeytokens-setup/SKILL.md
  finhub-honeytokens-verify/SKILL.md
scripts/
  validate-artifacts.sh        # Soft P0: presence + JSON parse
```

## 参考部署

已完成 FinHub 皮肤的线上实例：[finhub.finaios.ai](https://finhub.finaios.ai)（Finogeeks 参考示例 — 并非您 fork 的必选主机名）。产品页：[finaios.ai 上的 FinHub](https://finaios.ai/zh-hans/products/finhub/)。

## 管理端与本仓库

白标部署之后，管理端仍可改 Logo、文案，并使用**同步预置技能**。种子 PUT 只写入产品名和登录主文案，不会替换技能目录，也不会清掉已上传的 Logo。见 [`docs/admin-and-whitelabel.zh-CN.md`](./docs/admin-and-whitelabel.zh-CN.md)。

## Pack 同步（摘要）

人设 **replace** 使用**离线发布**镜像内的 `/app/bin/sync-platform-persona-templates` — 本仓库不重新实现该逻辑。将 `PERSONA_TEMPLATE_CONFIG_PATH` 固定为您挂载的 `persona-templates.json`，然后运行 [`docs/persona-pack-pin.md`](./docs/persona-pack-pin.md) 中记录的 compose profile 或 Helm Job。

## 本仓库不包含

- 不在 chatkit-web 或 chatkit-middleware 内的 FinHub 命名补丁
- 部署配置中无必需的 `finhub.finaios.ai` 主机默认值
- 无应用源代码 — 仅种子、挂载与部署覆盖层
- 无离线镜像与捆绑脚本（`init-env.sh`、`gen-secrets.sh`、`preflight-env.sh`、`fleet.sh`、`doctor.sh`）— 见供应商发布包与 [`AGENTS.md`](./AGENTS.md)

## 支持路径

在此定制制品 → 在发布包中完成环境引导（[`docs/operations/install.zh-CN.md`](./docs/operations/install.zh-CN.md)）→ **AI 代理** 运行 `skills/finhub-deploy` → 冒烟清单。可选 finops-staff 默认关闭（[`docs/operations/finops-staff.zh-CN.md`](./docs/operations/finops-staff.zh-CN.md)）。OAuth 与高级 embed RP 为可选（[`deploy/oauth-provider.env.example`](./deploy/oauth-provider.env.example)）。
