[English](./README.md) | [简体中文](./README.zh-CN.md) | [繁體中文](./README.zh-TW.md)

# Docker Compose 覆寫層

白標覆寫檔：人設固定、platform settings 檔案掛載、品牌資源透過 `/static/branding` 對外提供。它們是發佈指令的輸入，不是第二次啟動。

`./scripts/doctor.sh` 乾淨之後，在已解壓的發佈目錄：

```bash
./scripts/apply-whitelabel.sh "$WL_REPO"
```

該指令掛載此覆寫層、同步人設包、引導管理員、PUT 平台設定，並上傳 Logo。唯一啟動指令是 `./scripts/fleet.sh up -d`。compose 檔名以已解壓發佈套件的 README 為準。

文件預設範例主機：**`hub.example.com`**。

## Durable execution profile（白標預設）

白標透過 `deploy/.env` 中的 `FLEET_COMPOSE_PROFILES` 啟用 `durable-execution` 與 `finops-staff`（唯讀）Compose profile，並開啟從對話發起的背景任務。`apply-whitelabel.sh` 在未設定時自行寫入這些預設值（1.1.37 及更早的發佈套件不會）；[`deploy/durable-execution.env.example`](../durable-execution.env.example) 是參考副本，指令碼不讀取它。Phase 1 僅 Compose — 本範本無 Helm durable 工作負載。見 [`docs/capabilities.zh-TW.md`](../../docs/capabilities.zh-TW.md#durable-執行)。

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

當 **identity-service** 與 **orchestrator** 必須讀取同一份已編輯的 `config/services.yaml`（例如部署級功能開關）時，合併可選覆寫層並重啟這兩個服務：

```bash
# compose 檔名：已解壓發佈套件 README。不能代替 ./scripts/fleet.sh up -d。
docker compose -f <compose-file-from-release-readme> \
  -f deploy/compose/docker-compose.whitelabel.override.yml \
  -f deploy/compose/docker-compose.services-config.override.yml \
  up -d identity-service orchestrator
```

`WL_SERVICES_YAML_HOST_PATH` 預設為發佈套件根目錄下的 `./config/services.yaml`。若不維護自訂 `services.yaml`，請勿新增該 `-f` 檔案。
