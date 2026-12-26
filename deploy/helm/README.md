[English](./README.md) | [简体中文](./README.zh-CN.md) | [繁體中文](./README.zh-TW.md)

# Helm overlays

Not the customer install. On-prem start is `./scripts/fleet.sh up -d` from the unpacked release, then `./scripts/apply-whitelabel.sh "$WL_REPO"`. Acceptance DP-02 (Kubernetes) is N/A on that path. The notes below are for a later Kubernetes install. Do not use them to start Compose.

Values and ConfigMap notes. Chart path comes from your **offline release** (e.g. `deploy/k8s/helm/chatkit` in the tarball). The compose file name, when you are on Compose, comes from the unpacked release README.

Example host: **`hub.example.com`** (ingress convenience only — branding is `platform_settings` + mounts, not hostname logic).

## Files

| File | Role |
|------|------|
| `values-whitelabel.yaml` | Persona pin + sync Job + branding ConfigMap names + example ingress |
| `values-services-config.yaml` | Optional `services.yaml` ConfigMap mount on **identity-service** and **orchestrator** (merge only with `wl-services-yaml` created) |
| `values-finops-staff-auth.example.yaml` | finops-staff `existingSecret` / `secretKeys` / dev `createSecret` overlay |
| `values-alertmanager-finops.example.yaml` | kube-prometheus-stack receivers; finops-staff webhook via `bearer_token_file` |
| `persona-pack-configmap.yaml` | Starter pack from repo root `persona-templates.json` |
| `platform-settings-configmap.yaml` | Option B `platform_settings` seed |
| `branding-assets-configmap.yaml` | Mark / wordmark / favicon / OG → URL `/static/branding` |
| `services-yaml-configmap.yaml` | Operator `config/services.yaml` → `/app/config/services.yaml` on identity + orchestrator |

## Create ConfigMaps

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

Mount the persona pack on `persona-service` at `/pack/persona-templates.json`. Mount brand SVGs on `api-gateway` at **`/usr/share/nginx/html/static/branding`** so the public URL `/static/branding/...` serves the image.

### Optional `services.yaml` & changing runtime flags on Helm

Create `wl-services-yaml` from your release `config/services.yaml` (service discovery plus `features.honeytokens` and `features.auth_fabric`), then merge **`values-services-config.yaml`** in addition to `values-whitelabel.yaml`. Keep `configBundle.enabled: false` (set in that overlay) so identity-service does not double-mount `/app/config`. Restart **identity-service** and **orchestrator** after upgrade when the ConfigMap content changes.

Shared runtime rollout and operator flag defaults are baked into release images from **`config/features.yaml`** (available starting in offline release **`<MIN_FEATURES_YAML_RELEASE>`**; older releases such as `1.1.36` / `1.1.37` do not ship `config/features.yaml`; see [`deploy/features.yaml.example`](../features.yaml.example)). Keep `configBundle.enabled: false` — do **not** enable `configBundle` or edit chart files just to change a flag.

**Supported way to change a flag on Helm:** override the flag's environment variable under **`servicesEnv.<service>`** in your site values file (or with `--set`), and omit every flag you want to keep at the release default:

```yaml
servicesEnv:
  identity-service:
    OAUTH_PROVIDER_ENABLED: "true"
```

Always quote string values (`"true"`, `"false"`, `"off"`, `"on"`, `"yes"`, `"no"`) in YAML. Values set in `servicesEnv` override `config/features.yaml` (`source: "env"`, `locked_by_env: true` in Admin → System Capabilities). The orchestrator does not read `rollout.durable_execution.dp_chat_start` from `config/features.yaml`; a Helm override for that service uses `servicesEnv.orchestrator.DURABLE_EXECUTION_DP_CHAT_START`. After a Compose upgrade that kept main's per-service split with `CHATKIT_PIN_<SERVICE>_<ENV>`, the upgrade also writes `config/.legacy-helm-service-env.yaml`, and the chart applies `bundleOn` and `bundleOff` from that file itself. `bundleOn` applies when `configBundle.enabled` is true. `bundleOff` applies when it is false. White-label Helm keeps `configBundle.enabled` false, so the chart uses `bundleOff`. An operator `servicesEnv` or `configBundle.serviceEnv` key still wins over those pins. A documented `servicesEnv` value beats the shared file; editing `config/features.yaml` does not. Remove the Helm override to adopt the shared value. `configBundle.serviceEnv` applies only when `configBundle.enabled` is true. The stock release chart injects `FINCLAW_GUEST_FLAT_WORKSPACE=1` into claw runtimes and sets `CONVERSATION_STORE_MULTI_TENANT: "true"` via `values.generated.yaml` (whereas `config/features.yaml` defaults `multi_tenant` and `require_mcp_servers_allowlist` to `false` for Compose); `operator.identity.platform_pool_isolation_ready` stays `false` in `config/features.yaml` so Kubernetes clusters keep platform pool replicas at `0` unless explicitly opted in.

## Persona sync Job (dry-run first)

```bash
helm upgrade --install chatkit deploy/k8s/helm/chatkit \
  -f deploy/helm/values-whitelabel.yaml \
  --set personaTemplateSyncJob.enabled=true \
  --set personaTemplateSyncJob.packConfigMap=wl-persona-pack \
  --set personaTemplateSyncJob.extraArgs[0]=--dry-run \
  --set servicesEnv.persona-service.PERSONA_TEMPLATE_CONFIG_PATH=/pack/persona-templates.json
```

Every `helm upgrade --install` for FinHub also needs your site's deployment **`secrets.*`** values (for example `-f secrets.yaml` or `--set` per your release README), same as a stock release install.

Re-run without `extraArgs` to apply `replace_platform`.

## Platform settings seed

After deploy, seed via admin **PUT** with `branding/platform-settings.json`, or run your site-specific Job that reads ConfigMap `wl-platform-settings`. The PUT stores `product_name` and `login_hero` only. See [`docs/admin-and-whitelabel.md`](../../docs/admin-and-whitelabel.md).

Default deploy without `values-whitelabel.yaml` keeps upstream classic defaults — no white-label pin.

## Optional finops-staff

If the release Helm chart exposes `finopsStaff`, set `enabled: true` only when requested. Prefer `policyMode: readonly`. Release charts default `autoActDisabled: true`, `closedLoopEnabled: false`, and `notifyMinSeverity: warning` (same as compose finops-staff profile). See [`docs/operations/finops-staff.md`](../../docs/operations/finops-staff.md) and [`skills/finhub-deploy/SKILL.md`](../../skills/finhub-deploy/SKILL.md).

**Auth secrets (production):** create a Kubernetes Secret with keys `alert_webhook_token`, `internal_api_token`, and optionally `approval_webhook_token`, then set `finopsStaff.existingSecret` and align `finopsStaff.secretKeys` if you use non-default key names. Do **not** put tokens in git — use placeholders such as `<alert-webhook-token>` in examples only. Merge [`values-finops-staff-auth.example.yaml`](./values-finops-staff-auth.example.yaml). Dev/lab may set `finopsStaff.createSecret.enabled: true` (chart-rendered Secret); never use that in production.

**Alertmanager:** the FinHub chart does not render Alertmanager. Mount the same `alert_webhook_token` into your prometheus stack and reference it with `http_config.bearer_token_file` on the finops-staff webhook receiver — see [`values-alertmanager-finops.example.yaml`](./values-alertmanager-finops.example.yaml) and [`deploy/monitoring/alertmanager-finops-staff-receiver-snippet.yml`](../monitoring/alertmanager-finops-staff-receiver-snippet.yml).

The FinHub chart does not install Prometheus or Grafana; optional `ServiceMonitor` / `PrometheusRule` CRs are documented in [`docs/operations/monitoring.md`](../../docs/operations/monitoring.md).
