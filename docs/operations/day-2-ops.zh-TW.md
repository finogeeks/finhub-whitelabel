[English](./day-2-ops.md) | [简体中文](./day-2-ops.zh-CN.md) | [繁體中文](./day-2-ops.zh-TW.md)

# 日常維運（Day-2）

首次 `fleet.sh up` 成功後的維護工作。指令位於**發佈樹**；下列名稱與目前 FinHub 離線發佈一致。

## 升級

1. 向供應商取得新離線 tarball，閱讀發行說明。
2. 變更前依下方**備份**。
3. 停止：`./scripts/fleet.sh down`（僅當發佈說明要求時使用 `--keep-tenant-claws`）。
4. 替換映像：`load-images.sh` 或依 README 拉取 registry。
5. 合併 `.env.example` 新增鍵——執行 `./scripts/init-env.sh`（已有 `.env` 時不覆寫）、`./scripts/gen-secrets.sh` 僅填新預留字。
6. `./scripts/preflight-env.sh` 後 `./scripts/fleet.sh up -d`。
7. `./scripts/doctor.sh` 與 [`smoke-checklist.md`](../smoke-checklist.zh-TW.md)。

每次升級後依 [`skills/finhub-deploy/SKILL.md`](../../skills/finhub-deploy/SKILL.md) 重新執行 `./scripts/apply-whitelabel.sh "$WL_REPO"`，隨後執行 `./scripts/fleet.sh up -d --force-recreate` 並重建租戶 claw 以使 `AI_INFRA_RS_DURABILITY_D1` 生效。在支援 `config/features.yaml` 的 **`<MIN_FEATURES_YAML_RELEASE>`+** 離線發佈版上，`./scripts/upgrade-offline-release.sh` 會依據 `config/.features.yaml.shipped` 對 `config/features.yaml` 做三方合併：未改動的預設值採納新版本預設（`UPDATE_DEFAULT`），自訂取值與 `# whitelabel-defaults-applied: durable_execution` 標記一併保留（`CARRY_FEATURE`），再次執行升級時保留升級後的修改（`KEEP_TARGET_EDIT`），並在 `config/features.yaml` 變化時附加 `--force-recreate`。舊的按服務 YAML 按打包後的發佈 Compose（`docker-compose.yml` 加 `docker-compose.override.yml`，後者把整個 `./config` 掛進 ag-ui-server、identity-service、skill-service 和 persona-service）以及 `main` 當時的完整優先順序遷移：只有該部署真正把變數傳進行程時，非空的舊 `.env` 才算行程環境；否則看該部署注入的非空 Compose/Helm 預設值；然後是該服務掛載且當時會讀取的舊 YAML；最後是預設值。共用的 `config/features.yaml` 只在所有執行時讀者在 `main` 上得到同一值時才寫入該值。讀者不一致時，共用檔保持未見過該檔案的服務的 `main` 值，升級會寫入按服務的 `CHATKIT_PIN_<SERVICE>_<ENV>`（`PIN_SERVICE_ENV`）。文件中的環境變數優先於 `CHATKIT_PIN_*`；修改 `config/features.yaml` 不會蓋過 pin。要改用共用值，刪除對應的 pin 列。Helm 會寫出 `config/.legacy-helm-service-env.yaml`，並由 chart 自己套用其中的 `bundleOn` 和 `bundleOff`。白標 Helm 預設 `configBundle.enabled` 為 false，chart 使用 `bundleOff`。操作者寫在 `servicesEnv` 裡的同名鍵仍然優先。`upgrade-env.sh` 亦會保留 `.env` 中的 `DURABLE_EXECUTION_MANAGED_ADMISSION`、`DURABLE_EXECUTION_DP_CHAT_START` 與執行時固定值（`FINCLAW_GUEST_FLAT_WORKSPACE`、`PLATFORM_POOL_ISOLATION_READY`）。升級會註解掉不是 `mixed` 的 `AUTH_MODE` 列以及 `AGENT_MODE=emulated`，並匹配 `export` 與列首空白形式，因此 `export AUTH_MODE=oidc`、`export AGENT_MODE=emulated` 以及 ` AUTH_MODE=oidc` 也會被註解掉，因為這些列原先無效（Compose 以 `mixed` 執行 identity-service；`fleet.sh` 強制 `orchestrator`）。升級還會註解掉 `A2A_GATEWAY_EXTERNAL_ALLOW_PRIVATE_HOSTS` 與 `A2A_GATEWAY_EXTERNAL_ALLOW_HTTP`，因為 Compose 原先沒有傳遞這兩列。`AUTH_MODE=local` 也會被註解掉，站點維持 `mixed`，與 `main` 相同：舊 Compose 沒有把該列傳給 identity-service，所以當時本機登入和 OIDC 都可用。升級報告會輸出 `COMMENTED_INERT_FLAG`，`doctor.sh` 會重複這兩條警告。若站點確實使用 OIDC，請在升級後取消 `AUTH_MODE=oidc` 的註解（需要至少一個已啟用的身分提供方）；若確實使用 emulated agent，請取消 `AGENT_MODE=emulated` 的註解（會切到 mock agent）。除非有意改為僅本機登入，否則請保持 `AUTH_MODE=local` 為註解狀態。`doctor.sh` 會查詢 `identity.identity_providers` 中是否存在已啟用的 OIDC 提供方：有效 `AUTH_MODE=oidc` 且找到已啟用提供方時，不再發出崩潰循環警告；若無法檢查資料庫，該警告為條件性提示。其他舊 Compose 曾忽略、現已生效的 `.env` 列仍輸出 `NEWLY_ACTIVE_FLAG`。若無法讀取 `config/.features.yaml.shipped`，三方合併會輸出 `WARN_BASELINE_UNREADABLE`，且不會採納新預設值。修改 `config/features.yaml` 後，請用 `./scripts/fleet.sh up -d --force-recreate` 重建整個堆疊。注意：從早於 `features.yaml` 的舊版本升級而來的既有白標站點，其 `.env` 仍保留 `DURABLE_EXECUTION_MANAGED_ADMISSION=1` 和 `DURABLE_EXECUTION_DP_CHAT_START=1`；由於 `.env` 優先於 `config/features.yaml`，在從 `.env` 刪除這兩列或改為 `0` 之前，YAML 中的 `false` 不會生效。若手工升級而未執行 `upgrade-offline-release.sh`，請遷移自訂 `config/features.yaml` 修改（在 YAML 中關閉 durable execution 時保留 `# whitelabel-defaults-applied: durable_execution` 標記），並執行 `./scripts/fleet.sh up -d --force-recreate` 重建容器（如 `AI_INFRA_RS_DURABILITY_D*` 有變動則同時重建租戶 claw）。

**Helm：** `helm upgrade` 更新 chart/values（站點 values 檔案中保留 `servicesEnv.<service>` 開關覆寫）；`finopsStaff.enabled=true` 時單獨滾動 finops-staff。

## 備份與還原

| 資產 | 建議 |
|-------|----------|
| `.env` | 異地加密備份；含內嵌 JWT——**機密** |
| `services/platform/identity-service/keys/` | PEM；與 `.env` 一併備份 |
| Postgres / 會話資料 | 磁碟區快照或發佈套件資料庫維運說明 |
| 人設/品牌 | 以 `finhub-whitelabel` fork（git）為準 |
| 租戶 claw 工作區 | `CLAW_FLEET_DOCKER_WORKSPACES_VOLUME` 命名磁碟區（compose 預設常 `chatkit_workspaces`） |

還原：停艦隊 → 還原磁碟區/資料庫 → 還原 `.env` 與金鑰 → `preflight` → `fleet up` → doctor。

## 日誌

```bash
./scripts/fleet.sh logs -f
./scripts/fleet.sh ps
./scripts/doctor.sh --logs
```

Linux 管道緩衝時可：`LOG_FILES=./fleet.log ./scripts/fleet.sh up -d`。

可觀測性（Prometheus、Alertmanager）為選用；僅啟用 [finops-staff](./finops-staff.zh-TW.md) 時設定 finops Webhook。

## 金鑰輪替

| 金鑰 | 做法 |
|--------|----------|
| 機器金鑰（`INTERNAL_SERVICE_TOKEN`、Cookie 金鑰等） | 在 `.env` 寫入新值，依發佈說明順序重啟服務；複雜情境遵循供應商輪替手冊 |
| `USER_SECRETS_KEK` | 若支援，使用 `USER_SECRETS_KEK_PREVIOUS` 與版本欄位重新加密 |
| JWT PEM | 依 init-env 流程重新產生；使用者需重新登入 |
| finops Webhook 權杖 | 更新 `.env`；預留字可再跑 `gen-secrets.sh`；重啟 finops-staff |
| 部署授權 | 升級時隨套件授權會換成新發佈套件的（`upgrade-offline-release.sh`） |

`gen-secrets.sh` **不會覆寫**非預留字的維運取值。

## finops-staff 生命週期

- 僅停 finops overlay 即可，不影響對話。
- 升級後保持 `FINOPS_STAFF_AUTO_ACT_DISABLED=true`、`FINOPS_STAFF_CLOSED_LOOP_ENABLED=false`（客戶文件不提供啟用 auto-act/closed-loop）。

## 拆除

```bash
./scripts/fleet.sh down
docker volume ls | grep chatkit   # 清理前確認
```

## 故障排查

| 現象 | 檢查 |
|---------|--------|
| identity-service 退出/不健康 | `DEPLOYMENT_LICENSE_*` 已設；預檢通過 |
| 預檢失敗 | `./scripts/preflight-env.sh` 輸出**變數名稱** |
| 仍為預留字金鑰 | 重跑 `gen-secrets.sh` |
| Claw 長期 `starting` | `doctor.sh`；依發佈說明調 `CLAW_FLEET_MANAGER_*` 逾時 |
| LLM 錯誤 | 管理端模型 `api_key` 或 `LLM_API_KEY`、`LLM_BASE_URL`、模型名 |
| finops Webhook 401 | Alertmanager Bearer 與 `FINOPS_STAFF_ALERT_WEBHOOK_TOKEN` 一致 |
| 無通知 | `FINOPS_STAFF_NOTIFY_CHANNELS` 列出通道但 URL 為空 → 啟動警告；或告警 `severity` 低於 `FINOPS_STAFF_NOTIFY_MIN_SEVERITY`（預設 `warning`）— 診斷成功、略過通知 |
| 預檢未通過 | 確認發佈套件已內建 `DEPLOYMENT_LICENSE_*`，然後執行 `./scripts/preflight-env.sh`。預檢不要求 `LLM_API_KEY`。預檢失敗時不要啟動艦隊。 |

啟用 finops-staff 時，以 `GET http://<host>:26116/internal/doctor`（認證方式見發佈套件說明）核對姿態。客戶環境應看到 `auto_act_disabled: true`、`closed_loop_enabled: false`，以及與 `.env` 一致的通知通道清單。

## 相關

- [安裝](./install.zh-TW.md) · [環境參考](./env-reference.zh-TW.md) · [代理部署手冊](../agent-deploy-runbook.zh-TW.md)
