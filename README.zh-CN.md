[English](./README.md) | [简体中文](./README.zh-CN.md) | [繁體中文](./README.zh-TW.md)

# FinHub 白标客户模板

## FinHub 是什么

**企业智能体的管理中心。** FinHub 让 IT 团队决定谁能使用哪些智能体和工具，并为每次对话保留不可修改的记录。它运行在企业自己的服务器上，可使用我们的智能体引擎 FinClaw，也可使用你们自己的引擎。

了解更多：[finaios.ai 上的 FinHub 产品页](https://finaios.ai/zh-hans/products/finhub/)。面向使用者与决策者的产品导览（对话、管理端、技能、FinClaw、FinSafe、框架适配器，以及 Docker / Kubernetes）见 [`docs/platform.zh-CN.md`](./docs/platform.zh-CN.md)（另有 [English](./docs/platform.md)、[繁體中文](./docs/platform.zh-TW.md)）。对应的运维清单是 [`docs/capabilities.zh-CN.md`](./docs/capabilities.zh-CN.md)。白标部署验收表是 [`docs/acceptance.zh-CN.md`](./docs/acceptance.zh-CN.md)。

面向公开 fork 或克隆的模板，用于部署您自己的 **FinHub** 实例。在本仓库中定制品牌与人设包，然后将您的离线发布 tarball URL 与本目录树交给部署 **AI 代理**。

**FinHub** 是对客户展示的产品名称。上游离线发布包中的镜像或 compose 名称仍可能使用 `chatkit`，这是预期行为。

> **AI 代理：**从 [`AGENTS.md`](./AGENTS.md) 开始；安装与部署请参阅 [`skills/finhub-deploy/SKILL.md`](./skills/finhub-deploy/SKILL.md) 与 [`docs/agent-deploy-runbook.md`](./docs/agent-deploy-runbook.zh-CN.md)。

## 快速开始

1. **前置条件** — Docker Engine + Compose v2；供应商提供的 manifest、bundle、架构与受信密钥，供 `./scripts/release/finhub-install-bundle.sh` 使用；供应商 `DEPLOYMENT_LICENSE_KEY`、`DEPLOYMENT_LICENSE_CIPHER` 与 `LLM_API_KEY`。本仓库不生成这些值。
2. **克隆** — `git clone https://github.com/finogeeks/finhub-whitelabel`（或将本仓库用作 GitHub 模板）。
3. **定制** — 参阅 [`docs/customize.md`](./docs/customize.md)。
   - 产品文案 + 认证界面 → [`branding/platform-settings.json`](./branding/platform-settings.json)
   - Logo → [`branding/assets/`](./branding/assets/)
   - 人设入门包 → [`persona-templates.json`](./persona-templates.json)
   - 主机 / TLS → [`deploy/compose/`](./deploy/compose/) 或 [`deploy/helm/`](./deploy/helm/)
4. **校验** — `./scripts/validate-artifacts.sh`（无需网络）。
5. **公开入口** — 在已解压的发布目录中（manifest、bundle、arch、trusted keys）：

   ```bash
   ./scripts/release/finhub-install-bundle.sh \
     --manifest <manifest> \
     --bundle <bundle> \
     --arch amd64 \
     --trusted-keys <trusted-keys>
   ```

   `--arch` 为 `amd64` 或 `arm64`。受信密钥来自供应商，不从 bundle 内部取出。
6. **启动** — 唯一启动命令是 `./scripts/fleet.sh up -d`，顺序为 `init-env.sh`、`gen-secrets.sh`、供应商许可证与 `LLM_API_KEY`、`preflight-env.sh`、`load-images.sh`。代理在 `DEPLOYMENT_LICENSE_KEY`、`DEPLOYMENT_LICENSE_CIPHER`、`LLM_API_KEY` 齐备前停下，然后从 `preflight-env.sh` 继续。见 [`skills/finhub-deploy/SKILL.md`](./skills/finhub-deploy/SKILL.md)。
7. **品牌** — `./scripts/doctor.sh` 干净之后：`./scripts/apply-whitelabel.sh "$WL_REPO"`（品牌挂载、人设同步、管理员引导、platform-settings PUT、Logo 上传）。
8. **验收** — [`skills/finhub-verify/SKILL.md`](./skills/finhub-verify/SKILL.md) 按 Pass / Fail / N/A 给 [`docs/acceptance.zh-CN.md`](./docs/acceptance.zh-CN.md) 的每一行核心打分。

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
  finhub-deploy/SKILL.md       # primary agent entrypoint (this repo)
  finhub-verify/SKILL.md       # Core rows in docs/acceptance.md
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

人设 **replace** 使用**离线发布**镜像内的 `/app/bin/sync-platform-persona-templates` — 本仓库不重新实现该逻辑。`./scripts/doctor.sh` 干净之后，`./scripts/apply-whitelabel.sh "$WL_REPO"` 会固定 pack 并执行该同步。含义见 [`docs/persona-pack-pin.zh-CN.md`](./docs/persona-pack-pin.zh-CN.md)。

## 本仓库不包含

- 不在 chatkit-web 或 chatkit-middleware 内的 FinHub 命名补丁
- 部署配置中无必需的 `finhub.finaios.ai` 主机默认值
- 无应用源代码 — 仅种子、挂载与部署覆盖层
- 无离线镜像与捆绑脚本（`finhub-install-bundle.sh`、`init-env.sh`、`gen-secrets.sh`、`preflight-env.sh`、`load-images.sh`、`fleet.sh`、`doctor.sh`、`apply-whitelabel.sh`）— 见供应商发布包与 [`AGENTS.md`](./AGENTS.md)

## 托管边缘

finai-os-site（[finaios.ai](https://finaios.ai/zh-hans/products/finhub/) 上的产品站）和 finaios-embed（[embed.finaios.ai](https://embed.finaios.ai/)）是 Finogeeks 托管的边缘。它们不属于这份私有化下载。克隆本模板并运行离线发布包不会部署该站点或该嵌入 Worker。

## 支持路径

在此定制制品 → 在已解压的发布目录执行 `./scripts/release/finhub-install-bundle.sh` → [`docs/operations/install.zh-CN.md`](./docs/operations/install.zh-CN.md) 中的启动顺序 → `./scripts/apply-whitelabel.sh` → [`skills/finhub-verify`](./skills/finhub-verify/SKILL.md)。可选 finops-staff 默认关闭（[`docs/operations/finops-staff.zh-CN.md`](./docs/operations/finops-staff.zh-CN.md)）。除非明确要求，OAuth 保持关闭（[`deploy/oauth-provider.env.example`](./deploy/oauth-provider.env.example)）。
