[English](./smoke-checklist.md) | [简体中文](./smoke-checklist.zh-CN.md) | [繁體中文](./smoke-checklist.zh-TW.md)

# 冒煙清單

`./scripts/doctor.sh` 乾淨且 `./scripts/apply-whitelabel.sh "$WL_REPO"` 完成之後的短清單。它不代替 [`skills/finhub-verify/SKILL.md`](../skills/finhub-verify/SKILL.md)。該技能為 [`docs/acceptance.zh-TW.md`](./acceptance.zh-TW.md) 打分。

## 基礎設施

- [ ] 正在執行的啟動指令是 `./scripts/fleet.sh up -d`，且 `./scripts/doctor.sh` 乾淨。
- [ ] 登入 / 應用 URL 可存取（您設定的主機，例如 `https://hub.example.com`）。

## 品牌（Option B）

- [ ] 啟動頁與登入頁顯示來自 `branding/platform-settings.json` 的**您的** `product_name` 和 `login_hero`（非上游預設產品字串）。
- [ ] 登入標是在**管理端 → 平台設定**上傳的檔案。僅有種子裡的 `logo_url` 不會生效。見 [`admin-and-whitelabel.zh-TW.md`](./admin-and-whitelabel.zh-TW.md)。
- [ ] `GET /platform/settings` 的 `product_name` 與 `login_hero` 與種子一致。瀏覽器標題跟著中文產品名。`auth_login` / `auth_register` 只用在本機預覽。

## Persona pack

- [ ] `PERSONA_TEMPLATE_CONFIG_PATH` 指向您掛載的 `persona-templates.json`。
- [ ] `./scripts/apply-whitelabel.sh` 已完成人設同步（`replace_platform`）。不要再單獨跑一次 compose 同步。
- [ ] 人設選擇器**僅**列出您 pack 中的範本（無完整預設目錄 clutter）。
- [ ] 預設角色與 JSON 中 `is_default: true` 的範本一致（例如 **General**）。

## 部署前驗證

- [ ] `./scripts/validate-artifacts.sh` 在 fork 上結束代碼為 0。

## 郵件渠道（僅當啟用 Reloop connector）

- [ ] `email-connector` 健康（埠 `26464` 上 `GET /internal/health` 或發佈包 doctor）。
- [ ] Admin → 渠道 → 郵件已儲存；`POST /internal/test-connection` 成功（服務權杖）。
- [ ] 狀態含 `transport_ready`、`domain_verified`（Webhook 就緒時含 `webhook_configured`）。
- [ ] API 冒煙：provision → bind → 入站郵件更新 `last_inbound_at`（見 [郵件渠道](./operations/email-channel.zh-TW.md)）。

## OAuth（僅當執行了 Phase 1.5）

- [ ] `config/features.yaml` 中 `operator.identity.oauth_provider_enabled: true`（或顯式 `.env` 覆寫 `OAUTH_PROVIDER_ENABLED=true`）且 issuer URL 與主機一致。
- [ ] OAuth authorize 端點不傳回 “provider disabled” 404。

## Honeytoken（僅當發佈套件設定納入了租戶）

出廠設定是 `enabled: false` 且 `tenants: {}`。租戶清單為空時不註冊路由。此時本節約過不勾。有人打開這條路徑時，只有掃描器真正載入了套件才算通過。見 [功能目錄](./capabilities.zh-TW.md#honeytoken)。

- [ ] 模式為 `shadow` 或 `alert`，除非誤報覆核之後已經接受 `deny`。
- [ ] 安裝過程把套件放到每個掃描器讀取的位置，且已有掃描器載入該套件。
- [ ] 一次受控觸發出現在該掃描器的紀錄裡。主控台的 `enabled` 標誌不能通過此項。
- [ ] **[GAP / 未來標準]** 新租戶自動納入，無須把每個租戶 id 貼進設定 — 依賴萬用 `all_tenants`（僅設計，未發佈）。在此之前須在 `config/services.yaml` 中列出各租戶 UUID。

## 冷路徑標準（產品）

新客戶或 **AI 代理** 應能在**不編輯 chatkit 原始碼**的情況下，憑已解壓的發佈套件、本儲存庫路徑，發佈套件的授權（隨套件內建），到達品牌化登入介面與修剪後的人設 pack（`LLM_API_KEY` 安裝時可選）。
