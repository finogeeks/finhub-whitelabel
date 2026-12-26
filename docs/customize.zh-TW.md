[English](./customize.md) | [简体中文](./customize.zh-CN.md) | [繁體中文](./customize.zh-TW.md)

# 自訂白標 FinHub

典型 v1 部署的**種子**改動在**本儲存庫**完成 — 無需 fork chatkit-web 或 chatkit-middleware。堆疊起來之後，日常的 Logo、文案和預置技能在 FinHub 管理端修改。邊界見 [`admin-and-whitelabel.zh-TW.md`](./admin-and-whitelabel.zh-TW.md)。

客製分三層。**L0** 是供應商發佈套件（映像、compose/Helm、含隨套件授權的 `.env.example`）。**L1** 是本儲存庫，用 Git 管理，透過 `./scripts/apply-whitelabel.sh "$WL_REPO"` 套用；每次升級或儲存庫改動後重新執行。**L2** 是維運在管理端做的修改；重新套用 L1 會保留這些修改。詳見[三層客製](./admin-and-whitelabel.zh-TW.md#三層客製)。

## 1. 產品名稱與登入主文案

編輯 [`branding/platform-settings.json`](../branding/platform-settings.json)：

- `product_name`、`login_hero`（必填），以及 `auth_login`、`auth_register`、`family_line`、`auth_show_marquee`（存在時）— 由套用指令寫入。重複執行時，只有沒人在**管理端 → 平台設定**改過的欄位才會再次寫入；要讓 Git 為準，加 `--force-platform-settings`。
- `document_titles`、`logo_url` — 只用於本儲存庫驗證和靜態預覽，不傳送。瀏覽器標題跟著中文產品名走。`logo_url` 裡的檔名決定上傳 `branding/assets/` 裡的哪張圖。

編輯後執行 `./scripts/validate-artifacts.sh`。

## 2. Logo 與靜態品牌

替換 [`branding/assets/`](../branding/assets/) 下的檔案，供本機預覽（方標、字標、favicon、OG）。

執行中的登入標是透過管理端 Logo 介面上傳的檔案（`/platform-uploads/...`）。套用指令在首次安裝時上傳，圖檔變了會再上傳；維運在管理端換過 Logo 時則不動。僅掛載 `branding/assets/` 不會寫入 `logo_url`。

預設人設包裡的 `avatar_url` 是 `/static/branding/acme-mark.svg`。Compose 覆寫層把 `branding/assets/` 掛到 `api-gateway` 的 `/usr/share/nginx/html/static/branding`，nginx 從這個目錄提供該 URL。請求後的 content-type 必須是 `image/*`。

## 3. 人設入門包

編輯 [`persona-templates.json`](../persona-templates.json)：

- 一次性修剪請保持 `"sync_mode": "replace_platform"`
- 恰好一個範本設定 `"is_default": true`
- 使用 `template_format`：`soul_identity`，含 `soul_template` 與 `identity_template`
- `avatar_url` 可為空或指向您託管的頭像

固定與同步步驟見 [`persona-pack-pin.md`](./persona-pack-pin.md)。

## 4. 主機、TLS 與 ingress

- **Compose** — 在發佈 `.env` 與反向代理中設定公開 URL；種子化 platform settings 時使用 `ADMIN_BASE`（見 `deploy/compose/README.md`）。
- **Helm** — 在 `deploy/helm/values-whitelabel.yaml` 中覆寫 `ingress.hosts`（預設範例：`hub.example.com`）。

除非那就是您的真實生產主機，否則不要在 fork 中將廠商參考主機名稱硬編碼為**必需**預設值。

## 5. 主題權杖（選用）

[`branding/theme-tokens.json`](../branding/theme-tokens.json) 是團隊用的**設計 SoT**（`_consumed_by_chatkit: false`）。在上游平台主題支援出現之前，這些鍵可能不會被套用。

## 6. OAuth（選用）

僅在需要將 Identity 作為 OAuth 提供方用於 embed 或第三方 RP 時：

- 在 `config/features.yaml` 中將 `operator.identity.oauth_provider_enabled` 設為 `true`（或在 `.env` 中顯式覆寫 `OAUTH_PROVIDER_ENABLED=true`），並依 [`deploy/oauth-provider.env.example`](../deploy/oauth-provider.env.example) 設定 `OAUTH_ISSUER` / `OAUTH_LOGIN_URL`
- 遵循 [`skills/finhub-deploy/SKILL.md`](../skills/finhub-deploy/SKILL.md) 中的 **Phase 1.5**

預設 FinHub 白標路徑**不**需要 OAuth。

## 7. 功能開關與 Durable 執行（Compose 預設）

自 FinHub 離線發佈版 **`<MIN_FEATURES_YAML_RELEASE>`** 起（`1.1.36` / `1.1.37` 等更早版本不含 `config/features.yaml`，仍讀取 `.env` / Helm `servicesEnv`），共享執行時 rollout 與 operator 開關統一由 **`config/features.yaml`** 管理（優先順序：顯式非空 env 覆寫 > `config/dev.yaml`（僅本機開發）> `config/features.yaml` > 舊版單服務 YAML 回退 > 程式碼預設值；YAML 中 `"off"`、`"on"`、`"yes"`、`"no"` 列舉字串必須加雙引號）。`features.honeytokens` 與 `features.auth_fabric` 保留在 `config/services.yaml`。

- 白標參考 `config/features.yaml`（參考範本，`apply-whitelabel.sh` 不會直接複製該檔案）：[`deploy/features.yaml.example`](../deploy/features.yaml.example)
- Compose profile 與應急 `.env` 覆寫參考：[`deploy/durable-execution.env.example`](../deploy/durable-execution.env.example)
- Helm 路徑：保持 `configBundle.enabled: false`，透過 `servicesEnv.<service>.<FLAG>` 覆寫單一開關（見 [`deploy/helm/README.zh-TW.md`](../deploy/helm/README.zh-TW.md)）
- `apply-whitelabel.sh` 會將 `durable-execution`（與 `readonly` 模式的 `finops-staff`）合併入 `FLEET_COMPOSE_PROFILES`，在 `${DEPLOY_ROOT}/config/features.yaml` 的 `rollout.durable_execution:` 下方寫入 `# whitelabel-defaults-applied: durable_execution` 並將無行內註解的 `managed_admission: false` / `dp_chat_start: false` 翻為 `true`（除非 `.env` 顯式關閉 `=0`/`false`/`no`/`off`），並在未設定時寫入 `AI_INFRA_RS_DURABILITY_D1=1` — 不在 `.env` 中鎖定預設開關。白標站點上 `dp_chat_start: true` 仍對 ag-ui-server、durable-execution 與 identity-service 生效；orchestrator 會忽略 `config/features.yaml` 與共用 `.env` 中的該開關。已啟用 Host MCP 與輪次上下文綁定；本版本中 orchestrator 對話輪次路由提示預設維持關閉。在 YAML 中關閉時請保留 `# whitelabel-defaults-applied: durable_execution` 標記列以防重跑時被重新打開（從舊版升級的既有白標站點亦須從 `.env` 刪除 `DURABLE_EXECUTION_MANAGED_ADMISSION=1` / `DURABLE_EXECUTION_DP_CHAT_START=1` 或改為 `0`，因為 `.env` 優先順序更高）。執行 `apply-whitelabel.sh` 後請執行 `./scripts/fleet.sh up -d --force-recreate` 並重建租戶 claw 以使 `AI_INFRA_RS_DURABILITY_D1` 生效（單獨修改 `config/features.yaml` 中某個開關後，請執行 `./scripts/fleet.sh up -d --force-recreate` 或列出所有讀取該開關的服務）
- 說明：[Durable 執行](./capabilities.zh-TW.md#durable-執行)

Phase 1 範圍內本儲存庫**不包含** Helm durable-execution 工作負載。

## 8. 宣告啟用的能力

在 [`deploy/enabled-capabilities.json`](../deploy/enabled-capabilities.json) 列出本部署開啟的 「選用」和「看本版」驗收 ID，例如 `{"version": 1, "enabled": ["MR-03"]}`。ID 取自 [`acceptance.zh-TW.md`](./acceptance.zh-TW.md)；每項怎麼開啟見 [`capabilities.zh-TW.md`](./capabilities.zh-TW.md)。這個檔案本身不會開啟任何功能。`apply-whitelabel.sh` 會列出它，發佈套件的 `./scripts/finhub-verify.sh` 會要求每個宣告的列都達到 Pass；未宣告的列維持 N/A。

## 9. 部署

向您的 **AI 代理** 提供：

- 另一份離線發佈 tarball URL（預設位址在 [`tarball.md`](./tarball.md)）
- 本 fork 路徑
- 用於 platform-settings PUT 的管理員憑證

載入 [`skills/finhub-deploy/SKILL.md`](../skills/finhub-deploy/SKILL.md)。

## 選用的後續工作

- `data/` 下的知識 / 資源種子（不在 v1 範本中）
- 從 `theme-tokens.json` 完整消費 CSS 主題
- 更多人設角色 — 保持 slug 唯一，變更後重新執行同步
