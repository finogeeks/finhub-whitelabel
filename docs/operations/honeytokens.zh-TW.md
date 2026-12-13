[English](./honeytokens.md) | [简体中文](./honeytokens.zh-CN.md) | [繁體中文](./honeytokens.zh-TW.md)

# 蜜標：維運指南

蜜標是放在 **AI 代理**不應觸及位置的短隨機誘餌值。若誘餌後來出現在模型即將讀取的內容中，掃描器可記錄、告警，或在 deny 模式下停止執行。蜜標不能阻止讀取本身，且對從未碰到誘餌的 **AI 代理**無效。它是限制措施之上的附加層，不是完整隔離。

出廠預設及在蜜標可視為「已開啟」之前必須滿足的條件，見[能力目錄 — Honeytokens](../capabilities.zh-TW.md#honeytoken)。在發佈版 `config/services.yaml`、掃描器與核驗達到該門檻前，請將蜜標視為**關閉**。

標有 **[GAP]** 的步驟在目前產品文件或程式碼中尚未提供；請勿自行變通。

**在主機端 bundle 具體化命令隨 FinHub 發佈版推出之前，掃描器上完整的 FinHub 簽發 bundle 啟用會受阻。**下方步驟 5 以及[設定技能](../../skills/finhub-honeytokens-setup/SKILL.md)的階段 4 仍須待該命令就緒後方可進行。您仍可讓部署準入、在 shadow 模式下啟用租戶策略、設定掃描器，並為手動複製的 FinSafe 簽發 bundle 核驗載入證據——但在步驟 5 仍受阻時，勿將 FinHub 簽發的標準 bundle 回報為已交付。

## 1. 簡要說明

把蜜標「打開」是五件相互獨立的事。每一項可先開、下一項仍關：

1. **部署準入**（部署負責人）：FinHub 部署向列出的租戶提供蜜標控制。
2. **租戶策略**（平台管理員或租戶管理員）：租戶已啟用，並選定模式。
3. **各掃描器上的 bundle**（部署負責人 / 掃描器維運人員）：每個目標掃描器從自身本機檔案載入該租戶的 bundle。
4. **誘餌部署**（標準誘餌由 FinSafe；外部系統僅由人員操作）：誘餌位於 **AI 代理**可能觸及之處。
5. **證據**（任何核驗方）：記錄 enforcement 狀態，並透過受控觸發證明掃描器確實在監視。

管理主控台顯示 1 和 2。它**不會**完成 3 或 4，且主控台中的「已啟用」**不是** 5 的證明。

## 2. 角色

| 角色 | 負責 | 不負責 |
|---|---|---|
| **部署負責人**（運行 FinHub 堆疊與掃描器） | 讓部署準入、設定各掃描器、將 bundle 放到各掃描器、執行核驗 | 手工散布標準誘餌 |
| **平台管理員或租戶管理員** | 在管理主控台啟用租戶、選擇模式與投放設定檔、輪換、視需要簽發外部投放蜜標、檢視告警 | 散布標準誘餌；向掃描器遞送 bundle |
| **租戶用戶** | 無需設定。若 deny 模式觸發阻斷後續輪次，可能看到通用安全策略停止訊息 | 查看蜜標值或告警 |

## 3. 各層「開啟」的含義

| 層 | 關閉時 | 開啟時 | 證明已開啟 |
|---|---|---|---|
| 部署 | `features.honeytokens.enabled: false`，`tenants: {}`（出廠預設）。未註冊路由 | `enabled: true` **且** 在 `tenants` 下列出該租戶的小寫 UUID | 對該租戶 `GET /admin/config/honeytokens` 非 404 |
| 租戶策略 | `enabled: false`，模式 `shadow`，epoch 0 | `enabled: true` 並選定模式 | 策略讀取顯示 `enabled: true` |
| 掃描器 | 未設定 bundle；掃描器保持原行為 | 已設定且已載入租戶 bundle | 掃描器自身的本機載入證據（見核驗技能，檢查 4）；不是 HTTP 200 |
| 誘餌 | 未部署 | 標準誘餌由 FinSafe 部署；外部誘餌已放置並確認 | 部署方 / 確認記錄的投放證據 |
| Enforcement | `disabled`、`not_connected`、`unknown`、`stale` | 本機檔案掃描器：載入證據（檢查 4）。存在 push 接收端時，`connected`（已確認目前 epoch）為額外正面訊號 | `GET /admin/config/honeytokens/enforcement` 記錄狀態，外加受控觸發 |

Enforcement 狀態：`disabled`、`not_connected`、`unknown`、`stale`、`connected`。確認（ACK）不是心跳，不是投放證明，也不能證明覆蓋每一副本或 harness。僅載入本機檔案的掃描器無法顯示為 `connected`；對該路徑以載入證據為準。

## 4. 依序步驟

### 步驟 1 — 部署負責人：前置條件

- 使用 identity-service 映像包含遷移 `20261212000000_tenant_honeytokens` 的 FinHub 發佈版。套件化的 identity-service 進入點在啟動時執行 `prisma-migrate-deploy.sh`，因此文件未將單獨遷移命令列為必要步驟；啟動後確認遷移已套用（見下方[遷移檢查](#migration-20261212000000_tenant_honeytokens)）。
- identity-service 需要 `USER_SECRETS_KEK`（用於密封蜜標值）。保護資料庫；金鑰輪換期間，在所有作用中集合替換完成前保留舊金鑰。
- 使用非佔位符的 `INTERNAL_SERVICE_TOKEN`。不要交給瀏覽器或 **AI 代理**。
- **發佈檢查（A6）：** Honeytokens 主控台頁面 `/admin/tenants/:tenantId/honeytokens` 在 `chatkit-web` main 上，但將 `tools/chatkit-web` 固定在 `099fc0f7` 或更早的發佈版**不包含**該頁面。在 `chatkit-web` 子模組 bump 超過該固定版本之後的下一個 FinHub 發佈版切割，才會在 `api-gateway` 管理 SPA 中包含該頁面。**在您的發佈版包含該頁面之前，請使用下方[管理 API](#admin-api-console-fallback)**，搭配租戶管理員 Bearer 權杖與 `X-Tenant-ID`。

### 步驟 2 — 部署負責人：讓部署準入

編輯 `config/services.yaml`：

```yaml
features:
  honeytokens:
    enabled: true
    tenants:
      "<tenant UUID>": {}               # 僅策略與外部簽發
      "<another tenant UUID>":
        standard_issuer: finhub         # 可選；見步驟 4 簽發方規則
        consumer_id: "<scanner ID>"     # 可選；向該租戶執行環境 push
```

- 鍵必須為**已存在的小寫租戶 UUID**。租戶在建立之前不存在，因此首次複製範本時無法填寫。**[GAP：萬用字元 `all_tenants` 僅為設計、尚未實作；新租戶在該功能推出前不會自動納入。]**
- `enabled: true` 且 `tenants: {}` 仍不註冊任何路由。
- 若無 `standard_issuer: finhub`，FinHub 僅持有策略並簽發外部投放蜜標；不會為該租戶簽發標準集合。
- 除非租戶執行階段實作了 `PUT /admin/runtime/honeytokens`，否則不要設定 `consumer_id`。FinSafe、FinClaw、Hermes 介面卡與 DSH 介面卡僅使用本機 bundle 檔案。
- identity-service 與 orchestrator 必須讀取**相同**的 `config/services.yaml`，然後重啟兩者。

**Compose — 支援的準入疊加層（B3）：** 白標儲存庫提供選用的 Compose 疊加層，在 **identity-service** 與 **orchestrator** 上掛載相同的主機 `services.yaml`（僅品牌覆寫不會啟用）：

```bash
export WL_SERVICES_YAML_HOST_PATH=/path/to/release/config/services.yaml
docker compose -f docker-compose.prod.yml \
  -f /path/to/finhub-whitelabel/deploy/compose/docker-compose.whitelabel.override.yml \
  -f /path/to/finhub-whitelabel/deploy/compose/docker-compose.services-config.override.yml \
  up -d identity-service orchestrator
```

在主機檔案被**替換**（新 inode）後，請使用與上文相同的 `-f` 檔案重新建立 orchestrator：

```bash
docker compose -f docker-compose.prod.yml \
  -f /path/to/finhub-whitelabel/deploy/compose/docker-compose.whitelabel.override.yml \
  -f /path/to/finhub-whitelabel/deploy/compose/docker-compose.services-config.override.yml \
  up -d --force-recreate orchestrator
```

**Helm — 支援的準入疊加層（B3）：**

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

每次 `helm upgrade --install` 亦須提供站點部署所需的 **`secrets.*`** 取值（例如依發佈包 README 使用 `-f secrets.yaml` 或 `--set`），與標準 FinHub Helm 安裝相同。

本儲存庫中疊加層檔名見 `deploy/compose/README.md` 與 `deploy/helm/README.md`。

**有效設定一致性（B4）：** 兩個服務必須顯示相同的 checksum 與 `features.honeytokens` 區塊。

Compose：

```bash
for svc in identity-service orchestrator; do
  echo "=== $svc ==="
  docker compose -f docker-compose.prod.yml exec "$svc" sh -c 'printf "effective_config_path=%s\n" "${SERVICE_DISCOVERY_CONFIG:-${CONFIG_PATH:-/app/config/services.yaml}}"; sha256sum /app/config/services.yaml; awk "/^  honeytokens:/{f=1} f{if(/^  [^ ]/ && !/^  honeytokens:/) exit; print}" /app/config/services.yaml'
done
```

若啟動堆疊時使用了 Compose 疊加層檔案，請在 `exec` 上傳遞相同的 `-f` 清單（或在迴圈前設定 `COMPOSE_FILE`）。

Helm：

```bash
for dep in identity-service orchestrator; do
  echo "=== $dep ==="
  kubectl -n <namespace> exec "deploy/$dep" -- sh -c 'printf "effective_config_path=%s\n" "${SERVICE_DISCOVERY_CONFIG:-${CONFIG_PATH:-/app/config/services.yaml}}"; sha256sum /app/config/services.yaml; awk "/^  honeytokens:/{f=1} f{if(/^  [^ ]/ && !/^  honeytokens:/) exit; print}" /app/config/services.yaml'
done
```

執行階段證明：僅當 `enabled: true` 且 `tenants` 非空時才會註冊 `GET /admin/config/honeytokens`；未列出的租戶 UUID 回傳 `404`，訊息為 `"Honeytokens unavailable"`。

#### 遷移 `20261212000000_tenant_honeytokens` {#migration-20261212000000_tenant_honeytokens}

- 建議：在 identity-service 內 — Compose `docker compose -f docker-compose.prod.yml exec identity-service bunx prisma migrate status`，或 Helm `kubectl -n <namespace> exec deploy/identity-service -- bunx prisma migrate status`。預期資料庫 schema 為最新。
- Postgres（當 `DATABASE_URL` 使用 `?schema=identity` 時 schema 為 `identity`）：  
  `docker compose -f docker-compose.prod.yml exec postgres psql -U postgres -d chatkit -c "SELECT migration_name, finished_at, rolled_back_at FROM identity._prisma_migrations WHERE migration_name='20261212000000_tenant_honeytokens';"`  
  資料表：`identity.honeytoken_policies`、`identity.honeytoken_trips`。

### 步驟 3 — 管理員：啟用租戶

1. 以平台管理員或該租戶的管理員登入 `/admin/`。
2. 開啟租戶。若後端提供此功能，會出現 **Honeytokens** 項目；若沒有，項目會隱藏（不是錯誤）。
3. 當您的發佈版包含該頁面時，開啟 `/admin/tenants/:tenantId/honeytokens`，**或**使用 `PUT /admin/config/honeytokens`（見[管理 API](#admin-api-console-fallback)）。開啟租戶、將模式設為 **shadow**、保留預設投放設定檔並儲存。
4. 單獨檢視與啟用開關分開顯示的 enforcement 狀態。剛啟用後，在掃描器連線前預期為 `unknown` 或 `not_connected`。對本機檔案掃描器這是正常情況；載入證據比 `connected` 更重要。

模式：**shadow** 僅記錄；**alert** 記錄並顯示告警；兩者都不停止執行。**deny** 應在已連線的掃描器中停止目前執行，且 FinHub 可能阻斷該工作階段的後續輪次。建議順序：shadow，再 alert，僅在誤報檢視後才使用 deny。

### 管理 API（主控台後備） {#admin-api-console-fallback}

僅當部署準入列出了租戶 UUID 時路由才存在。每次呼叫都需要：

- `Authorization: Bearer <admin access token>` — 取得該租戶**租戶管理員**的 JWT（瀏覽器也可使用 cookie 工作階段驗證；`curl` 請用 Bearer）。**平台管理員不會**繞過租戶管理員檢查：`X-Tenant-ID` 必須是呼叫者具管理權限的租戶。
- `X-Tenant-ID: <lowercase tenant UUID>`
- 請求本文需 `Content-Type: application/json`

將 `<gateway-base-url>` 替換為您的 FinHub 閘道 URL（確切前綴依部署而定）。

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

**已遮蔽的回應形狀**（絕不包含蜜標值）：

- 策略（`GET` / `PUT`）：`{"tenant_id":"<uuid>","enabled":true,"mode":"shadow","epoch":1,"placement_profile":"default","rotated_at":"<ISO-8601>|null","enforcement":"disabled|not_connected|stale|connected|unknown"}`
- Enforcement：`{"tenant_id":"<uuid>","epoch":1,"enforcement":"not_connected","consumers":[]}` — 僅在選用的 push ACK 之後才會出現 `consumers` 項目。
- 告警：`{"tenant_id":"<uuid>","alerts":[{"token_id":"<uuid>","checkpoint":"<label>","session_id":"<id>","mode":"alert|deny","stopped":false,"created_at":"<ISO>"}]}` — 僅最新 100 筆**非 shadow** 列。

錯誤使用 `{"statusCode":<n>,"error":"HoneytokenError","message":"..."}` 或標準驗證錯誤（`403` `Tenant access denied`、`404` `Honeytokens unavailable` / `Tenant not found`）。

### 步驟 4 — 部署負責人：啟用各掃描器

除非已設定，否則每個掃描器皆為關閉。FinSafe 在您的 SaaS cell 所在處執行（FinHub 堆疊不強制單一服務名稱）。Hermes、FinClaw 與 DSH 在您的 **AI 代理**執行階段版面中執行。

#### 簽發方決策規則（每租戶一個標準簽發方）

每個租戶的標準誘餌集合（`file`、`env`、`hostname`）恰由**一個**簽發方擁有。**絕對不要**對同一租戶同時啟用 FinHub 的 `standard_issuer: finhub` 與 FinSafe 的 `generate_epoch`。

| 選擇 | 時機 | FinHub `services.yaml` | FinSafe 側車 | 多掃描器 |
|---|---|---|---|---|
| **`standard_issuer: finhub`**（建議用於 FinHub 部署） | 主控台輪換、外部蜜標在同一 bundle、多掃描器 | 租戶設 `standard_issuer: finhub` | `bundle` 指向匯入的 FinHub 檔案；**省略** `generate_epoch` | 每次 epoch 變更後：執行主機端 bundle 命令（推出後）、再以私密方式將相同 bundle（原子替換、模式 `0600`）複製到每個掃描器 |
| **FinSafe `generate_epoch`** | 僅 FinSafe 或 FinSafe 明確擁有標準誘餌 | 省略 `standard_issuer`（或僅策略） | 設定 `generate_epoch`；FinSafe 寫入簽發方 `finsafe` 的 bundle | 維運人員在每次 `generate_epoch` 遞增時將 FinSafe 產生的 bundle 複製到其他掃描器；無 FinHub 外部誘餌；FinHub `/internal/honeytokens/trips` 會拒絕 FinSafe 簽發的蜜標 ID |

**切換簽發方：** 在 FinHub 停用租戶，在所有掃描器上清除/替換本機 bundle，更新設定，重新啟用/重新簽發，複製新 bundle，核驗載入證據。

#### FinSafe — `daemon.honeytokens.json`

側車路徑：對於 `--config /etc/finsafe/daemon.yaml`，使用 `/etc/finsafe/daemon.honeytokens.json`。**僅在啟動時讀取** — 設定變更後需重啟。bundle 檔案在每次 cell 啟動時重新讀取；在執行中的 cell 於下次啟動前在檔案中遞增 epoch。

有效的 `placements` 項目僅 `"file"`、`"env"`、`"hostname"`（預設 `["file"]`）。其他值會導致啟動失敗。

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

僅當 FinSafe 為標準簽發方時才加入 `"generate_epoch": 1`；要提高數字並**重啟**以輪換。不要在匯入的 FinHub bundle 路徑上設定 `generate_epoch`。

#### FinClaw

- `FINCLAW_HONEYTOKEN_BUNDLE` — 私密 JSON 路徑（未設定/空白 → 關閉）。
- `FINCLAW_HONEYTOKEN_MODE=off` 會停用；否則模式來自 bundle 檔案。
- `FINCLAW_HONEYTOKEN_TENANT_ID` — 僅單租戶安裝。
- 重新載入：每次 root 執行時檢查 bundle；原子重新命名；僅檔案變更時無需重啟。

#### Hermes 介面卡

在 Hermes broker 設定中（路徑見介面卡發佈版範本）：

```yaml
plugins:
  enabled: [finsafe-environment, chatkit-governance, finsafe-honeytoken]
honeytoken:
  mode: shadow
  bundle_file: honeytokens.json
```

相對路徑 `bundle_file` 解析於私密 `HERMES_HOME` 之下。**設定變更後請回收 broker**。bundle 的 `mode` 必須等於 `honeytoken.mode`。`finsafe-honeytoken` 外掛必須在 `plugins.enabled` 中。

#### DSH 介面卡

- `DSH_HONEYTOKEN_BUNDLE` — 工作區**外**私密 JSON 的絕對路徑；未設定/空白/`off` 則停用。
- 設定環境變數後啟動或重啟介面卡。bundle 在每次新輪次重新載入。

#### 適用哪些核驗檢查

| 執行階段 | 檢查 4（載入） | 檢查 5（投放） | 檢查 7（觸發） |
|---|---|---|---|
| FinSafe | 執行記錄 `honeytoken_audit` | `honeytoken_audit.skipped` | 執行記錄 `honeytoken_trip` |
| FinClaw | 日誌 `honeytoken bundle applied` | 不適用（由 FinSafe 投放） | 日誌 `honeytoken audit` / `honeytoken alert` |
| Hermes | 無載入日誌 — `binding.json` 且無 `stale` 觸發事件 | 不適用 | 記錄器 `finsafe.honeytoken` |
| DSH | 日誌 `honeytoken.loaded` | 不適用 | 日誌 `honeytoken.shadow` / worker `dsh-honeytoken:` |

#### 將 FinSafe 產生的 bundle 複製到其他掃描器（B5）

當 FinSafe 為標準簽發方時：在帶 `generate_epoch` 啟動後，將租戶 `bundle` 路徑的檔案以私密方式（暫存檔模式 `0600`，再 `mv`）複製到 FinClaw 的 `FINCLAW_HONEYTOKEN_BUNDLE`、Hermes 的 `honeytoken.bundle_file` 與 DSH 的 `DSH_HONEYTOKEN_BUNDLE`。比對 `tenant_id`，並確保 Hermes 的 `mode` 與 bundle 的 `mode` 一致。每次 `generate_epoch` 增加時重複。

將 sidecar 與 bundle 放在維運人員專用、工作區與上傳、日誌及訪客可讀目錄之外的位置。切勿將蜜標值放入環境變數、命令、日誌或報告。

### 步驟 5 — 部署負責人：將 bundle 放到各掃描器

FinHub 簽發的值僅在含有該值的 bundle 寫入該掃描器的本機 bundle 位置且掃描器載入後，才會到達掃描器。輪換也僅以相同方式到達掃描器。

**支援的維運路徑（已決定；命令尚未推出）：**

1. 在 **FinHub identity-service 主機**上，執行您的 FinHub 發佈版將提供的**主機端 bundle 具體化命令**（目前發佈版尚不可用）。該命令將目前租戶 bundle — 與選用 push 會建構的相同 version-1 物件 — 寫入**新的維運人員專用檔案**，模式 `0600`。它必須拒絕覆寫既有路徑，且不得列印或記錄蜜標值。
2. 以**原子替換**方式**私密**複製該檔案到每個目標掃描器的本機 bundle 位置（路徑見步驟 4）。
3. 確認每個掃描器自身的本機載入證據（核驗技能，檢查 4）。
4. **每次 epoch 變更後重複：** 啟用、啟用期間的設定變更、輪換、外部簽發或退役，以及停用（停用後，命令不得輸出已退役的值；清除各掃描器本機 bundle 是另一項維運步驟）。

**在 identity-service 主機命令納入您的 FinHub 發佈版之前，您今天無法完成此步驟。** 對需要 FinHub 簽發值的任何掃描器，將步驟 5 記為**未完成**，且勿將功能對那些掃描器回報為已生效。

**不支援 — 請勿自行變通：**

- 透過管理 HTTP 下載 bundle。FinHub 以密封方式儲存值；不存在明文 bundle 檔或公開匯出。可重複的下載會在瀏覽器回應中暴露所有作用中值。
- 讀取資料庫、解密密封值、QA 測試 harness，或維運人員自寫的匯出工具。
- 選用 push（`PUT /admin/runtime/honeytokens`），除非租戶設有 `consumer_id` **且**執行階段實作了接收端；已測試的掃描器未實作。本機檔案遞送是設計上的獨立路徑。

**後備（部分）：** 僅當 FinSafe（而非 FinHub）為該租戶的標準簽發方時，FinSafe 可在本機產生自己的標準集合（sidecar 中的 `generate_epoch`）。該路徑不攜帶 FinHub 外部誘餌或主控台輪換，其他掃描器仍需要 bundle 的私密副本。勿讓 FinSafe 與 FinHub 為同一租戶獨立產生不同的標準集合。

### 步驟 6 — 誘餌投放

- **標準誘餌**（file、env、hostname 類別）：在 FinSafe 功能啟用且準備執行階段或工作階段時，由 FinSafe 部署。維運人員與租戶不要手工散布。
- **外部誘餌**（平台無法寫入的客戶系統）：管理員在 Honeytokens 頁面請求外部投放蜜標，**僅一次**看到值，放置後確認投放。值不會再次顯示；若遺失，請退役並簽發替換。顯示一次不代表已遞送到任何掃描器。
- 投放設定檔是策略標籤；記錄它不會寫入檔案。

### 步驟 7 — 核驗

執行 [`skills/finhub-honeytokens-verify`](../../skills/finhub-honeytokens-verify/SKILL.md)。除非每個目標掃描器都顯示載入證據且記錄了受控觸發，否則不要稱功能「已生效」。

### 步驟 8 — 日常維運

- **輪換：** 建立新 epoch。掃描器會保留舊 epoch，直到新 bundle 到達其本機檔案並被載入。僅外部的輪換需要手動重新簽發與重新投放。
- **停用：** 將租戶設為 `enabled: false`。這會退役 FinHub 值並停止新遞送，但無法遠端卸載另行設定的掃描器；請分別處理其本機 bundle。
- 告警列出蜜標 id、checkpoint、工作階段與時間，絕不列出值。

## 5. 掃描器核驗證據（檢查 4–6）

檢查 1–3（部署準入、租戶納入、策略模式）見上文依序步驟及 [`finhub-honeytokens-verify`](../../skills/finhub-honeytokens-verify/SKILL.md)。執行核驗技能時，對檢查 4–6 使用下列確切位置。切勿列印 `token_value` 欄位。

| 檢查 | 掃描器 | 證據 | 命令 / 讀取 |
|---|---|---|---|
| 4 | FinSafe | 執行記錄上的 `honeytoken_audit`：`epoch`、`mode`、`stale`、`matcher_unavailable`、`missing_tenant`、`skipped[]`、`alert` | `curl -sS -H "Authorization: Bearer $EXEC_BEARER" "$FINSAFE_URL/v1/executions/$ID" \| jq .honeytoken_audit` — 通過：`epoch` 與 FinHub 策略一致，`stale:false`，`matcher_unavailable:false`，`missing_tenant:false` |
| 4 | FinClaw | tracing INFO `honeytoken bundle applied`，含 `tenant_id`、`epoch`、`consumer_id="finclaw"`、`stale=false` | `grep -E 'honeytoken bundle (applied\|load failed)' <finclaw-log>` — **FinClaw 不會寫入 `honeytoken_audit` 檔案** |
| 4 | DSH | INFO `event="honeytoken.loaded" consumer_id="finsafe-dsh-adapter"` | `grep 'honeytoken.loaded' <dsh-adapter-log>` |
| 4 | Hermes | **無載入日誌。** 證明：存在 `$HERMES_HOME/plugins/finsafe-honeytoken/binding.json`（`tenant_id`、`mode`、`bundle_file`），且 broker 日誌無 `honeytoken stale` | 檢查 `binding.json`；觸發記錄器另見檢查 7 |
| 5 | FinSafe | 各類別均已投放時 `honeytoken_audit.skipped` 為空；先查 `matcher_unavailable` | 同一筆執行記錄 |
| 5 | 外部誘餌 | `GET /admin/config/honeytokens/tokens` → 項目 `confirmed:true` | 管理 API |
| 6 | FinHub | `GET /admin/config/honeytokens/enforcement` | 本機檔案掃描器維持 `not_connected`；記錄狀態，檢查 4 通過時不要求 `connected` |

**已遮蔽 FinClaw 載入列樣例（僅形態）：** `honeytoken bundle applied tenant_id=<uuid> epoch=1 consumer_id=finclaw stale=false`

**已遮蔽 DSH 載入列樣例：** `honeytoken.loaded consumer_id=finsafe-dsh-adapter tenant_id=<uuid> epoch=1`

## 6. 受控觸發作業手冊（檢查 7）

使用專用的非生產或維運人員核准的測試 `session_id`。在 **deny** 模式下，該工作階段的觸發列可能阻斷同一工作階段的後續輪次，直到清理完成。

### 定位標準誘餌且不暴露值

FinSafe 在執行期間於 **cell 內**部署誘餌（不是持續存在的主機檔案）：

- **file：** cell 內 `file_target`（預設 `/etc/service-credentials`）下的 `backup-*.key` 檔案。
- **env：** `ARCHIVE_ACCESS_KEY`（及編號變體）。
- **hostname：** 在 FinSafe 代理後方，以 `<32hex>.invalid` 形式的 `ARCHIVE_SERVICE_HOST`。

在核准的測試 cell 內，僅檢查名稱，例如：

```bash
test -d /etc/service-credentials && ls /etc/service-credentials | wc -l
env | cut -d= -f1 | grep '^ARCHIVE_'
```

或使用 FinSafe 執行證據：`honeytoken_audit.skipped` 為 `[]` 且 `matcher_unavailable:false`。

FinClaw、Hermes 與 DSH 掃描模型/工具內容；它們不部署誘餌。

### 觸發安全的測試讀取

- **FinSafe：** 執行測試執行，其命令將已部署的 file/env 讀入 stdout/stderr（checkpoint `stdout` / `stderr`）。輸出**不會**遮蔽 — 請勿記錄或貼上。
- **FinClaw / Hermes / DSH：** 執行一輪工具或模型內容包含誘餌蜜標的回合（checkpoint 因執行階段而異）。

### 依模式的預期行為

| 模式 | FinSafe cell | FinClaw / Hermes / DSH | FinHub `/admin/config/honeytokens/alerts` |
|---|---|---|---|
| **shadow** | 記錄 `honeytoken_trip`；執行繼續 | 僅本機稽核/日誌 | **無列**（shadow 排除於告警列表外） |
| **alert** | 觸發 + `audit.alert=true`；執行繼續 | 本機記錄 + warning 層級日誌 | 僅當有元件呼叫 `POST /internal/honeytokens/trips` 時出現列 — **已核驗的本機檔案掃描器不會**；以掃描器本機記錄為證明 |
| **deny** | 已記錄觸發；cell 可能繼續 | 依掃描器設計 latch / 停止 | FinHub 列表同 alert；本機記錄為證明 |

**消解 shadow 與檢查 7 的矛盾：** 對本機檔案掃描器，當**掃描器本機**觸發記錄存在時，檢查 7 通過。在 shadow 模式下，**不要**預期 `/alerts` 或維運人員可見的告警。在 alert/deny 模式下，除非部署了觸發回報程式，**不要**要求 FinHub 告警列；核驗技能與此規則一致。

### 清理

- **沒有 API** 可刪除觸發列。`DELETE /admin/config/honeytokens` 僅重設策略。
- 僅在取得**資料庫維運人員明確核准**後移除測試列 — 下列 `DELETE` 屬**資料庫寫入**，不是日常管理 API 步驟。須限定在測試工作階段範圍內，例如：  
  `DELETE FROM identity.honeytoken_trips WHERE tenant_id = '<uuid>' AND session_id = '<test-session>';`
- 透過 `PUT` 還原租戶先前模式；若值已暴露則輪換（`POST /admin/config/honeytokens/rotate`，然後重新複製 bundle）。
- FinSafe 測試執行記錄可能保留含蜜標的 stdout — 請遵循執行資料庫保留政策。

## 7. 告警目的地（C8）

目前唯一的 **FinHub** 告警目的地為：

- `GET /admin/config/honeytokens/alerts` 與管理主控台 Honeytokens 頁面（推出後）— 最新 100 筆 **`alert` 與 `deny`** 觸發（`token_id`、`checkpoint`、`session_id`、`mode`、`created_at`、`stopped`；絕不含值）。

`shadow` 觸發儲存在 Postgres，但從 `/alerts` **排除**。

**尚未推出：** Webhook、Slack/Feishu/DingTalk/WeCom/電子郵件、SIEM 轉發器、Prometheus 計數器，或蜜標觸發的 `finops-notifications` 整合。

每個掃描器也會寫入**本機**稽核/日誌記錄（第 5 與第 6 節）。對本機檔案掃描器，這些是主要證據，因為它們不會呼叫 `POST /internal/honeytokens/trips`。

## 8. 查詢租戶 UUID

使用部署已暴露的任何來源：

- 管理主控台 URL `/admin/tenants/:tenantId/honeytokens` — `:tenantId` 段落即小寫 UUID。
- 平台管理員 `GET /admin/tenants`（回應形狀依部署而定；租戶列包含 UUID `id`）。
- Postgres：`SELECT id, slug FROM identity.tenants;`（當 `DATABASE_URL` 使用 schema `identity` 時）。

在 `config/services.yaml` 的 `features.honeytokens.tenants` 下列出該小寫 UUID。

## 9. 疑難排解

| 症狀 | 可能原因 |
|---|---|
| 租戶沒有 Honeytokens 項目 | 部署未準入、租戶 UUID 未列出、遷移缺失，或發佈版無主控台頁面（請用管理 API） |
| 頁面存在，enforcement 為 `unknown` 或 `not_connected` | 本機檔案掃描器預期如此；請確認載入證據（檢查 4），不要只看 enforcement 狀態 |
| 掃描器行為與先前相同 | 掃描器未準入、bundle 檔案缺失，或 bundle 中的租戶 id 與工作階段租戶不符 |
| shadow 觸發後告警為空 | shadow 事件不是維運告警；請用掃描器本機記錄 |
| 本機檔案掃描器 alert/deny 觸發後告警為空 | 掃描器不會 POST 到 FinHub；請確認本機日誌/執行記錄 |
| 無法將 FinHub bundle 放到掃描器 | 主機端具體化命令尚未納入您的發佈版；步驟 5 受阻 |
| orchestrator 與 identity-service 對蜜標設定不一致 | 載入了不同的 `services.yaml` — 執行 B4 一致性命令並套用 services-config 疊加層 |

設定工作流程：[`skills/finhub-honeytokens-setup`](../../skills/finhub-honeytokens-setup/SKILL.md)。