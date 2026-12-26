[English](./capabilities.md) | [简体中文](./capabilities.zh-CN.md) | [繁體中文](./capabilities.zh-TW.md)

# FinHub 功能目錄

面向使用者的產品導覽：[platform.zh-TW.md](./platform.zh-TW.md)。這是一份給維運看的清單，說明一套 FinHub 部署支援什麼。FinHub 是治理與工作平面。它整合 **FinClaw**（目前實際運行的運行時），以及適配器上的 **Hermes**、**Codex**、**dsh**、**pi-agent**、**openclaw** 槽位，並以 **FinSafe** 作為隔離邊界。更換框架時，策略、身分、稽核和技能仍留在 FinHub。

本儲存庫是白標範本（品牌、人設包、部署覆寫層和這些文件）。應用映像、`config/features.yaml` 與 `config/services.yaml` 在供應商離線發佈套件中。某項控制的預設值若在發佈套件裡，本頁會寫明。本頁不負責把功能打開。

產品頁：[finaios.ai 上的 FinHub](https://finaios.ai/zh-hant/products/finhub/)。發佈映像仍可能使用舊名 `chatkit`。

## 預設值怎麼取

只有在不依賴外部帳戶、且一個開關就足以讓能力真正生效時，範本才適合預設打開。本範本還沒有自己的生產租戶，這個標準是合理的。它不是把每個選項都打開的理由。

下列各項維持選用。每一項都需要本範本無法自行產生的帳戶或金鑰：

| 控制項 | 維持選用的原因 |
|--------|----------------|
| 把 Identity 當作 OAuth 提供方 | 需要依賴方，以及公開的 issuer URL |
| Reloop 郵件渠道 | 需要自建 Reloop、已驗證網域和 API 金鑰 |
| Slack、飛書、釘釘、企業微信、SMTP、通用 webhook | 需要維運方自己的端點 |
| Cloudflare Turnstile | 公開註冊需要 site key 和 secret |

**finops-staff** 可以作為有人值守的診斷運行。無人值守的自動處置和閉環修復維持關閉：`FINOPS_STAFF_AUTO_ACT_DISABLED=true`，`FINOPS_STAFF_CLOSED_LOOP_ENABLED=false`。停掉 finops-staff 不會停掉對話。

**Honeytoken** 是「只撥一個 `enabled` 開關並不夠」的那一項。見 [Honeytoken](#honeytoken)。

## 功能索引

| 能力 | 地端預設姿態 | 需要外部帳戶？ | 詳見 |
|------|--------------|----------------|------|
| 身分、工作階段、租戶，以及平台 / 租戶 / 審核角色 | 隨發佈套件堆疊開啟 | 發佈套件授權（隨套件內建） | [治理](#治理身分與稽核) |
| 串流對話 | 開啟 | 真實推論：管理端模型金鑰或 `LLM_API_KEY` | [冒煙清單](./smoke-checklist.zh-TW.md) |
| 人設包 | 一次替換之後開啟 | 否 | [人設包](./persona-pack-pin.zh-TW.md) |
| 產品名、登入主文案、表單文案 | 由 `apply-whitelabel.sh` 寫入；重複執行保留管理端修改 | 否 | [管理端與本儲存庫](./admin-and-whitelabel.zh-TW.md) |
| Logo | 由 `apply-whitelabel.sh` 從 `branding/assets/` 上傳；管理端取代後保留 | 否 | 同上 |
| 預置技能目錄同步 | 管理端操作 | 發佈套件中的目錄 URL | 同上 |
| 安裝前技能檢查、人工審核、FinSkills Hub | 產品路徑 | 否 | [技能](#技能範本與工具) |
| 一次寫入的對話紀錄 | 開啟 | 否 | [治理](#治理身分與稽核) |
| 自有資料庫中的模型目錄 | 開啟 | 模型提供方金鑰 | [治理](#治理身分與稽核) |
| 任務授權、核准、靜默時段、用量上限、急停 | 產品控制 | 否 | [治理](#治理身分與稽核) |
| AG-UI 串流、訊息送達、收件匣、推播 | Web 路徑開啟；其他渠道選用 | 按渠道 | [渠道](#渠道oauth-與人機驗證) |
| FinClaw 運行時 | 平台目前運行的運行時 | 否 | [運行時](#運行時) |
| 伺服器端運行時的 FinSafe 隔離 | 預設開啟，每次執行一個單元 | `FINSAFE_AUTH_TOKEN` 由指令碼產生 | [FinSafe](#finsafe) |
| Hermes 槽位與 confined 姿態 | 缺失時由 `init-env.sh` 補預設值 | 否 | [運行時](#運行時) |
| Codex、dsh、pi-agent、openclaw 槽位 | 適配器槽位 | 否 | [運行時](#運行時) |
| 叢集管理（共用、按租戶或混合） | 發佈套件艦隊 | 否 | [運行時](#運行時) |
| 工具策略、排程運行、檢查點 | FinClaw | 否 | [FinClaw](#finclaw) |
| A2A 委派簽章金鑰 | 產生 | 否 | [非同步 Actor 模式](#非同步-actor-模式) |
| 核准解析權杖 | 為空時產生 | 否 | [非同步 Actor 模式](#非同步-actor-模式) |
| 開環喚醒密鑰 | 產生 | 否 | [開環](#開環) |
| Super Agent 工作層 | 平台的工作模型；以你的發佈套件管理說明確認介面 | 否 | [Super Agent](#super-agent-工作層) |
| Durable 執行（協調器 + Restate） | 白標 Compose **預設部署**（`durable-execution` profile）；`apply-whitelabel.sh` 在 `config/features.yaml` 中開啟 `managed_admission` 與 `dp_chat_start` 並在 `.env` 中設 `AI_INFRA_RS_DURABILITY_D1=1`；G4/D2/D3/租約閘門維持 **關** | 否 | [Durable 執行](#durable-執行) |
| Honeytoken | 出廠 `enabled: false`，`tenants: {}` | 不需要外部帳戶，但必須有掃描器和非空租戶清單 | [Honeytoken](#honeytoken) |
| OAuth 提供方 | 關閉 | 依賴方 | [部署技能](../skills/finhub-deploy/SKILL.md) Phase 1.5 |
| Reloop 郵件 | 關閉 | 自建 Reloop | [郵件渠道](./operations/email-channel.zh-TW.md) |
| Turnstile | 關閉 | Cloudflare | [環境變數](./operations/env-reference.zh-TW.md) |
| Prometheus / Alertmanager / Grafana | 關閉，或重用既有堆疊 | 選用監控堆疊 | [監控](./operations/monitoring.zh-TW.md) |
| finops-staff | 關閉；若啟用則為唯讀 | 僅診斷時不需要 | [finops-staff](./operations/finops-staff.zh-TW.md) |
| 事件通知渠道 | 關閉 | 是 | [通知](./operations/finops-notifications.zh-TW.md) |
| FinGuard 動作閘道 | 你部署後再接入 | FinGuard 自己的安裝 | [相鄰產品](#相鄰產品) |
| 網站嵌入小工具 | 託管伴侶，不在本儲存庫 | embed.finaios.ai | [渠道](#渠道oauth-與人機驗證) |

## 宣告部署啟用了什麼

本頁列出可以開啟的能力。[`deploy/enabled-capabilities.json`](../deploy/enabled-capabilities.json) 記錄**本次**部署承諾的能力，用 [acceptance.zh-TW.md](./acceptance.zh-TW.md) 裡的驗收 ID 表示。開啟某項控制仍按本頁對應章節操作。發佈套件的 `./scripts/finhub-verify.sh` 會讀取該宣告：宣告了的 「選用」或「看本版」列必須達到 Pass，未宣告的維持 N/A，未知 ID 會讓執行失敗。

## 各層怎麼擺

```mermaid
flowchart LR
  surfaces[FinDesk / 瀏覽器 / 渠道]
  hub[FinHub 治理]
  work[Super Agent 工作層]
  adapter[運行時適配器]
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

介面是對話、FinDesk，以及你打開的渠道。FinHub 決定誰可以運行什麼。Super Agent 工作層把工作組織起來。適配器把它交給運行時。伺服器端運行時在 FinSafe 中執行。

## 治理、身分與稽核

FinHub 決定誰可以使用哪些 AI 代理和工具，在何種任務授權與核准之下運行，並設定靜默時段、用量上限、稽核、急停，以及帳戶、金鑰與用量。

- **身分。** 認證和工作階段區分租戶。平台、每個租戶、審核人員各自有管理角色。
- **租戶。** FinClaw 沒有單使用者模式。工作區、工作階段、記憶和排程工作按租戶和使用者分隔。
- **模型目錄。** 目錄在你自己的資料庫裡。你可以切換或混用提供方，包括自建模型，而不必挪動治理或稽核。共用推論服務給平台上的 AI 代理用。FinDesk 可以用同一批模型。
- **一次寫入紀錄。** 與平台 AI 代理的每段對話都追加到資料庫拒絕修改、拒絕刪除的儲存。摘要和記憶從這份紀錄衍生。
- **配額。** 並行和每分鐘請求可以按處理程序、按使用者封頂。迭代次數、token 預算和費用的租戶預設值來自設定。使用者級覆蓋來自身分服務。
- **白標。** 本儲存庫播種產品文案和 Logo，掛載品牌資源，固定人設包，並宣告啟用的能力。上線後的 Logo、文案和預置技能同步在管理端完成；重新套用本儲存庫會保留這些修改。見 [admin-and-whitelabel.zh-TW.md](./admin-and-whitelabel.zh-TW.md) 與 [customize.zh-TW.md](./customize.zh-TW.md)。

授權欄位：`DEPLOYMENT_LICENSE_KEY` 與 `DEPLOYMENT_LICENSE_CIPHER`。預設發佈套件在 `.env.example`（Helm 為 `values-license.bundled.yaml`）裡內建一份。本範本不會產生它們。授權缺失或無效時，identity-service 拒絕啟動。

## 技能、範本與工具

管理員在同一個主控台決定大家可以使用哪些 AI 代理範本、可以安裝哪些技能、AI 代理可以呼叫哪些工具。AI 代理真正能觸及的範圍，是這三者的交集。

每個技能在安裝前都先接受檢查。結果按 OWASP Agentic Skills Top 10 歸類。硬編碼金鑰或路徑穿越一類問題會直接拒絕該技能。審核人員可以核准、拒絕或停用，每項決定都有紀錄。

FinSkills Hub 是產品內的技能目錄：部分權限核准、隔離、回滾，以及升級時的版本差異。獲核准的技能與 AI 代理使用同一套 FinSafe 單元。接入 FinGuard 後，技能對企業系統的動作經過它。

這條掃描路徑與 [honeytoken](#honeytoken) 不是一回事。技能審核在安裝前檢查技能。Honeytoken 掃描器在運行時監視誘餌憑證是否被使用。

人設範本是 `persona-templates.json` 裡的入門角色。**同步預置技能**是 `POST /admin/skills/sync-preset`，不會改那個檔案。Compose profile 名 `persona-skill` 是人設堆疊，不是技能同步按鈕。

## 運行時

叢集管理器啟動、路由並重啟運行時實例。按租戶策略，實例可以共用、按租戶獨立，或混合。伺服器端運行時預設在 FinSafe 沙箱服務中運行。

| 運行時 | 在 FinHub 上的角色 |
|----------|-------------------|
| **FinClaw** | 平台今天運行的運行時，伺服器端和 FinDesk 本機都是它。 |
| **Hermes** | 適配器槽位。上述鍵缺失時，`init-env.sh` 會寫入 `FINSAFE_SKIP_LOCAL_SERVER=0` 和 `HERMES_EXECUTION_POSTURE=confined`。 |
| **Codex** | 適配器槽位。策略、身分、稽核和技能留在 FinHub。 |
| **dsh** | 適配器槽位，同一契約。 |
| **pi-agent** | 適配器槽位，同一契約。 |
| **openclaw** | 觀察器可能會探測的適配器槽位。指標可能只有健康檢查。見 [監控](./operations/monitoring.zh-TW.md)。 |

採用另一種框架，不必 fork 本儲存庫，也不必搬走一次寫入紀錄。掛接點是發佈套件裡的運行時適配器。觀察器後端打開時，FinClaw 的 Prometheus `/metrics` 在連接埠 `26450`。Hermes 和 openclaw 可能只暴露健康檢查；探測失敗的告警名是 `FinHubFinOpsAdapterProbeFailed`。

### FinClaw

FinClaw 是 AI 代理迴圈、工具執行、記憶、技能和配額。它可以只對著一個模型提供方獨立運行，也可以作為 FinHub 管理的運行時。它自己沒有作業系統沙箱。邊界是 FinSafe。在平台上，工具呼叫預設在隔離中執行。

- **工具策略。** 唯讀、有人監督，或完全。監督模式下，寫入和命令等待人工。批示從另一條通道返回，並使用單獨的權杖，因此 AI 代理不能核准自己。接入 FinGuard 後，對企業系統的寫入經過該閘道。
- **排程與長時間運行。** AI 代理可以在設定時間運行。每次排程運行都記在所綁定 AI 代理的策略下。開啟時，運行可以從持久檢查點恢復。
- **追問與檔案。** 請求含糊時，AI 代理可以在同一輪提出最多八個選項的選擇題。它在工作區產出的檔案以下載卡片出現在對話裡。
- **契約。** HTTP 與 SSE，FinClaw 側有一致性測試套件。macOS、Linux、Windows 有 CLI。本機第一次運行是 `finclaw init`、`finclaw setup`、`finclaw chat`。

產品頁：[FinClaw](https://finaios.ai/zh-hant/products/finclaw/)。

## FinSafe

FinSafe 把 AI 代理的每個動作放進自己的單元。在伺服器上，這是沙箱即服務：使用核心控制（命名空間及該平台上的對應機制），每次執行一個沙箱，而不是在步驟之間閒置一台長期虛擬機器。同一套策略和稽核形態也涵蓋桌面基底（macOS 上的 Seatbelt；Windows 上預設是受限權杖）。

網路按策略設定：拒絕、主機、代理或允許清單。策略走代理路徑時，憑證留在單元外，以佔位符注入。意圖編譯成帶策略雜湊的確定性計畫。執行產生證明和稽核紀錄。可以先用稽核（學習）模式記錄，再收緊強制執行。

`gen-secrets.sh` 產生 `FINSAFE_AUTH_TOKEN`。除非維運設定 `FINSAFE_SKIP_LOCAL_SERVER`，Hermes 使用本機 FinSafe 服務。

FinSafe 約束的是處理程序。它不決定某次業務寫入該不該發生。那是接入後的 FinGuard 的決定。

產品頁：[FinSafe](https://finaios.ai/zh-hant/products/finsafe/)。

## Super Agent 工作層

FinHub 的工作層與超級 AI 代理工作台同一類互動。由 Finogeeks 實作。它不是 DeepSeek 的程式碼，也不構成與 DeepSeek 的合作或從屬關係。

工作按這些物件組織：

| 物件 | 作用 |
|------|------|
| Mandate（任務授權） | 一件工作的權限和邊界 |
| Ticket（工單） | 工作單元 |
| Assignment（指派） | 由誰或哪個運行時承接工單 |
| Eval（評估） | 如何判斷結果 |
| 核准收件匣 | 策略攔住的步驟由人在此接受或拒絕 |

工作層把指派交給適配器後面的運行時。治理（核准、稽核、用量上限、急停）留在 FinHub，運行時是 FinClaw、Hermes、Codex、dsh 或 pi-agent 時也一樣。

[FinHub 產品頁](https://finaios.ai/zh-hant/products/finhub/)寫明：這裡說明的是工作層的設計方式，不是託管參考部署上已經上線的介面。地端部署以你這份發佈套件的管理說明為準，確認該組建暴露了哪些介面。本範本不新增這些介面。

## 非同步 Actor 模式

一次 AI 代理運行是一個非同步承接工作的 actor。維運看得到的是下面這些契約。迴圈本身在發佈映像裡。

- **串流。** 對話回覆隨時間以片段到達。[冒煙清單](./smoke-checklist.zh-TW.md)把一次性阻塞的整段回覆視為未通過。
- **持久。** 開啟時，FinClaw 的排程和長時間運行可以從檢查點恢復。每次運行留下稽核紀錄。
- **獨立的核准通道。** 監督模式下的工具呼叫會等待。核准是另一次呼叫，使用自己的權杖。`INTERNAL_APPROVAL_RESOLVE_TOKEN` 為空時，`gen-secrets.sh` 會填上。正在執行的 AI 代理不持有這個權杖。
- **AI 代理之間的委派。** `init-env.sh` 和 `fleet.sh` 保證 `A2A_DELEGATION_SIGNING_KEY`（至少 32 位元組）。既有金鑰會保留。委派經過簽章，這樣一個 AI 代理可以把工作交給另一個，而不必把使用者憑證複製給被呼叫方。
- **安置。** 叢集管理器負責啟動、路由和重啟承載這個 actor 的實例。

收件匣、推播和渠道送達，是把結果交給當時沒有守著這一輪的人。這些是送達，不是第二個 AI 代理迴圈。

## Durable 執行

白標安裝預設在 **Docker Compose** 上**部署** durable-execution 堆疊：Restate（已在基礎艦隊中）加上 `durable-execution` Compose profile 的 host 協調器。**Phase 1 範圍內 Helm 不在本範本內** — 沒有 durable-execution 工作負載 Chart；Kubernetes 維運另依發佈套件說明處理。

### 共享 `config/features.yaml` 與優先順序

> **最低發佈版本：** `config/features.yaml` 自 FinHub 離線發佈版 **`<MIN_FEATURES_YAML_RELEASE>`** 起支援（見 [`docs/tarball.md`](./tarball.md)）。`1.1.36` / `1.1.37` 等更早版本**不**包含也不讀取 `config/features.yaml`，請繼續透過 `.env`（Compose）或 `servicesEnv`（Helm）控制。

在 **`<MIN_FEATURES_YAML_RELEASE>`+** 版本中，執行時 rollout 與 operator 開關統一由離線發佈套件提供的單一 **`config/features.yaml`** 管理（參考範本：[`deploy/features.yaml.example`](../deploy/features.yaml.example)）。在 Compose 上**不要**在 `.env` 中鎖定預設開關值。在 Helm 上，映像內建 `config/features.yaml` 預設值（保持 `configBundle.enabled: false`），維運覆寫請使用 **`servicesEnv.<service>.<FLAG>`**（見 [`deploy/helm/README.zh-TW.md`](../deploy/helm/README.zh-TW.md)）。

- **優先順序：** 顯式非空 env 覆寫 **>** `config/dev.yaml`（僅本機開發 `NODE_ENV !== "production"`，可疊加 `services.ag-ui-server.enforce_registered_agent`、`services.ag-ui-server.mcp_ui_proxy.require_mcp_servers_allowlist` 與 `services.conversation-store.multi_tenant`）**>** `config/features.yaml` **>** 舊版單服務 YAML 回退 **>** 程式碼預設值。
- **檢核與失敗語意：** `preflight-env.sh` 與 `doctor.sh` 會檢核 `config/features.yaml`，缺失、無法解析或含未知鍵時回傳非零。預檢還會拒絕無效的 `.env` `AUTH_MODE`（必須為 `local`、`oidc` 或 `mixed`，含 `export` 與列首空白形式），並在有效模式為 `oidc` 時發出警告（預檢無法檢查 PostgreSQL）。`doctor.sh` 會查詢 `identity.identity_providers` 中是否存在已啟用的 OIDC 提供方：有效 `AUTH_MODE=oidc` 且找到已啟用提供方時，不再發出崩潰循環警告；若無法檢查資料庫，該警告為條件性提示。當 `config/features.yaml` 無法解析時（例如空檔或未閉合引號），讀取該檔案的服務會拒絕啟動。預檢更嚴格：還會拒絕執行時載入器仍可能接受的檔案，包括使用 Tab 縮排的文件。
- **YAML 1.1 引號規則：** YAML 中 `"off"`、`"on"`、`"yes"`、`"no"` 列舉字串必須加雙引號（如 `conversation_lease_mode: "off"`、`claw_contract_handshake: "warn"`）。
- **`config/services.yaml` 邊界：** 服務探索以及 `features.honeytokens`、`features.auth_fabric`（`enabled`、`mode`、`enforcement_proxy_enabled`）保留在 `config/services.yaml`。
- **`.env` 邊界：** 金鑰、公開 URL、`FLEET_COMPOSE_PROFILES`、Rust FinClaw 的 `AI_INFRA_RS_DURABILITY_D1`（FinClaw 仍讀 env）、`FINOPS_STAFF_*`、豁免執行時固定值（`FINCLAW_GUEST_FLAT_WORKSPACE=1`；Compose 透過 `init-env.sh` 與 Compose 檔案預設值 `${PLATFORM_POOL_ISOLATION_READY:-1}` 共同啟用 `PLATFORM_POOL_ISOLATION_READY=1`），以及暫時性應急覆寫。

### Compose profile 與 `apply-whitelabel.sh`

`./scripts/fleet.sh` 從 `deploy/.env` 讀取 `FLEET_COMPOSE_PROFILES`。若**未設定**，發佈預設只有 `persona-skill` 與 `claw-fleet-manager`。離線發佈中的 [`./scripts/apply-whitelabel.sh`](./operations/install.zh-TW.md) 會保留你已選的 profile（`email`、`monitoring`、`auth-fabric` 等），並完成以下操作：

1. 將 `durable-execution`（以及 `readonly` 模式的 `finops-staff`，維持 `FINOPS_STAFF_AUTO_ACT_DISABLED=true` 與 `FINOPS_STAFF_CLOSED_LOOP_ENABLED=false`）合併進 `deploy/.env` 的 `FLEET_COMPOSE_PROFILES`。見 [`deploy/durable-execution.env.example`](../deploy/durable-execution.env.example)。
2. 在 `${DEPLOY_ROOT}/config/features.yaml` 的 `rollout.durable_execution:` 下方寫入 `# whitelabel-defaults-applied: durable_execution` 標記，並將無行內註解的 `managed_admission: false` / `dp_chat_start: false` 翻為 `true`（白標站點上 `dp_chat_start: true` 仍對 ag-ui-server、durable-execution 與 identity-service 生效；orchestrator 會忽略 `config/features.yaml` 與共用 `.env` 中的該開關。已啟用 Host MCP 與輪次上下文綁定；本版本中 orchestrator 對話輪次路由提示預設維持關閉） — 除非 `.env` 顯式關閉（`DURABLE_EXECUTION_MANAGED_ADMISSION=0`/`false`/`no`/`off` 或 `DURABLE_EXECUTION_DP_CHAT_START=0`/`false`/`no`/`off`），此時 `.env` 與對應 YAML 鍵均維持 `false`。重複執行時，只要該標記存在（或任一鍵已為 `true`），`apply-whitelabel.sh` **絕不會**把 `false` 翻回 `true`；在沒有標記時，某一列上的行內註解**只保護該列本身**，不會保護另一個鍵。**在 YAML 中手動關閉時請保留該標記列** — 刪除標記會在下次套用時重新開啟白標預設。從早於 `features.yaml` 的舊版本升級而來的既有白標站點，其 `.env` 中仍保留 `DURABLE_EXECUTION_MANAGED_ADMISSION=1` 和 `DURABLE_EXECUTION_DP_CHAT_START=1`（`upgrade-env.sh` 刻意保留）；由於 `.env` 優先於 `config/features.yaml`，在將這些列從 `.env` 刪除或改為 `0` 之前，在 YAML 中設為 `false` 不會生效。
3. 未設定時在 `.env` 中寫入 `AI_INFRA_RS_DURABILITY_D1=1`，供 Rust FinClaw 廣播 D1 持久能力。
4. 其餘 G4 OpenLoop/A2A、cron 切換、FinClaw D2/D3 及工作階段租約閘門在 `config/features.yaml` 中維持**關閉**（若舊版 `.env` 曾開啟，僅提示不改寫）。

繫結掛載的 `config/features.yaml` 改動後，一般 `up -d` 不會重建已執行的容器。執行 `apply-whitelabel.sh` 後，請執行 `./scripts/fleet.sh up -d --force-recreate`，隨後重建租戶 claw 以使 `AI_INFRA_RS_DURABILITY_D1` 生效。單獨修改 `config/features.yaml` 中某個開關後，請執行 `./scripts/fleet.sh up -d --force-recreate`（或顯式列出所有讀取該開關的服務；`identity-service` 會即時重讀 YAML，因此管理端可能在其他服務重建前就已顯示新值）。

```yaml
# config/features.yaml 節選（完整結構見 deploy/features.yaml.example）
rollout:
  durable_execution:
    # whitelabel-defaults-applied: durable_execution
    managed_admission: true            # DURABLE_EXECUTION_MANAGED_ADMISSION
    dp_chat_start: true                # DURABLE_EXECUTION_DP_CHAT_START
  open_loop:
    publication_effect_keys: false     # OPEN_LOOP_PUBLICATION_EFFECT_KEYS
    durable_outbox_handoff: false      # OPEN_LOOP_DURABLE_OUTBOX_HANDOFF（G4 outbox 消費者接線前必須維持 false）
  a2a_gateway:
    delegated_task_control: false      # A2A_GATEWAY_DELEGATED_TASK_CONTROL
  claw_fleet:
    restate_cron_cutover_protocol: false # RESTATE_CRON_CUTOVER_PROTOCOL（僅部署）
  finclaw:                             # Rust FinClaw 讀取環境變數；此處為文件與檢核對齊
    durability_d1: false               # AI_INFRA_RS_DURABILITY_D1（apply-whitelabel.sh 在 .env 寫 =1）
    durability_d2: false               # AI_INFRA_RS_DURABILITY_D2
    durability_d3: false               # AI_INFRA_RS_DURABILITY_D3
  conversation_lease_mode: "off"       # CONVERSATION_LEASE_MODE（"off" | "log_only" | "enforce"）
  conversation_store:
    session_runtime_switch: false      # SESSION_RUNTIME_SWITCH
```

| `config/features.yaml` 路徑 | 應急 env 覆寫 | 作用 |
|-----------------------------|--------------|------|
| `rollout.durable_execution.managed_admission` | `DURABLE_EXECUTION_MANAGED_ADMISSION` | G1/G2 主開關 — 託管 durable-run 准入（白標預設 `true`） |
| `rollout.durable_execution.dp_chat_start` | `DURABLE_EXECUTION_DP_CHAT_START` | G3（`chat-background-v1`；白標預設 `true`）。對 ag-ui-server、durable-execution 與 identity-service 生效。orchestrator 會忽略 `config/features.yaml` 與共用 `.env` 中的該開關。已啟用 Host MCP 與輪次上下文綁定；本版本中 orchestrator 對話輪次路由提示預設維持關閉。 |
| `rollout.open_loop.publication_effect_keys` | `OPEN_LOOP_PUBLICATION_EFFECT_KEYS` | G4 OpenLoop inbox effect keys（預設 `false`） |
| `rollout.open_loop.durable_outbox_handoff` | `OPEN_LOOP_DURABLE_OUTBOX_HANDOFF` | G4 OpenLoop durable outbox 交接 — outbox 消費者接線前維持 `false` |
| `rollout.a2a_gateway.delegated_task_control` | `A2A_GATEWAY_DELEGATED_TASK_CONTROL` | G4 A2A 委派任務控制；啟用前須設定 `A2A_DELEGATED_TASK_STORE_PATH` |
| `rollout.claw_fleet.restate_cron_cutover_protocol` | `RESTATE_CRON_CUTOVER_PROTOCOL` | **僅部署** — claw-fleet-manager 上的 cron 切換協定，非 Admin 執行時開關 |
| `rollout.finclaw.durability_d1` / `d2` / `d3` | `AI_INFRA_RS_DURABILITY_D1` / `D2` / `D3` | Rust FinClaw 持久性閘門（從 env 讀取；`apply-whitelabel.sh` 設 `D1=1`，`D2`/`D3` 維持關） |
| `rollout.conversation_lease_mode` | `CONVERSATION_LEASE_MODE` | M1 工作階段租約模式：`"off"`、`"log_only"` 或 `"enforce"`（預設 `"off"`；`"enforce"` 對重疊對話輪次傳回 HTTP 409 並延後重疊喚醒） |
| `rollout.conversation_store.session_runtime_switch` | `SESSION_RUNTIME_SWITCH` | 多運行時工作階段切換（預設 `false`） |

`config/features.yaml` 中的關鍵永久 **`operator`** 開關（完整清單見 [`deploy/features.yaml.example`](../deploy/features.yaml.example) 與 [env-reference.zh-TW.md](./operations/env-reference.zh-TW.md#功能開關與-durable-執行configfeaturesyaml--env)）：
- `operator.proactive_super_agent.enabled`（`PROACTIVE_SUPER_AGENT_ENABLED`，預設 `true`）— 唯一主動式總開關。
- `operator.open_loop.wake_worker_enabled`（`OPEN_LOOP_WAKE_WORKER`，預設 `true`）— 控制喚醒輪詢迴圈，同時維持 OpenLoop HTTP 路由可用。
- `operator.claw_fleet.finclaw_guest_flat_workspace`（`FINCLAW_GUEST_FLAT_WORKSPACE`，YAML 預設 `false`；在 FinClaw/Hermes 切換二進位預設值前，Compose 與 Helm 仍向 claw 運行時注入 `=1`）。
- `operator.identity.platform_pool_isolation_ready`（`PLATFORM_POOL_ISOLATION_READY`，YAML 預設 `false`，使未主動啟用的 K8s 叢集維持平台池複本為 `0`；Compose 透過 `init-env.sh` 與 Compose 檔案預設值 `${PLATFORM_POOL_ISOLATION_READY:-1}` 共同啟用）。

詳見離線套件內 `docs/operations/durable-execution.md`。

### 管理端可見性（唯讀）

**管理端 → System Capabilities**（平台管理員）展示部署狀態、閘門生效狀態（全新安裝的 `<MIN_FEATURES_YAML_RELEASE>`+ 站點上，由 `config/features.yaml` 管理的開關顯示 `source: "yaml"`、`locked_by_env: false`；從舊版升級而來且 `.env` 仍保留 `DURABLE_EXECUTION_MANAGED_ADMISSION=1` 或 `DURABLE_EXECUTION_DP_CHAT_START=1` 的白標站點，或任何在 `.env` / Helm `servicesEnv` 中顯式覆寫的開關，在移除這些 `.env` 列之前均顯示 `source: "env"`、`locked_by_env: true`）以及多模式列的可選 `effective_mode`（如 `conversation_lease` 的 `"off"` | `"log_only"` | `"enforce"`）。介面為 identity-service `GET /admin/capabilities`（經閘道 `/admin/config/capabilities`），包含 `proactive_super_agent` 與 `conversation_lease` 等精選能力列。Phase 1 **唯讀** — 請修改 `config/features.yaml`（或暫時性 `.env` 應急覆寫）並重建容器。即時 DB 開關（`deploy/system-capabilities.json`）屬 **Phase 2**，不在本範本內。

## 開環

開環指一次經過簽章的喚醒去恢復正在等待的工作。平台不會把結果送回一套無人值守的修復循環。

- `OPEN_LOOP_WAKE_JWT_SECRET` 為空時，`gen-secrets.sh` 會產生它（至少 32 個字元）。
- 發佈映像校驗這次喚醒。本儲存庫不公布喚醒路由。工單裡寫變數名，不要貼上值。
- 開環喚醒不是 finops 閉環。`FINOPS_STAFF_CLOSED_LOOP_ENABLED` 保持 `false`。閉環會讓 finops-staff 自行推進修復。開環喚醒只認證對 AI 代理工作的一次喚醒。

FinClaw 內部的日程、一次渠道事件，或一個人，都可以是發出喚醒的原因。密鑰讓這次呼叫可歸屬。它本身不會啟動一次運行。

## Honeytoken

Honeytoken 是誘餌憑證。有東西試圖使用它們時，掃描器上報。模式為 `shadow`、`alert` 和 `deny`。

`deny` 可以拒絕下一次模型呼叫。設計上，`deny` 放在有人覆核過誤報之後。最初的模式是 `shadow` 或 `alert`。

### 發佈套件出廠狀態

出廠設定是 `enabled: false`，`tenants: {}`。

租戶清單為空時不註冊任何路由。`tenants` 仍為空時把 `enabled` 設為 `true`，也不會開始監視。文件中的啟用方式是逐個寫租戶 id，而這些 id 要等租戶建立之後才存在。

Honeytoken 設定在發佈套件檔案 `config/services.yaml`。白標覆寫層不掛載這個檔案。要改產品預設值，就改發佈套件設定，或改產品預設值本身。本儲存庫裡的開關改不了它。

### 怎樣才算真正打開

1. 控制項不依賴外部帳戶即可使用。
2. 新租戶自動納入。把每個租戶 id 貼進設定不是穩態。
3. 模式預設是 `shadow` 或 `alert`。
4. 安裝過程同時啟用掃描器，並把套件放到每個掃描器讀取的位置。主控台顯示已啟用、但沒有掃描器載入這個套件，不算打開。
5. 除非某個掃描器已經載入該套件，且一次受控觸發出現在掃描器紀錄裡，否則驗證失敗。主控台標誌不是這項檢查。

安裝前的技能掃描不能滿足第 4 項。那是另一類掃描器。

本範本寫下這個標準。它不掛載 `config/services.yaml`，不登記租戶，也不啟動掃描器。在發佈套件設定和掃描器滿足上面五項之前，把 honeytoken 視為關閉。

## 渠道、OAuth 與人機驗證

| 路徑 | 預設 | 說明 |
|------|------|------|
| Web 對話與 AG-UI | 隨堆疊開啟 | 結構化事件送到 FinDesk、瀏覽器和富用戶端 |
| 送達、收件匣、推播 | 產品路徑 | 把 AI 代理訊息送到這個人所用的渠道 |
| Reloop 郵件 | 關閉 | 整個部署共用一個已驗證的寄信網域。綁定模型 A：同一時間每個租戶最多綁定一個寄件位址。信箱按 `(tenant, user, agent)` 開通。生產使用自建 Reloop。Reloop Cloud 僅用於實驗。見 [email-channel.zh-TW.md](./operations/email-channel.zh-TW.md)。 |
| Identity OAuth 提供方 | 關閉 | `config/features.yaml` 中的 `operator.identity.oauth_provider_enabled`（可用 `OAUTH_PROVIDER_ENABLED` 覆寫）。issuer 和登入 URL 跟隨你的主機。見[部署技能](../skills/finhub-deploy/SKILL.md) Phase 1.5。 |
| Turnstile | 關閉 | 隔離網路註冊不要設定 `TURNSTILE_SECRET`、`TURNSTILE_HOSTNAMES`、`TURNSTILE_SITEKEY`。 |
| 網站嵌入 | 不在本儲存庫 | [embed.finaios.ai](https://embed.finaios.ai/) 用一個 script 標籤載入已發佈的 FinHub AI 代理。發佈權杖留在邊緣保險庫。嵌入邊緣有自己的 Turnstile 檢查。複製本範本不會讓地端安裝獲得那條邊緣。 |

本範本裡的 Slack 是 **finops-staff 事件 webhook**，不是 AI 代理對話渠道。同一套扇出可以使用飛書、郵件（SMTP）、釘釘、企業微信或通用 JSON webhook。沒有渠道時，診斷仍會進行，只是不外送。見 [finops-notifications.zh-TW.md](./operations/finops-notifications.zh-TW.md)。

## 維運

| 範圍 | 姿態 | 手冊 |
|------|------|------|
| 安裝 | [tarball.md](./tarball.md) 中的 tarball → `init-env` → `gen-secrets` → `preflight` → `load-images` → `fleet.sh up -d` → `doctor` → `apply-whitelabel.sh` | [install.zh-TW.md](./operations/install.zh-TW.md) |
| 監控 | 路徑 A 重用既有 Prometheus。路徑 B 自行部署。兩者都選用。 | [monitoring.zh-TW.md](./operations/monitoring.zh-TW.md) |
| finops-staff | 關閉。若啟用：未經安全確認前保持 `readonly`。自動處置關閉。閉環關閉。 | [finops-staff.zh-TW.md](./operations/finops-staff.zh-TW.md) |
| 通知 | 設定渠道 URL 之前關閉。嚴重級別下限預設 `warning`。 | [finops-notifications.zh-TW.md](./operations/finops-notifications.zh-TW.md) |
| 日常 | 升級、備份、日誌、輪換、拆除 | [day-2-ops.zh-TW.md](./operations/day-2-ops.zh-TW.md) |

finops-staff 不在對話路徑上。有人監督時的允許動作是 `log_rotate`、`fleet_restart` 和 `fleet_set_desired_replicas`（生產複本寫入仍另有門閂）。它不刪除磁碟區、不做資料庫容錯移轉、不縮到零，也不在節點上開 shell。

指標開始被蒐集後，維運會看到的告警名包括 `FinHubFinOpsAdapterProbeFailed`、`FinHubFinOpsCapabilityRegression` 和 `FinHubFinOpsComposeFinclawScrapeDown`。依賴叢集級序列（kubelet、ingress、exporter）的運算式，只在這些序列存在時才會觸發。

## 相鄰產品

這些產品與 FinHub 相連。本範本不安裝它們。

| 產品 | 關係 |
|------|------|
| **FinGuard** | 企業寫入的動作閘道。它保管系統憑證，檢查這一次具體寫入，抑制重複，並記錄決定。FinSafe 約束處理程序；FinGuard 決定寫入。 |
| **FinDesk** | 企業品牌桌面。本機 AI 代理（FinClaw、Hermes、Codex、dsh、pi-agent 等）在裝置上的 FinSafe 中運行。網路連線記在本機稽核中心。模型和已審核技能可以來自 FinHub。 |
| **FinTether** | 把雲端或桌面 AI 代理連接到另一台電腦上的資料和工具。沒有 FinHub 也可以用。 |
| **FinLore** | AI 代理可透過 MCP 存取的知識庫。 |
| **Fintology** | FinLore 知識所遵循的統一業務定義。 |
| **FinShield** | 限制助手在電腦上能做什麼。基底是 FinSafe。 |
| **FinClip** | 給你的應用用的小程式運行時。 |

個人財富場景把 FinHub 用作顧問 AI 代理的平台：對話、記憶和工具。公開方案頁上的對話式 KYC 是示意圖。適當性判斷留在機構自己的模型和規則裡，不在本產品中。

## 本目錄點名的密鑰

這些變數為空時，由 `gen-secrets.sh` 和 `init-env.sh` 填上。這裡只寫名字。不要把值提交進儲存庫。

| 名字 | 用途 |
|------|------|
| `FINSAFE_AUTH_TOKEN` | FinSafe 認證 |
| `OPEN_LOOP_WAKE_JWT_SECRET` | 開環喚醒 |
| `A2A_DELEGATION_SIGNING_KEY` | AI 代理之間的委派 |
| `INTERNAL_APPROVAL_RESOLVE_TOKEN` | 核准通道 |
| `INTERNAL_SERVICE_TOKEN` | 艦隊內部 API，包括 finops-staff 存取叢集管理器 |
| `AI_INFRA_RS_CRON_INTERNAL_TOKEN` | FinClaw 排程工作；為空時鏡像內部權杖 |

產生項與維運填寫項的完整劃分見 [env-reference.zh-TW.md](./operations/env-reference.zh-TW.md)。
