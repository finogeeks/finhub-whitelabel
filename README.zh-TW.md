[English](./README.md) | [简体中文](./README.zh-CN.md) | [繁體中文](./README.zh-TW.md)

# FinHub 白標客戶範本

## FinHub 是什麼

**企業 AI 代理的管理中心。** FinHub 讓 IT 團隊決定誰能使用哪些 AI 代理和工具，並為每次對話保留不可修改的紀錄。它運行在企業自己的伺服器上，可使用我們的 AI 代理引擎 FinClaw，也可使用你們自己的引擎。

了解更多：[finaios.ai 上的 FinHub 產品頁](https://finaios.ai/zh-hant/products/finhub/)。面向使用者與決策者的產品導覽（對話、管理端、技能、FinClaw、FinSafe、框架適配器，以及 Docker / Kubernetes）見 [`docs/platform.zh-TW.md`](./docs/platform.zh-TW.md)（另有 [English](./docs/platform.md)、[简体中文](./docs/platform.zh-CN.md)）。對應的維運清單是 [`docs/capabilities.zh-TW.md`](./docs/capabilities.zh-TW.md)。白標部署驗收表是 [`docs/acceptance.zh-TW.md`](./docs/acceptance.zh-TW.md)。

面向公開 fork 或克隆的範本，用於部署您自己的 **FinHub** 執行個體。在本儲存庫中自訂品牌與人設包，然後將您的離線發佈 tarball URL 與本目錄樹交給部署 **AI 代理**。

**FinHub** 是對客戶展示的產品名稱。上游離線發佈套件中的映像或 compose 名稱仍可能使用 `chatkit`，這是預期行為。

> **AI 代理：**從 [`AGENTS.md`](./AGENTS.md) 開始；安裝與部署請參閱 [`skills/finhub-deploy/SKILL.md`](./skills/finhub-deploy/SKILL.md) 與 [`docs/agent-deploy-runbook.md`](./docs/agent-deploy-runbook.zh-TW.md)。

## 快速開始

1. **前置條件** — Docker Engine + Compose v2；供應商提供的 manifest、bundle、架構與受信金鑰，供 `./scripts/release/finhub-install-bundle.sh` 使用；供應商 `DEPLOYMENT_LICENSE_KEY`、`DEPLOYMENT_LICENSE_CIPHER` 與 `LLM_API_KEY`。本儲存庫不產生這些值。
2. **克隆** — `git clone https://github.com/finogeeks/finhub-whitelabel`（或將本儲存庫用作 GitHub 範本）。
3. **自訂** — 參閱 [`docs/customize.md`](./docs/customize.md)。
   - 產品文案 + 認證介面 → [`branding/platform-settings.json`](./branding/platform-settings.json)
   - Logo → [`branding/assets/`](./branding/assets/)
   - 人設入門包 → [`persona-templates.json`](./persona-templates.json)
   - 主機 / TLS → [`deploy/compose/`](./deploy/compose/) 或 [`deploy/helm/`](./deploy/helm/)
4. **驗證** — `./scripts/validate-artifacts.sh`（無需網路）。
5. **公開入口** — 在已解壓的發佈目錄中（manifest、bundle、arch、trusted keys）：

   ```bash
   ./scripts/release/finhub-install-bundle.sh \
     --manifest <manifest> \
     --bundle <bundle> \
     --arch amd64 \
     --trusted-keys <trusted-keys>
   ```

   `--arch` 為 `amd64` 或 `arm64`。受信金鑰來自供應商，不從 bundle 內部取出。
6. **啟動** — 唯一啟動指令是 `./scripts/fleet.sh up -d`，順序為 `init-env.sh`、`gen-secrets.sh`、供應商授權與 `LLM_API_KEY`、`preflight-env.sh`、`load-images.sh`。代理在 `DEPLOYMENT_LICENSE_KEY`、`DEPLOYMENT_LICENSE_CIPHER`、`LLM_API_KEY` 齊備前停下，然後從 `preflight-env.sh` 繼續。見 [`skills/finhub-deploy/SKILL.md`](./skills/finhub-deploy/SKILL.md)。
7. **品牌** — `./scripts/doctor.sh` 乾淨之後：`./scripts/apply-whitelabel.sh "$WL_REPO"`（品牌掛載、人設同步、管理員引導、platform-settings PUT、Logo 上傳）。
8. **驗收** — [`skills/finhub-verify/SKILL.md`](./skills/finhub-verify/SKILL.md) 按 Pass / Fail / N/A 給 [`docs/acceptance.zh-TW.md`](./docs/acceptance.zh-TW.md) 的每一列核心打分。

## 儲存庫結構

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
  platform.zh-TW.md            # 產品導覽（en / zh-CN / zh-TW）
  acceptance.zh-TW.md          # 部署驗收表（en / zh-CN / zh-TW）
  capabilities.zh-TW.md        # 維運功能目錄（en / zh-CN / zh-TW）
  agent-deploy-runbook.zh-TW.md
  operations/                  # 安裝、環境變數、finops、通知、日常維運、蜜標
  persona-pack-pin.md
  admin-and-whitelabel.md      # 管理端 Logo/文案、預置技能與種子的邊界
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

## 參考部署

已完成 FinHub 外觀的線上執行個體：[finhub.finaios.ai](https://finhub.finaios.ai)（Finogeeks 參考範例 — 並非您 fork 的必選主機名）。產品頁：[finaios.ai 上的 FinHub](https://finaios.ai/zh-hant/products/finhub/)。

## 管理端與本儲存庫

白標部署之後，管理端仍可改 Logo、文案，並使用**同步預置技能**。種子 PUT 只寫入產品名和登入主文案，不會替換技能目錄，也不會清掉已上傳的 Logo。見 [`docs/admin-and-whitelabel.zh-TW.md`](./docs/admin-and-whitelabel.zh-TW.md)。

## Pack 同步（摘要）

人設 **replace** 使用**離線發佈**映像內的 `/app/bin/sync-platform-persona-templates` — 本儲存庫不重新實作該邏輯。`./scripts/doctor.sh` 乾淨之後，`./scripts/apply-whitelabel.sh "$WL_REPO"` 會固定 pack 並執行該同步。含義見 [`docs/persona-pack-pin.zh-TW.md`](./docs/persona-pack-pin.zh-TW.md)。

## 本儲存庫不包含

- 不在 chatkit-web 或 chatkit-middleware 內的 FinHub 命名修補
- 部署設定中無必需的 `finhub.finaios.ai` 主機預設值
- 無應用程式原始碼 — 僅種子、掛載與部署覆寫層
- 無離線映像與捆綁腳本（`finhub-install-bundle.sh`、`init-env.sh`、`gen-secrets.sh`、`preflight-env.sh`、`load-images.sh`、`fleet.sh`、`doctor.sh`、`apply-whitelabel.sh`）— 見供應商發佈套件與 [`AGENTS.md`](./AGENTS.md)

## 託管邊緣

finai-os-site（[finaios.ai](https://finaios.ai/zh-hant/products/finhub/) 上的產品站）和 finaios-embed（[embed.finaios.ai](https://embed.finaios.ai/)）是 Finogeeks 託管的邊緣。它們不屬於這份地端下載。克隆本範本並執行離線發佈套件不會部署該站點或該嵌入 Worker。

## 支援路徑

在此自訂製品 → 在已解壓的發佈目錄執行 `./scripts/release/finhub-install-bundle.sh` → [`docs/operations/install.zh-TW.md`](./docs/operations/install.zh-TW.md) 中的啟動順序 → `./scripts/apply-whitelabel.sh` → [`skills/finhub-verify`](./skills/finhub-verify/SKILL.md)。選用 finops-staff 預設關閉（[`docs/operations/finops-staff.zh-TW.md`](./docs/operations/finops-staff.zh-TW.md)）。除非明確要求，OAuth 保持關閉（[`deploy/oauth-provider.env.example`](./deploy/oauth-provider.env.example)）。
