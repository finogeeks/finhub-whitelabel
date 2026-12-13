[English](./honeytokens.md) | [简体中文](./honeytokens.zh-CN.md) | [繁體中文](./honeytokens.zh-TW.md)

# 蜜標（Honeytokens）：維運指南

蜜標是放在智慧代理不應觸及位置的短隨機誘餌值。若誘餌後來出現在模型即將讀取的內容中，掃描器可記錄、告警，或在 deny 模式下停止執行。蜜標不能阻止讀取本身，且對從未碰到誘餌的智慧代理無效。它是限制措施之上的附加層，不是完整隔離。

出廠預設及何謂「已開啟」，見[能力目錄 — Honeytoken](../capabilities.zh-TW.md#honeytoken)。在發佈版 `config/services.yaml`、掃描器與核驗達到該門檻前，請將蜜標視為**關閉**。

標有 **[GAP]** 的步驟在目前產品文件或程式碼中尚未提供；請勿自行變通。

## 1. 簡要說明

把蜜標「打開」是五件相互獨立的事，每一項可先開、下一項仍關：

1. **部署級準入**（部署負責人）：FinHub 部署向列出的租戶提供蜜標控制。
2. **租戶策略**（平台或租戶管理員）：租戶啟用並選擇模式。
3. **各掃描器上的 bundle**（部署負責人 / 掃描器維運）：每個目標掃描器從自身本機檔案載入該租戶的 bundle。
4. **誘餌部署**（標準誘餌由 FinSafe；外部系統僅由人工）：誘餌位於智慧代理可能觸及之處。
5. **證據**（任何核驗方）：記錄 enforcement 狀態，並透過受控觸發證明掃描器在監視。

管理主控台顯示 1 和 2，**不**完成 3 或 4；主控台「已啟用」**不是** 5 的證明。

## 2. 角色

| 角色 | 負責 | 不負責 |
|---|---|---|
| **部署負責人**（執行 FinHub 堆疊與掃描器） | 部署準入、設定各掃描器、將 bundle 放到各掃描器、執行核驗 | 手工散布標準誘餌 |
| **平台管理員或租戶管理員** | 在管理主控台啟用租戶、選模式與投放設定、輪替、按需簽發外部投放權杖、檢視告警 | 散布標準誘餌；向掃描器遞送 bundle |
| **租戶使用者** | 無需設定。deny 模式觸發阻斷後續輪次時可能看到通用安全策略提示 | 檢視權杖值或告警 |

## 3. 各層「開啟」的含義

| 層 | 關閉時 | 開啟時 | 證明已開啟 |
|---|---|---|---|
| 部署 | `features.honeytokens.enabled: false`，`tenants: {}`（出廠預設），無路由 | `enabled: true` **且** 在 `tenants` 下列出該租戶小寫 UUID | 對該租戶 `GET /admin/config/honeytokens` 非 404 |
| 租戶策略 | `enabled: false`，模式 `shadow`，epoch 0 | `enabled: true` 且選定模式 | 策略讀取為 `enabled: true` |
| 掃描器 | 未設定 bundle；掃描器保持原行為 | 已設定且已載入租戶 bundle | 掃描器本機載入證據（見 verify 技能檢查 4）；不是 HTTP 200 |
| 誘餌 | 未投放 | 標準誘餌由 FinSafe 投放；外部誘餌已放置並確認 | 投放方證據 / 確認記錄 |
| Enforcement | `disabled`、`not_connected`、`unknown`、`stale` | 本機檔案掃描器：載入證據（檢查 4）。存在 push 接收端時 `connected`（目前 epoch 已確認）為額外正面訊號 | `GET /admin/config/honeytokens/enforcement` 記錄狀態，外加受控觸發 |

Enforcement 狀態：`disabled`、`not_connected`、`unknown`、`stale`、`connected`。確認不是心跳，不是投放證明，也不能證明覆蓋所有副本或 harness。僅載入本機檔案的掃描器無法顯示為 `connected`；對該路徑以載入證據為準。

## 4. 依序步驟

### 步驟 1 — 部署負責人：前置條件

- 使用 identity-service 映像包含遷移 `20261212000000_tenant_honeytokens` 的 FinHub 發佈版。封裝的 identity-service 進入點在啟動時執行 `prisma-migrate-deploy.sh`，文件未要求單獨遷移指令；啟動後確認遷移已套用。
- identity-service 需要 `USER_SECRETS_KEK`（用於密封權杖值）。保護資料庫；金鑰輪替期間在全部使用中集合替換完成前保留舊金鑰。
- 使用非佔位 `INTERNAL_SERVICE_TOKEN`。不要交給瀏覽器或智慧代理。
- **發佈檢查：** 管理頁 `/admin/tenants/:tenantId/honeytokens` 在 `chatkit-web` main 上，但其文件仍寫「未合併或未發佈」，且 `chatkit-middleware` main 將 `tools/chatkit-web` 子模組固定在 `099fc0f7`（2026-12-11 15:52 UTC+8），不含該頁。確認您的發佈版實際包含該頁；否則以管理 API 為控制面。

### 步驟 2 — 部署負責人：部署準入

編輯 `config/services.yaml`：

```yaml
features:
  honeytokens:
    enabled: true
    tenants:
      "<tenant UUID>": {}               # 僅策略與外部簽發
      "<another tenant UUID>":
        standard_issuer: finhub         # 可選；勿再使用獨立標準簽發方
        consumer_id: "<scanner ID>"     # 可選；向該租戶執行環境 push
```

- 鍵必須是**已存在的小寫租戶 UUID**。租戶建立前不存在，首次複製範本時無法填寫。**[GAP：無「全部租戶」或萬用形式；新租戶不會自動納入。]**
- `enabled: true` 且 `tenants: {}` 仍不註冊任何路由。
- 無 `standard_issuer: finhub` 時，FinHub 僅持有策略並簽發外部投放權杖，不為該租戶簽發標準集。
- 除非租戶執行環境實作了 `PUT /admin/runtime/honeytokens`，否則勿設 `consumer_id`。在已測掃描器中未發現該接收端實作。
- identity-service 與 orchestrator 必須讀取**同一** `config/services.yaml`，然後重啟兩者。
  - **Compose [GAP / 注意]：** identity-service 將發佈樹 `./config` 掛載到 `/app/config`。`docker-compose.prod.yml` 中 orchestrator 無 `./config` 掛載，映像建置時烘焙 `config/`。在依賴準入檢查前確認 orchestrator 讀取的檔案（如 `SERVICE_DISCOVERY_CONFIG` / `CONFIG_PATH`）。
  - **Helm [GAP / 注意]：** 圖表 config bundle 預設 `enabled: false`，僅列出 identity-service，未列 orchestrator。確認各服務如何取得 `services.yaml`。
- **範本 [GAP]：** 白標 Compose/Helm 疊加層僅掛載品牌、資產與 persona pack，不掛載 `config/services.yaml`。僅編輯本範本儲存庫檔案不會改變該設定。

### 步驟 3 — 管理員：啟用租戶

1. 以平台管理員或該租戶管理員登入 `/admin/`。
2. 開啟租戶。若後端提供功能，出現 **Honeytokens** 入口；否則隱藏（非錯誤）。
3. 開啟 `/admin/tenants/:tenantId/honeytokens`，開啟租戶，模式選 **shadow**，保留預設投放設定並儲存。
4. 單獨檢視與啟用開關不同的 enforcement 狀態。剛啟用後期望 `unknown` 或 `not_connected`。Mac 主控台檢查在啟用租戶 A 後見 “Enforcement unknown”。本機檔案掃描器屬預期；載入證據比 `connected` 更重要。

模式：**shadow** 僅記錄；**alert** 記錄並顯示告警；均不停止執行。**deny** 應在已連線掃描器上停止目前執行，FinHub 可能阻斷該工作階段後續輪次。建議順序：shadow → alert → 經誤報評審後再 deny。

### 步驟 4 — 部署負責人：啟用各掃描器

每個掃描器未設定則為關閉：

| 掃描器 | 準入方式 | 說明 |
|---|---|---|
| FinSafe | 守護程式 YAML 旁可選 `daemon.honeytokens.json`（`--config /etc/finsafe/daemon.yaml` 時對應 `/etc/finsafe/daemon.honeytokens.json`） | 缺失、`enabled` 缺失或 `enabled: false` 保持原路徑。側車含 `mode`、`placements`、`tenants[]`（`tenant_id`、`bundle` 路徑）。`generate_epoch` 讓 FinSafe 本機簽發；勿用於已匯入 FinHub bundle 路徑。變更後重啟。 |
| FinClaw | `FINCLAW_HONEYTOKEN_BUNDLE` = 私有本機 JSON 路徑 | 未設定/空或 `FINCLAW_HONEYTOKEN_MODE=off` 則停用。bundle 內模式決定比對。單租戶才用 `FINCLAW_HONEYTOKEN_TENANT_ID`。 |
| Hermes adapter | 在 `plugins.enabled` 追加 `finsafe-honeytoken`，頂層 `honeytoken:` 設 `mode` 與 `bundle_file`；回收 broker | bundle 模式須與本機模式一致。相對 `bundle_file` 解析於私有 broker `HERMES_HOME` 下。 |
| DSH adapter | `DSH_HONEYTOKEN_BUNDLE` = 工作區外私有 JSON 絕對路徑 | 未設定、空或 `off` 則停用。 |

側車與 bundle 放在維運專用位置，勿放入工作區、上傳、日誌或訪客可讀目錄。勿將權杖值寫入環境變數、指令、日誌或報告。

### 步驟 5 — 部署負責人：將 bundle 放到各掃描器

FinHub 簽發的值僅當 bundle 寫入該掃描器本機 bundle 位置且被載入後才到達掃描器。輪替同樣依賴該路徑。

**已決定的維運路徑（指令尚未發佈）：**

1. 在 **FinHub identity-service 主機**上，執行您的 FinHub 發佈版將提供的**主機側 bundle 物化指令**（目前發佈版尚不可用）。該指令將目前租戶 bundle（與可選 push 將建構的同一 version-1 物件）寫入**新的維運專用檔案**，模式 `0600`；須拒絕覆寫既有路徑，且不得列印或記錄權杖值。
2. **私下**以**原子替換**將該檔案複製到各目標掃描器的本機 bundle 位置（見步驟 4）。
3. 確認各掃描器本機載入證據（verify 技能檢查 4）。
4. **每次 epoch 變更後重複：** 啟用、啟用狀態下的設定變更、輪替、外部簽發或退役、停用（停用後指令不得輸出已退役值；清除各掃描器本機 bundle 為獨立步驟）。

**在 identity-service 主機指令納入您的 FinHub 發佈版之前，無法完成本步驟。** 對需要 FinHub 簽發值的掃描器將步驟 5 記為**未完成**，且勿宣稱功能已生效。

**不支援 — 請勿變通：**

- 管理端 HTTP 下載 bundle。FinHub 密封儲存值；無明文 bundle 檔案或公開匯出。可重複下載會在瀏覽器回應中暴露全部使用中值。
- 讀資料庫、解密密封值、QA 測試 harness 或維運自寫匯出工具。
- 可選 push（`PUT /admin/runtime/honeytokens`）僅在租戶有 `consumer_id` **且** 執行環境實作接收端時可用；已測掃描器未實作。本機檔案遞送為設計的獨立路徑。

**備選（部分）：** 僅當該租戶以 FinSafe 而非 FinHub 為標準簽發方時，FinSafe 可用側車 `generate_epoch` 本機產生標準集。該路徑不攜帶 FinHub 外部誘餌或主控台輪替，其他掃描器仍需 bundle 的私下複製。勿讓 FinSafe 與 FinHub 對同一租戶獨立產生不同標準集。

### 步驟 6 — 誘餌投放

- **標準誘餌**（檔案、環境、主機名等類）：FinSafe 在功能啟用且準備執行工作階段時投放。維運與租戶勿手工散布。
- **外部誘餌**（平台無法寫入的客戶系統）：管理員在 Honeytokens 頁申請外部投放權杖，**僅一次**看到值，放置後確認。值不再顯示；遺失則退役並重新簽發。顯示一次不等於遞送到任何掃描器。
- 投放設定為策略標籤；記錄它不會寫檔案。

### 步驟 7 — 核驗

執行 [`skills/finhub-honeytokens-verify`](../../skills/finhub-honeytokens-verify/SKILL.md)。除非每個目標掃描器均有載入證據且記錄了受控觸發，否則勿稱功能「已生效」。

### 步驟 8 — 日常維運

- **輪替：** 產生新 epoch。掃描器在新 bundle 到達本機檔案並被載入前仍用舊 epoch。僅外部輪替需手工重新簽發與再投放。
- **停用：** 將租戶設為 `enabled: false`。退役 FinHub 值並停止新遞送，但無法遠端卸載單獨設定的掃描器；須分別處理其本機 bundle。
- 告警列出 token id、檢查點、工作階段與時間，從不含值。

## 5. 故障排查

| 現象 | 可能原因 |
|---|---|
| 租戶無 Honeytokens 入口 | 未部署準入、UUID 未列出、遷移缺失或發佈無主控台頁 |
| 有頁但 enforcement 為 `unknown` 或 `not_connected` | 本機檔案掃描器預期如此；確認載入證據（檢查 4），不單看 enforcement |
| 掃描器行為如前 | 掃描器未準入、bundle 缺失或 bundle 內 tenant id 與工作階段租戶不符 |
| shadow 觸發後告警為空 | shadow 事件不是維運告警 |
| 無法將 FinHub bundle 放到掃描器 | 主機側物化指令尚未納入發佈版；步驟 5 受阻 |

設定工作流：[`skills/finhub-honeytokens-setup`](../../skills/finhub-honeytokens-setup/SKILL.md).