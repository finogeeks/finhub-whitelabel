[English](./env-reference.md) | [简体中文](./env-reference.zh-CN.md) | [繁體中文](./env-reference.zh-TW.md)

# 環境變數參考

發佈套件提供 `.env.example`。經 `init-env.sh` 複製為 `.env`。**切勿**將真實取值提交到 git 或貼在工單單裡。

圖例：**自動** = `gen-secrets.sh` 或 `init-env.sh` 在預留/空值時填入；**人工** = 維運；**機密** = 依憑證保管；**選用** = 預檢不要求必填。

## 引導流程

| 步驟 | 腳本 | 作用 |
|------|------|------|
| 1 | `init-env.sh` | `.env`、JWT PEM 檔案、缺失時的 A2A 金鑰、艦隊 URL 修正 |
| 2 | `gen-secrets.sh` | `.env` 中的機器密鑰 |
| 3 | 維運 | 授權、LLM、registry、公網 URL |
| 4 | `preflight-env.sh` | 仍有預留字或授權缺失則失敗；在 `<MIN_FEATURES_YAML_RELEASE>`+ 上還會拒絕無效 `AUTH_MODE` 與未知/損壞的 `config/features.yaml` 鍵，並在 `oidc` 時發出警告 |

## 自動產生（`gen-secrets.sh`）

僅在值為空、已知開發預留字或長度不足時替換（規則見發佈套件 `env-secrets.ts`）：

| 變數 | 機密 | 說明 |
|----------|--------|-------|
| `VERIFY_CODE_SECRET` | 是 | 至少 32 位元組 |
| `INTERNAL_SERVICE_TOKEN` | 是 | 與艦隊內部 API 共用；finops-staff 存取 claw-fleet-manager |
| `OPEN_LOOP_WAKE_JWT_SECRET` | 是 | 至少 32 字元 |
| `FINSAFE_AUTH_TOKEN` | 是 | |
| `USER_SECRETS_KEK` | 是 | base64 32 位元組 KEK |
| `OIDC_STATE_COOKIE_SECRET` | 是 | |
| `SESSION_COOKIE_SECRET` | 是 | |
| `INTERNAL_APPROVAL_RESOLVE_TOKEN` | 是 | 空則產生 |
| `AI_INFRA_RS_CRON_INTERNAL_TOKEN` | 是 | 空則鏡像 `INTERNAL_SERVICE_TOKEN` |
| `SERVICE_API_KEYS` | 是 | 替換開發預留對應 |
| `A2A_DELEGATION_SIGNING_KEY` | 是 | `init-env.sh` / `fleet.sh` 亦會保證（≥32 位元組；既有則保留） |
| `FINOPS_STAFF_GENERIC_WEBHOOK_HMAC_SECRET` | 是 | 僅當 `.env` 中存在該鍵且值為空 |

**選用 finops 權杖**（僅當 `.env` 中**存在**該鍵時產生，含取消註解的 `KEY=` 存根）：

| 變數 | 機密 |
|----------|--------|
| `FINOPS_STAFF_ALERT_WEBHOOK_TOKEN` | 是 |
| `FINOPS_STAFF_INTERNAL_API_TOKEN` | 是 |
| `FINOPS_STAFF_APPROVAL_WEBHOOK_TOKEN` | 是 |

`gen-secrets` 完成後標準輸出可能列出 `Optional finops filled: …`（**僅名稱**）。

## 自動產生（`init-env.sh`，非 gen-secrets）

| 項 | 機密 | 說明 |
|------|--------|-------|
| `JWT_PRIVATE_KEY`、`JWT_PUBLIC_KEY`、`IDP_PUBLIC_KEY` | 是 | 自 `identity-service/keys/` PEM 寫入 `.env` |
| Hermes 預設項 | 否 | 如缺失時 `FINSAFE_SKIP_LOCAL_SERVER=0`、`HERMES_EXECUTION_POSTURE=confined` |

## 必須人工

| 變數 | 機密 | 說明 |
|----------|--------|-------|
| `DEPLOYMENT_LICENSE_KEY` | 是 | 預設發佈套件內建（上方有 `# deployment-license-source=bundled` 註解）— 不產生 |
| `DEPLOYMENT_LICENSE_CIPHER` | 是 | 與 KEY 同源 — 不產生 |

授權缺失或無效 → identity-service 拒絕啟動。

## 生產常見（人工）

| 變數 | 機密 | 預檢 |
|----------|--------|-----------|
| `LLM_API_KEY` | 否 | 可選（管理端模型金鑰或 `.env`；安裝時可空） |
| `CHATKIT_REGISTRY`、`CHATKIT_VERSION` | 否 | 拉取映像 |
| `APP_URL`、Cookie 網域 | 否 | 瀏覽器公網 URL |
| `ADMIN_EMAILS` | 否 | 初始管理員 |

## 選用人工（整合）

| 變數 | 機密 | 場景 |
|----------|--------|------|
| `TURNSTILE_SECRET`、`TURNSTILE_HOSTNAMES`、`TURNSTILE_SITEKEY` | 是（密鑰） | 公網註冊 |
| `FINOPS_STAFF_SLACK_WEBHOOK_URL` | 是 | Slack 通知 |
| `FINOPS_STAFF_NOTIFY_MIN_SEVERITY` | 否 | 通知門檻：`info`、`warning` 或 `critical`（預設 `warning`；無效或空 → `warning`）— 見 [finops-notifications](./finops-notifications.zh-TW.md) |
| 各通道 URL/密碼 | 是 | 見 [finops-notifications](./finops-notifications.zh-TW.md) — 除上文 HMAC 外不由 gen-secrets 產生 |

## 選用郵件渠道（Reloop）

預設關閉（Compose：`docker-compose.prod.yml` 的 `email` profile；Helm：`services.email-connector.enabled: false`）。完整部署見 [郵件渠道](./email-channel.zh-TW.md)。

**email-connector** 容器：

| 變數 | 密鑰？ | 必填 |
|------|--------|------|
| `DATABASE_URL` | 是 | 是（`?schema=email`） |
| `PORT` | 否 | 預設 `26464` |
| `ORCHESTRATOR_URL` | 否 | 是 |
| `IDENTITY_SERVICE_URL` | 否 | 是 |
| `INTERNAL_SERVICE_TOKEN` | 是 | 是（上文自動產生） |
| `EMAIL_CONNECTOR_TENANT_ID` | 否 | 選用 |

connector 上僅 dev：`RELOOP_*`、`EMAIL_CONNECTOR_AGENT_MAILBOX_DOMAIN`、`EMAIL_CONNECTOR_*` 別名（生產用 Admin）。

**對等服務**（**orchestrator 不設定** `EMAIL_CONNECTOR_URL`）：

| 服務 | 變數 | Compose | Helm |
|------|------|---------|------|
| identity-service | `EMAIL_CONNECTOR_URL` | 維運在 `.env` 設 `http://chatkit-email-connector:26464`；重啟服務 | `services.email-connector.enabled: true` 時 chart 注入 `http://email-connector:26464`；關閉時省略 |
| delivery | `EMAIL_CONNECTOR_URL`、選用 `CONFIG_EMAIL_CONNECTOR_URL` | 維運在 `.env` 設定；重啟服務 | connector 啟用時 chart 注入兩 URL；關閉時省略 |

**勿**在 Helm `servicesEnv` 中手動設定對端 `EMAIL_CONNECTOR_*` — 由 chart 在啟用 connector 時寫入。

**Admin** → 渠道 → 郵件：`reloop_api_key`、`webhook_secret`、`domain_id`、`agent_mailbox_domain`、`api_base_url`（GET/PUT 遮罩）。

## 功能開關與 Durable 執行（`config/features.yaml` + `.env`）

> **最低發佈版本：** `config/features.yaml` 自 FinHub 離線發佈版 **`<MIN_FEATURES_YAML_RELEASE>`** 起支援（見 [`docs/tarball.md`](../tarball.md)）。`1.1.36` / `1.1.37` 等更早版本**不**包含也不讀取 `config/features.yaml`，請繼續透過 `.env`（Compose）或 `servicesEnv`（Helm）控制開關。

在 **`<MIN_FEATURES_YAML_RELEASE>`+** 版本中，共享執行時 rollout 與 operator 開關統一由 **`config/features.yaml`** 管理（參考範本：[`deploy/features.yaml.example`](../../deploy/features.yaml.example)）。在 Compose 上**不要**向 `.env` 寫入非空預設開關值 — 否則會鎖定為 `source: "env"`（`locked_by_env: true`）並遮蔽 YAML。在 **Helm** 上，映像已內建發佈套件的 `config/features.yaml` 預設值（保持 `configBundle.enabled: false`）；Helm 修改開關的唯一支援方式是在站點 values 檔案的 **`servicesEnv.<service>`** 下覆寫該環境變數（沿用預設值的開關省略即可；見 [`deploy/helm/README.zh-TW.md`](../../deploy/helm/README.zh-TW.md)）。

- **優先順序：** 顯式非空 env 覆寫 **>** `config/dev.yaml`（僅本機開發 `NODE_ENV !== "production"`）**>** `config/features.yaml` **>** 舊版單服務 YAML 回退 **>** 程式碼預設值。
- **YAML 1.1 引號規則：** YAML 中 `"off"`、`"on"`、`"yes"`、`"no"` 列舉字串必須加雙引號。
- **`config/services.yaml` 邊界：** `features.honeytokens` 與 `features.auth_fabric`（`enabled`、`mode`、`enforcement_proxy_enabled`）保留在 `config/services.yaml`。
- **白標 Compose（`apply-whitelabel.sh`）：** 將 `durable-execution`（與 `readonly` 模式的 `finops-staff`）合併入 `FLEET_COMPOSE_PROFILES`，在 `${DEPLOY_ROOT}/config/features.yaml` 的 `rollout.durable_execution:` 下方寫入 `# whitelabel-defaults-applied: durable_execution` 並將無行內註解的 `managed_admission: false` / `dp_chat_start: false` 翻為 `true`（除非 `.env` 顯式關閉 `=0`/`false`/`no`/`off`），並在未設定時向 `.env` 寫入 Rust FinClaw 所需的 `AI_INFRA_RS_DURABILITY_D1=1`。白標站點上 `dp_chat_start: true` 仍對 ag-ui-server、durable-execution 與 identity-service 生效；orchestrator 會忽略 `config/features.yaml` 與共用 `.env` 中的該開關。已啟用 Host MCP 與輪次上下文綁定；本版本中 orchestrator 對話輪次路由提示預設維持關閉。在 YAML 中關閉時請保留 `# whitelabel-defaults-applied: durable_execution` 標記，防止重複執行重新打開。見 [`deploy/durable-execution.env.example`](../../deploy/durable-execution.env.example)。Helm durable-execution 工作負載：**不在本範本內**（Phase 1 僅 Compose）。
- **離線升級（`upgrade-env.sh` + `upgrade-offline-release.sh`）：** 僅在正規化值與最終生效的 `config/features.yaml` 一致時清理 `.env` 中未改動的舊版預設開關列（輸出 `MIGRATE_FLAG <KEY>`）；對非預設值的已退役變數輸出 `RETIRED_FLAG <KEY> -> <replacement>`；**絕不清理** `DURABLE_EXECUTION_MANAGED_ADMISSION`、`DURABLE_EXECUTION_DP_CHAT_START`、`FINCLAW_GUEST_FLAT_WORKSPACE` 與 `PLATFORM_POOL_ISOLATION_READY`。`upgrade-offline-release.sh` 會依據 `config/.features.yaml.shipped` 對 `config/features.yaml` 做三方合併：未改動的預設值採納新版本預設（`UPDATE_DEFAULT`），客戶修改連同 `# whitelabel-defaults-applied: durable_execution` 標記一併保留（`CARRY_FEATURE`），再次執行升級時保留升級後的修改（`KEEP_TARGET_EDIT`）。若無法讀取 `config/.features.yaml.shipped`，合併會輸出 `WARN_BASELINE_UNREADABLE`，且不會採納新預設值。升級會註解掉不是 `mixed` 的 `AUTH_MODE` 列以及 `AGENT_MODE=emulated`，並匹配 `export` 與列首空白形式，因為這些列原先無效（輸出 `COMMENTED_INERT_FLAG`）；`doctor.sh` 會重複這兩條警告。`AUTH_MODE=local` 也會被註解掉，站點維持 `mixed`，與 `main` 相同。若站點確實使用 OIDC，請在升級後取消 `AUTH_MODE=oidc` 的註解；若確實使用 emulated agent，請取消 `AGENT_MODE=emulated` 的註解。除非有意改為僅本機登入，否則請保持 `AUTH_MODE=local` 為註解狀態。`doctor.sh` 會查詢 `identity.identity_providers` 中是否存在已啟用的 OIDC 提供方，找到時不再發出崩潰循環警告；若無法檢查資料庫，該警告為條件性提示。舊的按服務 YAML 按打包後的發佈 Compose 以及 `main` 當時的完整優先順序遷移：只有該部署真正把變數傳進行程時，非空的舊 `.env` 才算行程環境；否則看該部署注入的非空 Compose/Helm 預設值；然後是該服務掛載且當時會讀取的舊 YAML；最後是預設值。打包後的 override 把整個 `./config` 掛進 ag-ui-server、identity-service、skill-service 和 persona-service。讀者不一致時，共用 `config/features.yaml` 保持未見過該檔案的服務的 `main` 值，升級會寫入按服務的 `CHATKIT_PIN_<SERVICE>_<ENV>`（`PIN_SERVICE_ENV`）。文件中的環境變數優先於 `CHATKIT_PIN_*`；修改 `config/features.yaml` 不會蓋過 pin。要改用共用值，刪除對應的 pin 列。其他舊 Compose 曾忽略、現已生效的 `.env` 列（`PUBLIC_REGISTRATION_ENABLED`、`CONVERSATION_LEASE_MODE`、`CONVERSATION_STORE_MULTI_TENANT`、`SESSION_RUNTIME_SWITCH`、`CLAW_CONTRACT_HANDSHAKE`）仍輸出 `NEWLY_ACTIVE_FLAG`。修改 `config/features.yaml` 後，請用 `./scripts/fleet.sh up -d --force-recreate` 重建整個堆疊。**從舊版升級的白標站點：** 早於 `features.yaml` 的舊版站點在 `.env` 中已有 `DURABLE_EXECUTION_MANAGED_ADMISSION=1` 和 `DURABLE_EXECUTION_DP_CHAT_START=1`（`upgrade-env.sh` 刻意保留）；由於 `.env` 優先於 `config/features.yaml`，在從 `.env` 刪除這兩列（交回 YAML 管理並恢復 `source: "yaml"`）或改為 `0` 之前，YAML 中的 `false` 不會生效。

### Compose profile 與 rollout 開關

| 變數（應急 `.env` 覆寫） | `config/features.yaml` 路徑 | 機密 | 說明 |
|--------------------------|-----------------------------|------|------|
| `FLEET_COMPOSE_PROFILES` | *（僅 env）* | 否 | 逗號分隔 profile；協調器堆疊須含 `durable-execution` |
| `DURABLE_EXECUTION_MANAGED_ADMISSION` | `rollout.durable_execution.managed_admission` | 否 | G1/G2 託管准入主閘門（`apply-whitelabel.sh` 後為 `true`；`.env` 顯式 `=0` 或 YAML 帶 `# whitelabel-defaults-applied: durable_execution` 標記的 `false` 在升級/重跑後保留） |
| `DURABLE_EXECUTION_DP_CHAT_START` | `rollout.durable_execution.dp_chat_start` | 否 | G3（`chat-background-v1`；`apply-whitelabel.sh` 後為 `true`）。對 ag-ui-server、durable-execution 與 identity-service 生效。orchestrator 會忽略 `config/features.yaml` 與共用 `.env` 中的該列。已啟用 Host MCP 與輪次上下文綁定；本版本中 orchestrator 對話輪次路由提示預設維持關閉。`.env` 顯式 `=0` 或 YAML 帶 `# whitelabel-defaults-applied: durable_execution` 標記的 `false` 在升級/重跑後保留 |
| `OPEN_LOOP_PUBLICATION_EFFECT_KEYS` | `rollout.open_loop.publication_effect_keys` | 否 | G4 OpenLoop publication effect keys（預設 `false`） |
| `OPEN_LOOP_DURABLE_OUTBOX_HANDOFF` | `rollout.open_loop.durable_outbox_handoff` | 否 | G4 OpenLoop durable outbox handoff — outbox 消費者接線前維持 `false` |
| `A2A_GATEWAY_DELEGATED_TASK_CONTROL` | `rollout.a2a_gateway.delegated_task_control` | 否 | G4 A2A 委派任務控制；開啟時須設 `A2A_DELEGATED_TASK_STORE_PATH` |
| `A2A_DELEGATED_TASK_STORE_PATH` | *（僅 env）* | 否 | A2A 委派控制開啟時的部署主機持久化檔案路徑 |
| `RESTATE_CRON_CUTOVER_PROTOCOL` | `rollout.claw_fleet.restate_cron_cutover_protocol` | 否 | **僅部署** — claw-fleet-manager cron 切換，非 Admin 執行時開關 |
| `AI_INFRA_RS_DURABILITY_D1` / `D2` / `D3` | `rollout.finclaw.durability_d1` / `d2` / `d3` | 否 | Rust FinClaw 持久性閘門（讀 env；`apply-whitelabel.sh` 設 `D1=1`，`D2`/`D3` 維持關） |
| `CONVERSATION_LEASE_MODE` | `rollout.conversation_lease_mode` | 否 | M1 工作階段租約模式：`"off"` \| `"log_only"` \| `"enforce"`（預設 `"off"`；`"enforce"` 對重疊對話輪次傳回 HTTP 409 並延後重疊喚醒） |
| `SESSION_RUNTIME_SWITCH` | `rollout.conversation_store.session_runtime_switch` | 否 | 多運行時工作階段切換（預設 `false`） |

### 關鍵 `operator` 開關（唯一資料來源：`config/features.yaml`）

| 變數（覆寫） | `config/features.yaml` 路徑 | 預設值 | 說明 |
|--------------|-----------------------------|--------|------|
| `PROACTIVE_SUPER_AGENT_ENABLED` | `operator.proactive_super_agent.enabled` | `true` | 唯一主動式總開關 |
| `OPEN_LOOP_WAKE_WORKER` | `operator.open_loop.wake_worker_enabled` | `true` | 控制喚醒輪詢迴圈，同時保留 OpenLoop HTTP 路由 |
| `FINCLAW_GUEST_FLAT_WORKSPACE` | `operator.claw_fleet.finclaw_guest_flat_workspace` | `false` | 豁免執行時固定值：FinClaw/Hermes 切換二進位預設值前，Compose/Helm 仍向 claw 運行時注入 `=1` |
| `PLATFORM_POOL_ISOLATION_READY` | `operator.identity.platform_pool_isolation_ready` | `false` | YAML 維持 `false` 使未啟用的 K8s 叢集平台池複本為 `0`；Compose 透過 `init-env.sh` 與 Compose 檔案預設值（`${PLATFORM_POOL_ISOLATION_READY:-1}`）共同啟用 |
| `CONVERSATION_STORE_MULTI_TENANT` | `operator.conversation_store.multi_tenant` | `false` | 本機開發與 Compose 預設單租戶（與 `main` 一致）；Kubernetes/Helm 透過 `values.generated.yaml` 設為 `CONVERSATION_STORE_MULTI_TENANT=true` |
| `MCP_UI_REQUIRE_MCP_SERVERS_ALLOWLIST` | `operator.ag_ui.require_mcp_servers_allowlist` | `false` | Compose 下未掛載執行時 `mcp-servers.yaml` 前維持 `false`；Helm 開啟 `configBundle.enabled=true` 時直接掛載 `mcp-servers.yaml` |
| `AUTH_MODE` | `operator.identity.auth_mode` | `"mixed"` | `"mixed"` \| `"local"` \| `"oidc"`。預檢拒絕其他 `.env` 取值（含 `export` 與列首空白形式），並在 `oidc` 時發出警告（需要 `identity.identity_providers` 中已啟用的 OIDC 提供方）。升級會註解掉不是 `mixed` 的列，包括 `export AUTH_MODE=...` 與列首空白形式，因為該列原先無效。`AUTH_MODE=local` 也會被註解掉，站點維持 `mixed`，與 `main` 相同。若站點確實使用 OIDC，請在升級後取消 `AUTH_MODE=oidc` 的註解。`doctor.sh` 會警告該註解列，並在有效 `AUTH_MODE=oidc` 時查詢 `identity.identity_providers` 中是否存在已啟用的 OIDC 提供方 |
| `OAUTH_PROVIDER_ENABLED` | `operator.identity.oauth_provider_enabled` | `false` | 按需啟用的 Identity OAuth 提供方總開關（[`deploy/oauth-provider.env.example`](../../deploy/oauth-provider.env.example)） |
| `CLAW_CONTRACT_HANDSHAKE` | `operator.orchestrator.claw_contract_handshake` | `"warn"` | Host ↔ Claw 交握模式：`"off"` \| `"warn"` \| `"strict"` |

完整 `operator` 鍵見 [`deploy/features.yaml.example`](../../deploy/features.yaml.example) 與 [Durable 執行](../capabilities.zh-TW.md#durable-執行)。

## finops-staff 文件預設（客戶姿態）

啟用 finops-staff 時建議在 `.env` 保持：

```bash
FINOPS_STAFF_POLICY_MODE=readonly
FINOPS_STAFF_AUTO_ACT_DISABLED=true
FINOPS_STAFF_CLOSED_LOOP_ENABLED=false
```

Compose 覆寫（`${FINOPS_STAFF_AUTO_ACT_DISABLED:-true}` / `${FINOPS_STAFF_CLOSED_LOOP_ENABLED:-false}`）與 Helm（`finopsStaff.autoActDisabled: true`、`finopsStaff.closedLoopEnabled: false`，除非覆寫否則始終寫入 Pod env）均與上表一致。已在發佈語意 `cb3e6418` 核對。

## Helm 上的 finops-staff（認證與通知）

生產環境優先使用 **`finopsStaff.existingSecret`**，勿在 values 中寫明文令牌。Chart 透過 **`finopsStaff.secretKeys`** 讀取鍵名（預設如下）。**`finopsStaff.createSecret.enabled: true`** 僅用於開發／實驗室（由 Chart 渲染 Secret）。**`finopsStaff.notifyMinSeverity`** 為 `info`、`warning` 或 `critical`（預設 `warning`），與 compose 的 `FINOPS_STAFF_NOTIFY_MIN_SEVERITY` 一致。

| Helm 值 | 預設 Secret 鍵 | 等效 compose `.env` |
|---------|----------------|---------------------|
| `secretKeys.alertWebhookToken` | `alert_webhook_token` | `FINOPS_STAFF_ALERT_WEBHOOK_TOKEN` |
| `secretKeys.internalApiToken` | `internal_api_token` | `FINOPS_STAFF_INTERNAL_API_TOKEN` |
| `secretKeys.approvalWebhookToken` | `approval_webhook_token` | `FINOPS_STAFF_APPROVAL_WEBHOOK_TOKEN` |

範例：[`deploy/helm/values-finops-staff-auth.example.yaml`](../../deploy/helm/values-finops-staff-auth.example.yaml)。Alertmanager 透過 `bearer_token_file` 掛載同一 Secret — 見 [`deploy/helm/values-alertmanager-finops.example.yaml`](../../deploy/helm/values-alertmanager-finops.example.yaml) 與 [finops-staff](./finops-staff.zh-TW.md#helm-認證密鑰)。

## JWT 與授權

- **JWT** — 磁碟 PEM + `.env`；輪替見發佈套件說明。
- **授權** — 預設發佈套件在 `.env.example` 中內建一對。升級時隨新發佈套件刷新。本套件不提供授權產生器。

完整存根列表：發佈樹 `.env.example` 第 11 節（finops）。
