[English](./README.md) | [简体中文](./README.zh-CN.md) | [繁體中文](./README.zh-TW.md)

# Helm 覆寫層

這不是客戶安裝路徑。地端啟動是已解壓發佈目錄中的 `./scripts/fleet.sh up -d`，然後 `./scripts/apply-whitelabel.sh "$WL_REPO"`。驗收 DP-02（Kubernetes）在該路徑上為 N/A。下面的說明留給以後的 Kubernetes 安裝。不要用它們啟動 Compose。

values 與 ConfigMap 說明。Chart 路徑來自您的**離線發佈套件**（例如 tarball 中的 `deploy/k8s/helm/chatkit`）。走 Compose 時，compose 檔名以已解壓發佈套件的 README 為準。

範例主機：**`hub.example.com`**（僅為 ingress 便利 — 品牌由 `platform_settings` + 掛載決定，而非主機名稱邏輯）。

## 檔案

| File | Role |
|------|------|
| `values-whitelabel.yaml` | Persona pin + sync Job + branding ConfigMap names + example ingress |
| `values-services-config.yaml` | 可選：在 **identity-service** 與 **orchestrator** 上掛載 `services.yaml` ConfigMap（須先建立 `wl-services-yaml` 後再合併） |
| `values-finops-staff-auth.example.yaml` | finops-staff `existingSecret` / `secretKeys` / 開發 `createSecret` 覆寫層 |
| `values-alertmanager-finops.example.yaml` | kube-prometheus-stack 接收器；finops-staff webhook 使用 `bearer_token_file` |
| `persona-pack-configmap.yaml` | Starter pack from repo root `persona-templates.json` |
| `platform-settings-configmap.yaml` | Option B `platform_settings` seed |
| `branding-assets-configmap.yaml` | Mark / wordmark / favicon / OG → URL `/static/branding` |
| `services-yaml-configmap.yaml` | 維運 `config/services.yaml` → identity 與 orchestrator 的 `/app/config/services.yaml` |

## 建立 ConfigMaps

```bash
kubectl create configmap wl-persona-pack \
  --from-file=persona-templates.json=../../persona-templates.json \
  -n <namespace> --dry-run=client -o yaml | kubectl apply -f -

kubectl create configmap wl-platform-settings \
  --from-file=platform-settings.json=../../branding/platform-settings.json \
  -n <namespace> --dry-run=client -o yaml | kubectl apply -f -

kubectl create configmap wl-branding-assets \
  --from-file=../../branding/assets/ \
  -n <namespace> --dry-run=client -o yaml | kubectl apply -f -

kubectl create configmap wl-services-yaml \
  --from-file=services.yaml=/path/to/release/config/services.yaml \
  -n <namespace> --dry-run=client -o yaml | kubectl apply -f -
```

在 `persona-service` 上將 persona pack 掛載到 `/pack/persona-templates.json`。在 `api-gateway` 上將品牌 SVG 掛載到 **`/usr/share/nginx/html/static/branding`**，這樣公開 URL `/static/branding/...` 才會回傳圖片。

### 可選 `services.yaml` 與在 Helm 中修改執行時開關

從發佈套件 `config/services.yaml`（服務探索以及 `features.honeytokens`、`features.auth_fabric`）建立 `wl-services-yaml`，除 `values-whitelabel.yaml` 外再合併 **`values-services-config.yaml`**。保持 `configBundle.enabled: false`（該覆寫層已設定），避免 identity-service 重複掛載 `/app/config`。ConfigMap 內容變更後，在 upgrade 後重啟 **identity-service** 與 **orchestrator**。

共享執行時 rollout 與 operator 開關預設值隨 **`config/features.yaml`** 內建於發佈映像中（自離線發佈版 **`<MIN_FEATURES_YAML_RELEASE>`** 起提供；`1.1.36` / `1.1.37` 等更早版本不含 `config/features.yaml`；完整結構見 [`deploy/features.yaml.example`](../features.yaml.example)）。保持 `configBundle.enabled: false` — **不要**僅為修改開關而啟用 `configBundle` 或修改 Chart 內檔案。

**Helm 中修改開關的唯一支援方式：** 在站點 values 檔案（或 `--set`）的 **`servicesEnv.<service>`** 下覆寫該開關對應的環境變數，其餘沿用發佈預設值的開關直接省略即可：

```yaml
servicesEnv:
  identity-service:
    OAUTH_PROVIDER_ENABLED: "true"
```

YAML 中 `"true"`、`"false"`、`"off"`、`"on"`、`"yes"`、`"no"` 等字串必須加雙引號。寫入 `servicesEnv` 的開關會覆寫 `config/features.yaml`（在管理端 → System Capabilities 中顯示為 `source: "env"`、`locked_by_env: true`）。orchestrator 不從 `config/features.yaml` 讀取 `rollout.durable_execution.dp_chat_start`；若要覆寫該服務，請使用 `servicesEnv.orchestrator.DURABLE_EXECUTION_DP_CHAT_START`。若 Compose 升級用 `CHATKIT_PIN_<SERVICE>_<ENV>` 保留了 `main` 上的按服務取值，升級還會寫出 `config/.legacy-helm-service-env.yaml`，並由 chart 自己套用其中的 `bundleOn` 和 `bundleOff`。`configBundle.enabled` 為 true 時用 `bundleOn`，為 false 時用 `bundleOff`。白標 Helm 預設 `configBundle.enabled` 為 false，chart 使用 `bundleOff`。操作者寫在 `servicesEnv` 或 `configBundle.serviceEnv` 裡的同名鍵仍然優先。文件中的 `servicesEnv` 優先於共用檔；修改 `config/features.yaml` 不會蓋過該覆寫。要改用共用值，從 Helm values 裡去掉該服務覆寫。`configBundle.serviceEnv` 只在 `configBundle.enabled` 為 true 時生效。基礎發佈 Chart 會向 claw 運行時注入 `FINCLAW_GUEST_FLAT_WORKSPACE=1` 並透過 `values.generated.yaml` 設定 `CONVERSATION_STORE_MULTI_TENANT: "true"`（而 `config/features.yaml` 面向 Compose 將 `multi_tenant` 與 `require_mcp_servers_allowlist` 預設設為 `false`）；`operator.identity.platform_pool_isolation_ready` 在 `config/features.yaml` 中維持 `false`，使未主動啟用的 Kubernetes 叢集維持平台池複本為 `0`。

## Persona sync Job（先 dry-run）

```bash
helm upgrade --install chatkit deploy/k8s/helm/chatkit \
  -f deploy/helm/values-whitelabel.yaml \
  --set personaTemplateSyncJob.enabled=true \
  --set personaTemplateSyncJob.packConfigMap=wl-persona-pack \
  --set personaTemplateSyncJob.extraArgs[0]=--dry-run \
  --set servicesEnv.persona-service.PERSONA_TEMPLATE_CONFIG_PATH=/pack/persona-templates.json
```

每次 FinHub 的 `helm upgrade --install` 亦須帶上站點部署所需的 **`secrets.*`** 取值（例如依發佈包 README 使用 `-f secrets.yaml` 或 `--set`），與標準發佈安裝相同。

不帶 `extraArgs` 重新執行以套用 `replace_platform`。

## Platform settings 種子

部署後，透過管理員 **PUT** 使用 `branding/platform-settings.json` 種子，或執行讀取 ConfigMap `wl-platform-settings` 的站點專用 Job。這次 PUT 只儲存 `product_name` 和 `login_hero`。見 [`docs/admin-and-whitelabel.zh-TW.md`](../../docs/admin-and-whitelabel.zh-TW.md)。

未使用 `values-whitelabel.yaml` 的預設部署保持上游經典預設值 — 無白標固定。

## 選用 finops-staff

發行 Chart 提供 `finopsStaff` 時，僅在維運明確要求時設定 `enabled: true`；優先 `policyMode: readonly`。預設 `autoActDisabled: true`、`closedLoopEnabled: false`、`notifyMinSeverity: warning`。詳見 [`docs/operations/finops-staff.zh-TW.md`](../../docs/operations/finops-staff.zh-TW.md)。

**認證 Secret（生產）：** 在叢集建立含 `alert_webhook_token`、`internal_api_token` 等鍵的 Secret，設定 `finopsStaff.existingSecret`；勿將令牌寫入 git。合併 [`values-finops-staff-auth.example.yaml`](./values-finops-staff-auth.example.yaml)。僅開發／實驗室可使用 `finopsStaff.createSecret.enabled: true`。

**Alertmanager：** FinHub Chart 不部署 Alertmanager。將同一 `alert_webhook_token` 掛載到 prometheus 堆疊，接收器使用 `bearer_token_file` — 見 [`values-alertmanager-finops.example.yaml`](./values-alertmanager-finops.example.yaml) 與 [`deploy/monitoring/alertmanager-finops-staff-receiver-snippet.yml`](../monitoring/alertmanager-finops-staff-receiver-snippet.yml)。

監控 CR 說明：[`docs/operations/monitoring.zh-TW.md`](../../docs/operations/monitoring.zh-TW.md)。
