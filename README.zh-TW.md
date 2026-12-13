[English](./README.md) | [简体中文](./README.zh-CN.md) | [繁體中文](./README.zh-TW.md)

# FinHub

### 企業級多租戶 AI 代理治理平台。適合在企業自己的伺服器上部署。

<p align="center">
  <img src="./docs/assets/superagent-hero-zh-TW.gif" alt="FinHub Super Agent 工作流程：請求變成任務授權、工單與指派，經過核准並留下證據，派發給 FinClaw（Codex、Hermes、DSH、pi-agent 就緒），再返回結果" width="100%">
</p>

<p align="center">
  <a href="./docs/assets/superagent-hero-v0.2.zh-hant.mp4"><b>觀看 1080p Super Agent 示範影片（MP4）</b></a>
</p>

**FinHub 是企業級多租戶 AI 代理治理平台，適合在企業自己的伺服器上部署。** 部署和本地自訂都很簡單：支援 Docker Compose 或 Kubernetes，並可啟用選用的自我監控。身分、策略、核准、技能與稽核都留在 FinHub；AI 代理運行時透過統一的適配器契約接入。今天運行 FinClaw，之後接入 Hermes、Codex、DSH、OpenClaw 或 pi-agent，都不必重寫治理。一個中樞治理多種 AI 代理框架，並在你們自己的伺服器上用 Super Agent 讓 AI 紮根業務，同時使用你們自己的品牌。

本儲存庫是**公開白標範本**：fork 之後放上你們的名稱、Logo 與人設包，再把部署流程（或程式開發 AI 代理）指向供應商提供的離線發佈套件。

[為什麼選 FinHub](#為什麼選-finhub) · [運行時中立](#ai-代理運行時中立) · [AI 代理協作](#同一使用者的-ai-代理協作) · [Super Agent](#super-agent-工作層) · [FinSafe](#finsafe輕量級沙箱即服務) · [蜜標](#蜜標誘餌憑證) · [架構](#架構) · [白標](#白標與品牌) · [快速開始](#快速開始) · [產品頁](https://finaios.ai/zh-hant/products/finhub/)

---

## 為什麼選 FinHub

| | 能力 | 你得到什麼 | 延伸閱讀 |
|---|---|---|---|
| 1 | **AI 代理運行時中立** | 一個控制平面，任意 AI 代理框架。FinClaw 隨附為運行時；Hermes、Codex、DSH、OpenClaw、pi-agent 走同一套 claw API 接入。 | [運行時](./docs/capabilities.zh-TW.md#運行時) |
| 2 | **同一使用者的 AI 代理協作** | 你擁有的 AI 代理彼此可見。FinClaw AI 代理可透過簽章 A2A，把工作委派給你的 Hermes、OpenClaw、Codex、DSH AI 代理或外部 A2A AI 代理。 | [協作](#同一使用者的-ai-代理協作) |
| 3 | **Super Agent 工作層** | 請求被拆成任務授權、工單與指派，帶核准與證據鏈，派發到租戶的運行時。 | [Super Agent](./docs/capabilities.zh-TW.md#super-agent-工作層) |
| 4 | **FinSafe 沙箱即服務** | 每個 AI 代理動作都在由作業系統強制執行的獨立短時單元中運行，無需為每個沙箱起 microVM 或容器；伺服器端預設開啟。 | [FinSafe](./docs/capabilities.zh-TW.md#finsafe) |
| 5 | **OpenLoop 主動跟進** | 30 天內的一次性跟進，到點喚醒同一對話，並在原討論串寫回結果。 | [開環](./docs/acceptance.zh-TW.md#開環) |
| 6 | **非同步 Actor 模式與 A2A** | 每個工作階段一個工作者、串流回覆、檢查點、頻外核准，以及按輪簽發、綁定使用者與工作階段的 A2A 委派權杖。 | [非同步 Actor](./docs/capabilities.zh-TW.md#非同步-actor-模式) |
| 7 | **E-mail Reloop** | 在自建 Reloop 與已驗證網域上，為每個 `(tenant, user, agent)` 提供獨立信箱。 | [郵件渠道](./docs/operations/email-channel.zh-TW.md) |
| 8 | **自我監控與受監督自癒** | Prometheus、Alertmanager、Grafana、`doctor.sh`、事件路由，以及 `finops-staff` 人工核准的修復。 | [監控](./docs/operations/monitoring.zh-TW.md) |
| 9 | **蜜標** | 選用的誘餌憑證，由 FinSafe 投放、掃描器監視，支援 `shadow`、`alert`、`deny` 模式。 | [蜜標](./docs/operations/honeytokens.zh-TW.md) |
| 10 | **預設即治理與安全** | 租戶感知的角色、一次寫入稽核、獨立通道核准、用量上限、急停、提示注入包裹與遮罩。 | [治理](./docs/capabilities.zh-TW.md#治理身分與稽核) |
| 11 | **審過再跑的技能** | 安裝前掃描並按 OWASP Agentic Skills Top 10 歸類，人工審核，可插拔掃描器，FinSkills Hub。 | [技能](./docs/capabilities.zh-TW.md#技能範本與工具) |
| 12 | **輕鬆的本地部署與自訂** | 你們的品牌與人設包，部署在企業自己的伺服器上，支援 Docker Compose 或 Kubernetes（Helm）、離線安裝，以及程式開發 AI 代理部署技能。 | [產品導覽](./docs/platform.zh-TW.md#按你們的方式部署) |

---

## AI 代理運行時中立

<p align="center">
  <img src="./docs/assets/finhub-callout-hub.webp" alt="Super Agent 居中，連接 FinClaw、Codex、Hermes、DSH 與 pi-agent" width="88%">
</p>

**一個控制平面，任意 AI 代理框架。** FinHub 把身分、策略、核准、技能與稽核留在自己這一側，透過統一的 claw API 契約把工作交給運行時。更換框架時，管理端、一次寫入紀錄與技能規則都不用動。Fleet manager 負責啟動、路由與重啟運行時執行個體，部署方式可為共用、每租戶獨占或混合。

| 運行時 | 在 FinHub 上 |
|--------|-------------|
| **FinClaw** | FinHub 隨附的運行時：從第一個請求起即多使用者，具備工具、記憶、技能、cron、MCP、子 AI 代理，以及員工電腦上的 CLI。 |
| **Hermes** | 同一套 claw API，以 Hermes 為迴圈；每個 broker 由 FinSafe 隔離。 |
| **Codex** | 同一套 claw API，前置於 Codex app server；子行程由 FinSafe 包住。 |
| **DSH** | 同一套 claw API，前置於 DeepSeek Harness（dsh）；每個工作階段一個框架行程。 |
| **OpenClaw** | 面向已在使用該框架團隊的適配器插槽。 |
| **pi-agent 及其他** | 同一契約上的開放適配器插槽。 |

可以按租戶切換或混用運行時，無需重寫治理。詳見 [`docs/capabilities.zh-TW.md#運行時`](./docs/capabilities.zh-TW.md#運行時) 與 [`docs/platform.zh-TW.md#運行時`](./docs/platform.zh-TW.md#運行時)。

## 同一使用者的 AI 代理協作

**你的 AI 代理能找到彼此，並跨框架交接工作。** 一個使用者可以擁有多個 AI 代理，各自運行在最合適的框架上：FinClaw、Hermes、OpenClaw、Codex、DSH，或外部 A2A 端點。每一輪對話中，FinHub 都會給 FinClaw AI 代理一份同一使用者名下其他 AI 代理的兄弟清單（id、名稱、框架、描述）。該 AI 代理可以透過 FinHub 管理的閘道，用簽章 A2A 把任務委派給其中一個：對自身工作區對端呼叫 `a2a_send`，並攜帶按輪簽發的委派權杖。

閘道強制執行以下邊界：

- **僅限同一擁有者。** 只放行同一使用者擁有的 AI 代理。
- **禁止自我呼叫。** AI 代理不能回呼自己。
- **跳數有上限。** 委派深度受限；隨附設定為 4 跳。
- **工作階段相互隔離。** 被委派的工作階段按租戶與使用者分開。

由 FinClaw AI 代理發起這類委派；其他框架上的 AI 代理與外部 A2A AI 代理負責接收。每次委派是一輪、只在一個使用者之內。隨附設定開啟兄弟清單；它可以關閉，未設定時程式預設關閉。相關文件：[非同步 Actor 模式](./docs/capabilities.zh-TW.md#非同步-actor-模式)，以及 [`docs/acceptance.zh-TW.md`](./docs/acceptance.zh-TW.md#渠道) 中的 AA-05 與 CH-07 列。

## Super Agent 工作層

Super Agent 工作層把一個超出單次回覆的請求，變成結構化、可稽核的工作：

```
請求 ─▶ 任務授權 (Mandate) ─▶ 工單 (Ticket) ─▶ 指派 (Assignment) ─▶ 核准收件匣 + 證據 ─▶ /ai/wake ─▶ 運行時（FinClaw · Hermes · Codex · DSH · pi-agent）─▶ 結果 + 評估 (Eval)
```

| 物件 | 作用 |
|------|------|
| **Mandate（任務授權）** | 這項工作的授權與邊界：AI 代理可以做什麼、不能做什麼。 |
| **Ticket（工單）** | 這項工作中的一個單元。 |
| **Assignment（指派）** | 由哪個 AI 代理或運行時接手該工單。 |
| **Eval（評估）** | 如何評判結果。 |
| **核准收件匣** | 策略攔下的步驟，由人在這裡接受或拒絕。 |

任務授權決定能否派發到適配器後面的租戶運行時。無論哪個運行時執行工單，核准、稽核、上限與急停都留在 FinHub。該工作層由 Finogeeks 自行實作。請用 [`docs/acceptance.zh-TW.md`](./docs/acceptance.zh-TW.md#super-agent) 中的 SA-01 至 SA-06 列，對照你們發佈版本實際提供的介面打分。詳見 [`docs/capabilities.zh-TW.md#super-agent-工作層`](./docs/capabilities.zh-TW.md#super-agent-工作層)。

## FinSafe：輕量級沙箱即服務

許多 AI 代理平台為每個沙箱單獨起一台 microVM 或一個 Docker 容器來隔離工作。**FinSafe 走更輕的路線：** 每個 AI 代理動作都在由作業系統強制執行的獨立短時單元中運行，每次執行一個沙箱，而不是在步驟之間閒置的長駐虛擬機。在 FinHub 伺服器端，這些單元就是沙箱即服務（Sandbox-as-a-Service），並且**預設開啟**。

| 平台 | 單元如何強制執行 |
|------|------------------|
| **Linux** | 命名空間（bubblewrap）、seccomp、cgroup v2、選用 Landlock |
| **macOS** | Seatbelt |
| **Windows** | AppContainer；桌面底座使用受限權杖 |

- **按策略控制網路。** 每條策略可選 deny、host、proxy 或允許清單。走 proxy 路徑時，憑證留在單元之外，只以佔位符注入。
- **確定且可證明。** 意圖編譯為帶策略雜湊的確定性計畫；每次執行都產生證明（attestation）與稽核紀錄。
- **先學習，後收緊。** 稽核（學習）模式會先記錄本會被拒絕的操作，再由你收緊規則。
- **伺服器與桌面同一形態。** 同一套策略與稽核形態涵蓋伺服器端單元與桌面底座。
- **每個框架都受約束。** FinClaw 的工具呼叫，以及 Hermes、Codex、DSH 子行程，都在單元中運行。

單元共用主機核心；邊界來自上述作業系統控制，而不是硬體隔離。FinHub 本身仍以 Docker Compose 或 Helm 部署。FinSafe 決定行程*如何*運行；接入 [FinGuard](./docs/capabilities.zh-TW.md#相鄰產品) 後，由它決定一次業務寫入*是否*發生。詳見 [`docs/capabilities.zh-TW.md#finsafe`](./docs/capabilities.zh-TW.md#finsafe) 與 [`docs/platform.zh-TW.md#finsafe`](./docs/platform.zh-TW.md#finsafe)。

## OpenLoop：主動跟進承諾

使用者，或該對話中的 AI 代理，可以留下一個**一次性跟進**：一條指令和一個 **30 天內**的到期時間。到點後，FinHub 喚醒**同一個對話**，帶著工具執行這條指令，並把結果寫回原討論串。

- **簽章喚醒。** 喚醒呼叫由 `OPEN_LOOP_WAKE_JWT_SECRET` 認證，該密鑰由 `gen-secrets.sh` 產生。
- **不靜默回退。** 沒有宣告支援開環喚醒的運行時會回傳明確的不支援錯誤，而不是悄悄換個地方執行。
- **先取得同意。** 渠道未獲同意前，不會向該渠道傳送任何內容。
- **靜默時段。** 落在靜默時段內的喚醒會順延到時段結束。
- **續期、列出與取消。** 跟進按租戶列出；正在喚醒的那一條不能取消。
- **不是 cron。** 重複性的工作走持久化的排程。

詳見 [`docs/acceptance.zh-TW.md#開環`](./docs/acceptance.zh-TW.md#開環)（OL-01 至 OL-07）與 [`docs/capabilities.zh-TW.md#開環`](./docs/capabilities.zh-TW.md#開環)。

## 非同步 Actor 模式

每次 AI 代理執行都是一個 actor，為一個工作階段非同步承接工作。

- **每個工作階段一個工作者。** 第二則訊息會等待，或進入工作階段信箱，而不會再起一個相互競爭的工作者。
- **串流與檢查點。** 回覆以分塊串流到達；長任務與排程任務在啟用後可從持久檢查點恢復。
- **頻外核准。** 受監督的工具呼叫會等待人工核准，核准走獨立通道並使用獨立權杖（`INTERNAL_APPROVAL_RESOLVE_TOKEN`）。執行中的 AI 代理無法自我核准。
- **簽章的 AI 代理間委派（A2A）。** 每個委派權杖按輪簽發，綁定使用者、租戶、來源 AI 代理、工作階段與跳數深度，並用部署內的 `A2A_DELEGATION_SIGNING_KEY`（HMAC 共用密鑰）簽章。呼叫方自帶的權杖會被剝除，使用者憑證不會被複製給被呼叫方。委派可到達[兄弟 AI 代理](#同一使用者的-ai-代理協作)與外部 A2A AI 代理，且始終限於同一使用者。
- **子 AI 代理、排程與預算。** 父 AI 代理可把一部分工作交給擁有獨立工作區的子 AI 代理；cron 任務跑在 Restate 上，重啟不遺失；每次執行都會在迭代、token 或成本上限處停下。

詳見 [`docs/capabilities.zh-TW.md#非同步-actor-模式`](./docs/capabilities.zh-TW.md#非同步-actor-模式) 與 [`docs/acceptance.zh-TW.md#非同步-actor`](./docs/acceptance.zh-TW.md#非同步-actor)。

## E-mail Reloop：AI 代理信箱渠道

選用的 `email-connector` 以**自建 Reloop** 為基礎，在一個已驗證的寄件網域上，為每個 `(tenant, user, agent)` 提供獨立信箱（**綁定模型 A**：每個租戶同一時間最多綁定一個寄件地址）。

- 收件透過 **HMAC 簽章的 Reloop webhook** 抵達，並在該郵件討論串中交給 AI 代理。
- 外寄回覆經 FinHub delivery 從你們已驗證的網域寄出。
- 全部運行在你們自己的基礎設施上。連接器預設關閉，停掉它也不會停掉網頁對話。

部署、DNS 與驗證見 [`docs/operations/email-channel.zh-TW.md`](./docs/operations/email-channel.zh-TW.md)。

## 自我監控與受監督自癒

FinHub 支援在你們自己的伺服器上自我監控。監控堆疊是選用的：重用你們既有的 Prometheus，或隨發佈套件部署 Prometheus、Alertmanager 與 Grafana。

- **指標與告警。** 重用你們的 Prometheus（路徑 A），或部署 Prometheus、Alertmanager 與 Grafana（路徑 B）。告警包括 `FinHubFinOpsAdapterProbeFailed` 與 `FinHubFinOpsCapabilityRegression`。見 [`docs/operations/monitoring.zh-TW.md`](./docs/operations/monitoring.zh-TW.md)。
- **診斷。** 發佈套件中的 `doctor.sh` 在每次啟動與升級後檢查整套服務。
- **事件路由。** Slack、飛書、SMTP 郵件、釘釘、企業微信或通用 JSON webhook。見 [`docs/operations/finops-notifications.zh-TW.md`](./docs/operations/finops-notifications.zh-TW.md)。
- **`finops-staff`。** 接收 Alertmanager webhook 並診斷，執行**經人工核准、在允許清單內**的修復，例如 `log_rotate`、`fleet_restart` 與 `fleet_set_desired_replicas`。策略預設 `readonly`；自動執行與閉環保持關閉（`FINOPS_STAFF_AUTO_ACT_DISABLED=true`、`FINOPS_STAFF_CLOSED_LOOP_ENABLED=false`）。停掉它也不會停掉對話。見 [`docs/operations/finops-staff.zh-TW.md`](./docs/operations/finops-staff.zh-TW.md)。

## 蜜標：誘餌憑證

**當 AI 代理去了不該去的地方，誘餌會告訴你。** 蜜標是選用的誘餌憑證。FinSafe 把標準誘餌投放在 AI 代理能觸及的位置；一旦誘餌出現在模型即將讀取的內容中，已接入的掃描器按租戶模式回應：

| 模式 | 結果 |
|------|------|
| `shadow` | 記錄觸發，執行繼續。 |
| `alert` | 記錄觸發並發出告警。 |
| `deny` | 在該掃描器中停止執行；該工作階段之後的輪次可能被阻擋。 |

蜜標隨附時為**關閉**（`enabled: false`、`tenants: {}`），按部署與租戶啟用。先用 `shadow` 或 `alert`，複核誤報後再用 `deny`。它是在 FinSafe 隔離之上的額外一層：不會阻擋讀取本身，也發現不了從未碰到誘餌的 AI 代理。請按 [`docs/operations/honeytokens.zh-TW.md`](./docs/operations/honeytokens.zh-TW.md) 以及[設定](./skills/finhub-honeytokens-setup/SKILL.md)與[驗證](./skills/finhub-honeytokens-verify/SKILL.md)技能操作。該指南同時註明發佈前提：把 FinHub 簽發的 bundle 交付到掃描器，需要等 FinHub 發佈版本提供主機端 bundle 指令。

## 更多企業級能力

- **預設即治理與安全。** 租戶感知的身分，含平台、租戶與審核員角色；任務授權與獨立通道核准；並行、速率、token 與成本上限；急停；資料庫拒絕修改、拒絕刪除的一次寫入對話紀錄；伺服器端運行時預設由 FinSafe 隔離；以及選用的[蜜標](#蜜標誘餌憑證)。
- **更安全的模型輸入與紀錄。** 來自工具與網頁的不可信內容在進入模型前被標記為不可信；工具輸出與稽核行中的密鑰在儲存前遮罩；語意與情節記憶限定在租戶與使用者之內；對外 HTTP 遵守網域允許清單。見 [`docs/platform.zh-TW.md#可以講給採購聽的安全`](./docs/platform.zh-TW.md#可以講給採購聽的安全)。
- **你們的模型，你們的目錄。** 模型目錄存放在你們自己的資料庫裡，可混用提供方（包括自建模型），使用者可按對話選擇模型。見 [`docs/platform.zh-TW.md#團隊為什麼選它`](./docs/platform.zh-TW.md#團隊為什麼選它)。
- **OWASP 掃描的技能與 FinSkills Hub。** 每個技能安裝前都會掃描，發現按 OWASP Agentic Skills Top 10 歸類，之後是人工審核關卡、隔離、版本差異與回滾。可接入私有掃描器而無需 fork；AGPL 掃描器預設不載入，除非你明確允許。見 [`docs/capabilities.zh-TW.md#技能範本與工具`](./docs/capabilities.zh-TW.md#技能範本與工具)。
- **豐富的互動輪次。** MCP-UI 卡片在討論串內呈現；請求有歧義時，AI 代理會在同一輪提出最多八個選項的選擇題；AI 代理寫出的檔案以下載卡片返回。見 [`docs/platform.zh-TW.md#使用者`](./docs/platform.zh-TW.md#使用者)。
- **多渠道觸達。** 網頁與 AG-UI、`/mobile/` 行動網頁、收件匣與推播、飛書/Lark、釘釘、企業微信、Reloop 郵件，以及簽章的 A2A。見 [`docs/platform.zh-TW.md#渠道`](./docs/platform.zh-TW.md#渠道)。
- **白標與自主部署。** 你們的品牌與人設包，Docker Compose 與 Helm，離線與實體隔離安裝，以及 [`skills/`](./skills/) 中可直接使用的程式開發 AI 代理部署技能。見 [`docs/platform.zh-TW.md#按你們的方式部署`](./docs/platform.zh-TW.md#按你們的方式部署)。

## 架構

<p align="center">
  <img src="./docs/assets/finhub-architecture.svg" alt="FinHub 架構：團隊使用 FinHub 對話；治理與 Super Agent 工作層位於運行時適配器之上，適配器連接 FinClaw 以及 Hermes、Codex、DSH、pi-agent 插槽；FinSafe 與 FinGuard 守護執行與企業動作" width="100%">
</p>

團隊透過網頁、行動端、郵件與 IM 使用 FinHub 對話。FinHub 治理決定誰可以執行什麼；Super Agent 工作層組織工作；運行時適配器把工作交給 FinClaw 或其他框架。伺服器端運行時在 **FinSafe** 單元內執行；接入 **FinGuard** 後，由它決定每一次企業系統寫入。維運視角見 [`docs/capabilities.zh-TW.md#各層怎麼擺`](./docs/capabilities.zh-TW.md#各層怎麼擺)。

## 白標與品牌

<p align="center">
  <img src="./docs/assets/live-finhub-login.webp" alt="FinHub 白標登入頁與人設卡片" width="88%">
</p>

FinHub 便於在本地自訂。產品名、登入主文案、Logo 與人設包都屬於你們，Docker 與 Kubernetes 皆適用。種子放在本儲存庫（[`branding/`](./branding/)、[`persona-templates.json`](./persona-templates.json)）；日常修改在管理端完成。用 [`skills/finhub-brand/SKILL.md`](./skills/finhub-brand/SKILL.md) 驗證品牌並產生靜態登入預覽；產生的預覽位於 [`artifacts/brand-preview/`](./artifacts/brand-preview/)。指南：[`docs/customize.zh-TW.md`](./docs/customize.zh-TW.md) 與 [`docs/admin-and-whitelabel.zh-TW.md`](./docs/admin-and-whitelabel.zh-TW.md)。

---

## 延伸閱讀

- 面向使用者與管理員的產品導覽：[`docs/platform.zh-TW.md`](./docs/platform.zh-TW.md)（另有 [English](./docs/platform.md)、[简体中文](./docs/platform.zh-CN.md)）
- 維運功能目錄與預設值：[`docs/capabilities.zh-TW.md`](./docs/capabilities.zh-TW.md)（另有 [English](./docs/capabilities.md)、[简体中文](./docs/capabilities.zh-CN.md)）
- 白標部署驗收表：[`docs/acceptance.zh-TW.md`](./docs/acceptance.zh-TW.md)（另有 [English](./docs/acceptance.md)、[简体中文](./docs/acceptance.zh-CN.md)）
- 產品頁：[finaios.ai 上的 FinHub](https://finaios.ai/zh-hant/products/finhub/)

**FinHub** 是對客戶展示的產品名稱。上游離線發佈套件中的映像或 compose 名稱仍可能使用 `chatkit`，這是預期行為。

## 快速開始

**程式開發 AI 代理** — 從 [`AGENTS.md`](./AGENTS.md) 開始（技能順序、tarball 相依、密鑰規則），然後載入 [`skills/finhub-deploy/SKILL.md`](./skills/finhub-deploy/SKILL.md)。供人閱讀的部署流程：[`docs/agent-deploy-runbook.zh-TW.md`](./docs/agent-deploy-runbook.zh-TW.md)。

1. **前置條件** — Docker Engine + Compose v2；供應商提供的 manifest、bundle、架構與受信金鑰，供 `./scripts/release/finhub-install-bundle.sh` 使用；供應商 `DEPLOYMENT_LICENSE_KEY`、`DEPLOYMENT_LICENSE_CIPHER` 與 `LLM_API_KEY`。本儲存庫不產生這些值。
2. **克隆** — `git clone https://github.com/finogeeks/finhub-whitelabel`（或將本儲存庫用作 GitHub 範本）。
3. **自訂** — 參閱 [`docs/customize.zh-TW.md`](./docs/customize.zh-TW.md)。
   - 產品文案 + 認證介面 → [`branding/platform-settings.json`](./branding/platform-settings.json)
   - Logo → [`branding/assets/`](./branding/assets/)
   - 人設入門包 → [`persona-templates.json`](./persona-templates.json)
   - 主機 / TLS → [`deploy/compose/`](./deploy/compose/) 或 [`deploy/helm/`](./deploy/helm/)
4. **驗證與預覽** — `./scripts/validate-artifacts.sh`（無需網路）；選用品牌預覽見 [`skills/finhub-brand/SKILL.md`](./skills/finhub-brand/SKILL.md)。
5. **公開入口** — 在已解壓的發佈目錄中（manifest、bundle、arch、trusted keys）：

   ```bash
   ./scripts/release/finhub-install-bundle.sh \
     --manifest <manifest> \
     --bundle <bundle> \
     --arch amd64 \
     --trusted-keys <trusted-keys>
   ```

   `--arch` 為 `amd64` 或 `arm64`。受信金鑰來自供應商，不從 bundle 內部取出。
6. **啟動** — 唯一啟動指令是 `./scripts/fleet.sh up -d`，順序為 `init-env.sh`、`gen-secrets.sh`、供應商授權與 `LLM_API_KEY`、`preflight-env.sh`、`load-images.sh`。AI 代理在 `DEPLOYMENT_LICENSE_KEY`、`DEPLOYMENT_LICENSE_CIPHER`、`LLM_API_KEY` 齊備前停下，然後從 `preflight-env.sh` 繼續。見 [`skills/finhub-deploy/SKILL.md`](./skills/finhub-deploy/SKILL.md)。
7. **品牌** — `./scripts/doctor.sh` 乾淨之後：`./scripts/apply-whitelabel.sh "$WL_REPO"`（品牌掛載、人設同步、管理員引導、platform-settings PUT、Logo 上傳）。
8. **驗收** — [`skills/finhub-verify/SKILL.md`](./skills/finhub-verify/SKILL.md) 按 Pass / Fail / N/A 給 [`docs/acceptance.zh-TW.md`](./docs/acceptance.zh-TW.md) 的每一列核心打分。

首次安裝細節：[`docs/operations/install.zh-TW.md`](./docs/operations/install.zh-TW.md)。環境變數：[`docs/operations/env-reference.zh-TW.md`](./docs/operations/env-reference.zh-TW.md)。升級、備份與拆除：[`docs/operations/day-2-ops.zh-TW.md`](./docs/operations/day-2-ops.zh-TW.md)。部署後檢查：[`docs/smoke-checklist.zh-TW.md`](./docs/smoke-checklist.zh-TW.md)。

## 儲存庫結構

```
README.md
AGENTS.md                      # 程式開發 AI 代理入口（技能順序 + tarball 相依）
branding/
  platform-settings.json       # Option B 認證 / 產品介面種子
  theme-tokens.json            # 僅設計來源 (_consumed_by_chatkit: false)
  assets/                      # 你們的標誌、字標、favicon、OG
  README.md
persona-templates.json         # 人設入門包（固定 + 一次性替換）
deploy/
  compose/                     # 掛載、PERSONA_TEMPLATE_CONFIG_PATH、同步 profile
  helm/                        # values + ConfigMap 範本
  monitoring/                  # Prometheus / Alertmanager / Grafana 片段
  oauth-provider.env.example   # 僅按需啟用的 OAuth
docs/
  assets/                      # README 動圖、MP4、架構圖與產品視覺
  platform.zh-TW.md            # 產品導覽（en / zh-CN / zh-TW）
  acceptance.zh-TW.md          # 部署驗收表（en / zh-CN / zh-TW）
  capabilities.zh-TW.md        # 維運功能目錄（en / zh-CN / zh-TW）
  agent-deploy-runbook.zh-TW.md # 從零到運行（en / zh-CN / zh-TW）
  operations/
    install.zh-TW.md           # bundle → 授權停頓 → fleet.sh up -d → apply-whitelabel
    env-reference.zh-TW.md     # 自動產生與人工提供的密鑰
    email-channel.zh-TW.md     # 選用 Reloop 郵件渠道（預設關閉）
    monitoring.zh-TW.md        # 選用 Prometheus / Alertmanager / Grafana
    finops-staff.zh-TW.md      # 選用受監督自癒
    finops-notifications.zh-TW.md # 告警渠道
    day-2-ops.zh-TW.md         # 升級、備份、拆除
    honeytokens.zh-TW.md       # 選用蜜標 + 掃描器（預設關閉）
  persona-pack-pin.zh-TW.md
  admin-and-whitelabel.zh-TW.md # 管理端 Logo/文案、預置技能與種子的邊界
  customize.zh-TW.md
  smoke-checklist.zh-TW.md
  brand-preview.md             # 部署後截圖比對
skills/
  finhub-deploy/SKILL.md       # 本儲存庫的主要 AI 代理入口
  finhub-verify/SKILL.md       # docs/acceptance.md 的核心列
  finhub-monitoring/SKILL.md   # 選用指標 + finops-staff 接線
  finhub-honeytokens-setup/SKILL.md
  finhub-honeytokens-verify/SKILL.md
  finhub-brand/SKILL.md        # 品牌驗證 + 靜態登入預覽
scripts/
  validate-artifacts.sh        # 檔案存在 + JSON + 品牌驗證
  validate-branding.py
  preview-login.py
  capture-preview-screenshots.py
tests/                         # 品牌驗證器的 pytest
artifacts/
  brand-preview/               # 產生的預覽 HTML + PNG（產生後提交）
```

## 參考部署

已完成 FinHub 外觀的線上執行個體：[finhub.finaios.ai](https://finhub.finaios.ai)（Finogeeks 參考範例 — 並非您 fork 的必選主機名）。產品頁：[finaios.ai 上的 FinHub](https://finaios.ai/zh-hant/products/finhub/)。

## 管理端與本儲存庫

白標部署之後，管理端仍可改 Logo、文案，並使用**同步預置技能**。種子 PUT 只寫入產品名和登入主文案，不會替換技能目錄，也不會清掉已上傳的 Logo。見 [`docs/admin-and-whitelabel.zh-TW.md`](./docs/admin-and-whitelabel.zh-TW.md)。

## Pack 同步（摘要）

人設 **replace** 使用**離線發佈**映像內的 `/app/bin/sync-platform-persona-templates` — 本儲存庫不重新實作該邏輯。`./scripts/doctor.sh` 乾淨之後，`./scripts/apply-whitelabel.sh "$WL_REPO"` 會固定 pack 並執行該同步。含義見 [`docs/persona-pack-pin.zh-TW.md`](./docs/persona-pack-pin.zh-TW.md)。

## 本儲存庫不包含

- 不在上游 `chatkit-web` 或 `chatkit-middleware` 映像內的 FinHub 命名修補
- 部署設定中無必需的 `finhub.finaios.ai` 主機預設值
- 無應用程式原始碼 — 僅種子、掛載與部署覆寫層
- 無離線映像與捆綁腳本（`finhub-install-bundle.sh`、`init-env.sh`、`gen-secrets.sh`、`preflight-env.sh`、`load-images.sh`、`fleet.sh`、`doctor.sh`、`apply-whitelabel.sh`）— 見供應商發佈套件與 [`AGENTS.md`](./AGENTS.md)

## Finogeeks 線上邊緣服務

finai-os-site（[finaios.ai](https://finaios.ai/zh-hant/products/finhub/) 上的產品站）和 finaios-embed（[embed.finaios.ai](https://embed.finaios.ai/)）是由 Finogeeks 營運的線上邊緣服務。它們不屬於這份地端下載。克隆本範本並執行離線發佈套件不會部署該站點或該嵌入 Worker。

## 支援路徑

在此自訂製品 → 在已解壓的發佈目錄執行 `./scripts/release/finhub-install-bundle.sh` → [`docs/operations/install.zh-TW.md`](./docs/operations/install.zh-TW.md) 中的啟動順序 → `./scripts/apply-whitelabel.sh` → [`skills/finhub-verify`](./skills/finhub-verify/SKILL.md)。選用 finops-staff 預設關閉（[`docs/operations/finops-staff.zh-TW.md`](./docs/operations/finops-staff.zh-TW.md)）。除非明確要求，OAuth 保持關閉（[`deploy/oauth-provider.env.example`](./deploy/oauth-provider.env.example)）。
