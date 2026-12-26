[English](./README.md) | [简体中文](./README.zh-CN.md) | [繁體中文](./README.zh-TW.md)

# Docker Compose 覆寫層

白標覆寫檔：人設固定、platform settings 檔案掛載、品牌資源透過 `/static/branding` 對外提供。它們是發佈指令的輸入，不是第二次啟動。

`./scripts/doctor.sh` 乾淨之後，在已解壓的發佈目錄：

```bash
./scripts/apply-whitelabel.sh "$WL_REPO"
```

該指令掛載此覆寫層、同步人設包、引導管理員、PUT 平台設定，並上傳 Logo。唯一啟動指令是 `./scripts/fleet.sh up -d`。compose 檔名以已解壓發佈套件的 README 為準。

文件預設範例主機：**`hub.example.com`**。

## Durable execution profile 與 `config/features.yaml`（白標預設）

白標透過 `deploy/.env` 中的 `FLEET_COMPOSE_PROFILES` 啟用 `durable-execution` Compose profile（[`deploy/durable-execution.env.example`](../durable-execution.env.example)）。自離線發佈版 **`<MIN_FEATURES_YAML_RELEASE>`** 起（`1.1.36` / `1.1.37` 等更早版本不含 `config/features.yaml`，仍透過 `.env` 控制），`apply-whitelabel.sh` 會在 `${DEPLOY_ROOT}/config/features.yaml` 的 `rollout.durable_execution:` 下方寫入 `# whitelabel-defaults-applied: durable_execution` 並將無行內註解的 `managed_admission: false` / `dp_chat_start: false` 翻為 `true`（除非 `.env` 顯式關閉 `=0`/`false`/`no`/`off`；完整參考見 [`deploy/features.yaml.example`](../features.yaml.example)），並在未設定時向 `.env` 寫入 `AI_INFRA_RS_DURABILITY_D1=1`，不在 `.env` 中鎖定常規預設開關。白標站點上 `dp_chat_start: true` 仍對 ag-ui-server、durable-execution 與 identity-service 生效；orchestrator 會忽略 `config/features.yaml` 與共用 `.env` 中的該開關。已啟用 Host MCP 與輪次上下文綁定；本版本中 orchestrator 對話輪次路由提示預設維持關閉。在 YAML 中關閉時請保留 `# whitelabel-defaults-applied: durable_execution` 標記列以防重跑時被翻回 `true`（從舊版升級的既有白標站點亦須從 `.env` 刪除 `DURABLE_EXECUTION_MANAGED_ADMISSION=1` / `DURABLE_EXECUTION_DP_CHAT_START=1` 或改為 `0`，因為 `.env` 優先順序更高）。執行 `apply-whitelabel.sh` 後請執行 `./scripts/fleet.sh up -d --force-recreate`，隨後重建租戶 claw 以使 `AI_INFRA_RS_DURABILITY_D1` 生效（單獨修改 `config/features.yaml` 中某個開關後，請執行 `./scripts/fleet.sh up -d --force-recreate` 或列出所有讀取該開關的服務）。優先順序：`env 覆寫 > config/dev.yaml（僅本機開發）> config/features.yaml > 舊版單服務 YAML 回退 > 程式碼預設值`。Phase 1 僅 Compose — 本範本無 Helm durable 工作負載。見 [`docs/capabilities.zh-TW.md`](../../docs/capabilities.zh-TW.md#durable-執行)。

## 檔案

| File | Role |
|------|------|
| `docker-compose.whitelabel.override.yml` | Persona pin、platform settings 掛載、**`api-gateway`** 將品牌資源掛到 `/usr/share/nginx/html/static/branding`（URL `/static/branding`） |
| `docker-compose.services-config.override.yml` | 可選：將 `config/services.yaml` 掛到 **identity-service** 與 **orchestrator** 的 `/app/config/services.yaml`（僅在您編輯該檔案時合併） |

## 環境路徑

```bash
export WL_PERSONA_PACK_HOST_PATH=/path/to/finhub-whitelabel/persona-templates.json
export WL_PLATFORM_SETTINGS_HOST_PATH=/path/to/finhub-whitelabel/branding/platform-settings.json
export WL_BRANDING_ASSETS_HOST_PATH=/path/to/finhub-whitelabel/branding/assets
export WL_SERVICES_YAML_HOST_PATH=/path/to/your-release/config/services.yaml   # 僅在使用 services-config 可選覆寫層時設定
```

`apply-whitelabel.sh` 會為掛載設定這些路徑。人設同步時，發佈套件也可能讀取 `PERSONA_TEMPLATE_PACK_HOST_PATH` — 同一 pack 檔案。

不要用 `docker compose up` 做白標步驟，也不要用它啟動。PUT 只儲存 `product_name` 和 `login_hero`，Logo 由指令另行上傳：[`docs/admin-and-whitelabel.zh-TW.md`](../../docs/admin-and-whitelabel.zh-TW.md)。人設固定的含義：[`docs/persona-pack-pin.zh-TW.md`](../../docs/persona-pack-pin.zh-TW.md)。

## 可選 `services.yaml`（identity-service 與 orchestrator）

當 **identity-service** 與 **orchestrator** 必須讀取同一份已編輯的 `config/services.yaml`（服務探索及 `features.honeytokens`、`features.auth_fabric`；其餘執行時開關位於 `config/features.yaml`）時，合併可選覆寫層並重啟這兩個服務：

```bash
# compose 檔名：已解壓發佈套件 README。不能代替 ./scripts/fleet.sh up -d。
docker compose -f <compose-file-from-release-readme> \
  -f deploy/compose/docker-compose.whitelabel.override.yml \
  -f deploy/compose/docker-compose.services-config.override.yml \
  up -d identity-service orchestrator
```

`WL_SERVICES_YAML_HOST_PATH` 預設為發佈套件根目錄下的 `./config/services.yaml`。若不維護自訂 `services.yaml`，請勿新增該 `-f` 檔案。
