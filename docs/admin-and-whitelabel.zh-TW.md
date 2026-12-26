[English](./admin-and-whitelabel.md) | [简体中文](./admin-and-whitelabel.zh-CN.md) | [繁體中文](./admin-and-whitelabel.zh-TW.md)

# 管理端與白標儲存庫的邊界

FinHub 管理端已經可以改 Logo、文案，並拉取預置技能。本儲存庫不取代這些頁面。它種子**人設範本**、**產品文案**和 **Logo**。文案和 Logo 與管理端寫的是同一條設定，所以 `apply-whitelabel.sh` 每次執行都會判斷這兩項歸哪一方。

對照實作：identity-service `GET/PUT /admin/config/platform-settings`、`POST /admin/config/platform-settings/logo`，skill-service `POST /admin/skills/sync-preset`。

## 三層客製

| 層 | 內容在哪 | 誰來改 | 重新套用或升級後是否保留 |
| --- | --- | --- | --- |
| **L0 — 發佈套件** | 離線發佈套件：映像、compose/Helm、`.env.example`（含隨套件授權）、`config/features.yaml`（自 `<MIN_FEATURES_YAML_RELEASE>`+ 起）、`config/services.yaml` | 供應商 | 由下一個發佈套件取代。`.env` 裡的金鑰會保留；未改動的舊版預設開關列由 `upgrade-env.sh` 遷移（絕不清理 `DURABLE_EXECUTION_*`、`FINCLAW_GUEST_FLAT_WORKSPACE` 與 `PLATFORM_POOL_ISOLATION_READY`）；隨套件授權隨新發佈套件刷新。`upgrade-offline-release.sh` 會對 `config/features.yaml` 做三方合併（未改動的預設值採納新版本預設；客戶修改與 `# whitelabel-defaults-applied: durable_execution` 標記一併保留；再次執行升級時保留升級後的修改）。若無法讀取 `config/.features.yaml.shipped`，合併會輸出 `WARN_BASELINE_UNREADABLE`，且不會採納新預設值。升級會註解掉不是 `mixed` 的 `AUTH_MODE` 列以及 `AGENT_MODE=emulated`，並匹配 `export` 與列首空白形式，因為這些列原先無效；`doctor.sh` 會重複這兩條警告。`AUTH_MODE=local` 也會被註解掉，站點維持 `mixed`，與 `main` 相同。若站點確實使用 OIDC，請在升級後取消 `AUTH_MODE=oidc` 的註解；若確實使用 emulated agent，請取消 `AGENT_MODE=emulated` 的註解。`doctor.sh` 會查詢 `identity.identity_providers` 中是否存在已啟用的 OIDC 提供方。舊的按服務 YAML 按打包後的發佈 Compose 以及 `main` 當時的完整優先順序遷移：只有該部署真正把變數傳進行程時，非空的舊 `.env` 才算行程環境；否則看該部署注入的非空 Compose/Helm 預設值；然後是該服務掛載且當時會讀取的舊 YAML；最後是預設值。打包後的 override 把整個 `./config` 掛進 ag-ui-server、identity-service、skill-service 和 persona-service。讀者不一致時，升級會寫入按服務的 `CHATKIT_PIN_<SERVICE>_<ENV>`。文件中的環境變數優先於 pin；修改 `config/features.yaml` 不會蓋過 pin。要改用共用值，刪除對應的 pin 列。修改 `config/features.yaml` 後，請用 `./scripts/fleet.sh up -d --force-recreate` 重建整個堆疊。 |
| **L1 — 本儲存庫** | `branding/`、`persona-templates.json`、`deploy/compose/` 與 `deploy/helm/` 覆寫層、`deploy/enabled-capabilities.json`（另含僅供參考的 `deploy/features.yaml.example` 與 `deploy/durable-execution.env.example`，`apply-whitelabel.sh` 不直接讀取這兩個範例檔案） | 你們的 fork，用 Git 管理 | 每次升級或儲存庫改動後，重新執行 `./scripts/apply-whitelabel.sh "$WL_REPO"`。 |
| **L2 — 管理端** | identity `platform_settings`、租戶、技能、模型 | 維運，在執行時修改 | 保留。重新套用不會覆蓋在管理端改過的文案或 Logo。 |

## 不會互相覆蓋的部分

| 管理端操作 | 寫入位置 | 本儲存庫 |
| --- | --- | --- |
| **同步預置技能**（技能目錄） | skill-service 的 catalog 卷和平台技能列 | 不掛 catalog，不呼叫 sync-preset，也不隱藏技能 |
| **人設包**固定 + `replace_platform` | 僅平台人設範本（`tenantId` 為空） | `persona-templates.json`。每次套用都會用人設包取代平台範本；租戶和使用者自建的人設不受影響。 |
| **上傳 / 移除 Logo** | `platform_settings.logo_url`，路徑為 `/platform-uploads/...` | 由套用指令從 `branding/assets/` 上傳，規則見下 |
| **改產品名、登入主文案、表單文案** | 同一條 `platform_settings` | 由套用指令寫入，規則見下 |

預置技能同步和白標部署誰先誰後都可以。再次同步技能不會重設品牌或人設包。人設修剪不會安裝、隱藏或刪除技能。

Compose profile 名 `persona-skill` 是發佈套件裡的**人設**堆疊，不是 `POST /admin/skills/sync-preset`。

離線目錄：管理端按鈕下載的是發佈套件裡的 `catalog_seed` 位址（或你們的內網鏡像）。這是網路和發佈套件的事，本儲存庫不改這個 URL。

## 品牌：一條設定，兩個寫入方

執行時以 identity 的 `site_config` 鍵 `platform_settings` 為準，在**管理端 → 平台設定**裡修改。

套用指令從 [`branding/platform-settings.json`](../branding/platform-settings.json) 傳送這些鍵：

| 種子欄位 | 線上效果 |
| --- | --- |
| `product_name`、`login_hero` | 寫入（必填）。 |
| `auth_login`、`auth_register`、`family_line`、`auth_show_marquee` | 存在時寫入。空字串表示清空該行。 |
| `logo_url` | 不傳送。其中的檔名決定上傳 `branding/assets/` 裡的哪張圖；找不到時用第一張圖。 |
| `document_titles` | 不傳送。瀏覽器標題跟著中文產品名走。 |

### 重複執行時誰說了算

套用指令把上次寫入的值記在發佈根目錄的 `.finhub-whitelabel-state.json`，然後對文案和 Logo 分別比較三方的值：

| 線上值與上次套用相比 | 結果 |
| --- | --- |
| 相同（沒人在管理端改過該欄位） | 該欄位寫入 Git 種子，儲存庫改動因此能到達部署；其它欄位各自判斷。圖檔變了、且套用紀錄裡仍有我們上傳時的指紋，才重新上傳 Logo。 |
| 不同（在管理端改過該欄位） | 該欄位保留管理端的值，指令會列出保留了哪些欄位；未改過的欄位仍可寫入種子。 |
| 還沒有紀錄 | 平台仍是預設名稱、或已經等於種子時寫入文案。未設定 Logo 時上傳 Logo。其餘情況保留線上值。 |

參數：

- `--force-platform-settings` — 即使管理端改過，也寫入 Git 種子並上傳 Logo。
- `--preserve-platform-settings` — 不 PUT 文案、不上傳 Logo；只給已經等於種子的欄位記下基線，方便之後預設模式安全比較。人設和覆寫層照常套用。

[`branding/theme-tokens.json`](../branding/theme-tokens.json) 仍只是設計參照（`_consumed_by_chatkit: false`）。

## 建議怎麼用

1. **首次安裝** — `doctor.sh` 乾淨之後，`./scripts/apply-whitelabel.sh "$WL_REPO"` 掛載品牌、同步人設、引導管理員、寫入文案並上傳 Logo。不要拆成單獨步驟。
2. **上線後改文案或 Logo** — 用**平台設定**。之後重新套用會保留這些改動。
3. **以 Git 為文案來源** — 改種子後重新執行套用指令。若維運在管理端改過同一欄位，指令會保留並提示；確定以 Git 為準時，用 `--force-platform-settings` 再執行一次。
4. **升級** — 先執行發佈套件的升級指令，再執行一次 `./scripts/apply-whitelabel.sh "$WL_REPO"`。L2 的改動保留。
5. **預置技能** — 目錄 pin 要重新整理時，用**同步預置技能**。不要指望 `persona-templates.json` 改變技能市場。
6. **人設** — 固定和取代仍按 [`persona-pack-pin.zh-TW.md`](./persona-pack-pin.zh-TW.md)。人設選擇器不是技能目錄。
