[English](./README.md) | [简体中文](./README.zh-CN.md) | [繁體中文](./README.zh-TW.md)

# Helm 覆盖层

这不是客户安装路径。私有化启动是已解压发布目录中的 `./scripts/fleet.sh up -d`，然后 `./scripts/apply-whitelabel.sh "$WL_REPO"`。验收 DP-02（Kubernetes）在该路径上为 N/A。下面的说明留给以后的 Kubernetes 安装。不要用它们启动 Compose。

values 与 ConfigMap 说明。Chart 路径来自您的**离线发布包**（例如 tarball 中的 `deploy/k8s/helm/chatkit`）。走 Compose 时，compose 文件名以已解压发布包的 README 为准。

示例主机：**`hub.example.com`**（仅为 ingress 便利 — 品牌由 `platform_settings` + 挂载决定，而非主机名逻辑）。

## 文件

| File | Role |
|------|------|
| `values-whitelabel.yaml` | Persona pin + sync Job + branding ConfigMap names + example ingress |
| `values-services-config.yaml` | 可选：在 **identity-service** 与 **orchestrator** 上挂载 `services.yaml` ConfigMap（须先创建 `wl-services-yaml` 后再合并） |
| `values-finops-staff-auth.example.yaml` | finops-staff `existingSecret` / `secretKeys` / 开发 `createSecret` 覆盖层 |
| `values-alertmanager-finops.example.yaml` | kube-prometheus-stack 接收器；finops-staff webhook 使用 `bearer_token_file` |
| `persona-pack-configmap.yaml` | Starter pack from repo root `persona-templates.json` |
| `platform-settings-configmap.yaml` | Option B `platform_settings` seed |
| `branding-assets-configmap.yaml` | Mark / wordmark / favicon / OG → URL `/static/branding` |
| `services-yaml-configmap.yaml` | 运维 `config/services.yaml` → identity 与 orchestrator 的 `/app/config/services.yaml` |

## 创建 ConfigMaps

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

在 `persona-service` 上将 persona pack 挂载到 `/pack/persona-templates.json`。在 `api-gateway` 上将品牌 SVG 挂载到 **`/usr/share/nginx/html/static/branding`**，这样公开 URL `/static/branding/...` 才会返回图片。

### 可选 `services.yaml` 与在 Helm 中修改运行时开关

从发布包 `config/services.yaml`（服务发现以及 `features.honeytokens`、`features.auth_fabric`）创建 `wl-services-yaml`，除 `values-whitelabel.yaml` 外再合并 **`values-services-config.yaml`**。保持 `configBundle.enabled: false`（该覆盖层已设置），避免 identity-service 重复挂载 `/app/config`。ConfigMap 内容变更后，在 upgrade 后重启 **identity-service** 与 **orchestrator**。

共享运行时 rollout 与 operator 开关默认值随 **`config/features.yaml`** 内置于发布镜像中（自离线发布版 **`<MIN_FEATURES_YAML_RELEASE>`** 起提供；`1.1.36` / `1.1.37` 等更早版本不含 `config/features.yaml`；完整结构见 [`deploy/features.yaml.example`](../features.yaml.example)）。保持 `configBundle.enabled: false` — **不要**仅为修改开关而启用 `configBundle` 或修改 Chart 内文件。

**Helm 中修改开关的唯一支持方式：** 在站点 values 文件（或 `--set`）的 **`servicesEnv.<service>`** 下覆盖该开关对应的环境变量，其余沿用发布默认值的开关直接省略即可：

```yaml
servicesEnv:
  identity-service:
    OAUTH_PROVIDER_ENABLED: "true"
```

YAML 中 `"true"`、`"false"`、`"off"`、`"on"`、`"yes"`、`"no"` 等字符串必须加双引号。写入 `servicesEnv` 的开关会覆盖 `config/features.yaml`（在管理端 → System Capabilities 中显示为 `source: "env"`、`locked_by_env: true`）。orchestrator 不从 `config/features.yaml` 读取 `rollout.durable_execution.dp_chat_start`；若要覆盖该服务，请使用 `servicesEnv.orchestrator.DURABLE_EXECUTION_DP_CHAT_START`。若 Compose 升级用 `CHATKIT_PIN_<SERVICE>_<ENV>` 保留了 `main` 上的按服务取值，升级还会写出 `config/.legacy-helm-service-env.yaml`，并由 chart 自己应用其中的 `bundleOn` 和 `bundleOff`。`configBundle.enabled` 为 true 时用 `bundleOn`，为 false 时用 `bundleOff`。白标 Helm 默认 `configBundle.enabled` 为 false，chart 使用 `bundleOff`。操作者写在 `servicesEnv` 或 `configBundle.serviceEnv` 里的同名键仍然优先。文档中的 `servicesEnv` 优先于共享文件；修改 `config/features.yaml` 不会盖过该覆盖。要改用共享值，从 Helm values 里去掉该服务覆盖。`configBundle.serviceEnv` 只在 `configBundle.enabled` 为 true 时生效。基础发布 Chart 会向 claw 运行时注入 `FINCLAW_GUEST_FLAT_WORKSPACE=1` 并通过 `values.generated.yaml` 设置 `CONVERSATION_STORE_MULTI_TENANT: "true"`（而 `config/features.yaml` 面向 Compose 将 `multi_tenant` 与 `require_mcp_servers_allowlist` 默认设为 `false`）；`operator.identity.platform_pool_isolation_ready` 在 `config/features.yaml` 中保持 `false`，使未主动启用的 Kubernetes 集群保持平台池副本为 `0`。

## Persona sync Job（先 dry-run）

```bash
helm upgrade --install chatkit deploy/k8s/helm/chatkit \
  -f deploy/helm/values-whitelabel.yaml \
  --set personaTemplateSyncJob.enabled=true \
  --set personaTemplateSyncJob.packConfigMap=wl-persona-pack \
  --set personaTemplateSyncJob.extraArgs[0]=--dry-run \
  --set servicesEnv.persona-service.PERSONA_TEMPLATE_CONFIG_PATH=/pack/persona-templates.json
```

每次 FinHub 的 `helm upgrade --install` 还须带上站点部署所需的 **`secrets.*`** 取值（例如按发布包 README 使用 `-f secrets.yaml` 或 `--set`），与标准发布安装相同。

不带 `extraArgs` 重新运行以应用 `replace_platform`。

## Platform settings 种子

部署后，通过管理员 **PUT** 使用 `branding/platform-settings.json` 种子，或运行读取 ConfigMap `wl-platform-settings` 的站点专用 Job。这次 PUT 只保存 `product_name` 和 `login_hero`。见 [`docs/admin-and-whitelabel.zh-CN.md`](../../docs/admin-and-whitelabel.zh-CN.md)。

未使用 `values-whitelabel.yaml` 的默认部署保持上游经典默认值 — 无白标固定。

## 可选 finops-staff

发行 Chart 提供 `finopsStaff` 时，仅在运维明确要求时设置 `enabled: true`；优先 `policyMode: readonly`。默认 `autoActDisabled: true`、`closedLoopEnabled: false`、`notifyMinSeverity: warning`。详见 [`docs/operations/finops-staff.zh-CN.md`](../../docs/operations/finops-staff.zh-CN.md)。

**认证 Secret（生产）：** 在集群创建含 `alert_webhook_token`、`internal_api_token` 等键的 Secret，设置 `finopsStaff.existingSecret`；勿将令牌写入 git。合并 [`values-finops-staff-auth.example.yaml`](./values-finops-staff-auth.example.yaml)。仅开发/实验室可使用 `finopsStaff.createSecret.enabled: true`。

**Alertmanager：** FinHub Chart 不部署 Alertmanager。将同一 `alert_webhook_token` 挂载到 prometheus 栈，接收器使用 `bearer_token_file` — 见 [`values-alertmanager-finops.example.yaml`](./values-alertmanager-finops.example.yaml) 与 [`deploy/monitoring/alertmanager-finops-staff-receiver-snippet.yml`](../monitoring/alertmanager-finops-staff-receiver-snippet.yml)。

监控 CR 说明：[`docs/operations/monitoring.zh-CN.md`](../../docs/operations/monitoring.zh-CN.md)。
