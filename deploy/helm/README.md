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

### Optional `services.yaml` & `config/features.yaml`

Create `wl-services-yaml` from your release `config/services.yaml` (service discovery plus `features.honeytokens` and `features.auth_fabric`), then merge **`values-services-config.yaml`** in addition to `values-whitelabel.yaml`. Keep `configBundle.enabled: false` (set in that overlay) so identity-service does not double-mount `/app/config`. Restart **identity-service** and **orchestrator** after upgrade when the ConfigMap content changes.

Shared runtime rollout and operator flags live in **`config/features.yaml`** (synced into the chart's `chart-config/features.yaml`, baked into images, and mountable via `configBundle.mounts`; see [`deploy/features.yaml.example`](../features.yaml.example)). Do **not** set non-empty default flag values in Helm `servicesEnv` (leave `""` or omitted unless an emergency env override is needed). Only `FINCLAW_GUEST_FLAT_WORKSPACE=1` remains injected into claw runtimes; `operator.identity.platform_pool_isolation_ready` stays `false` in `config/features.yaml` so Kubernetes clusters keep platform pool replicas at `0` unless explicitly opted in. Always quote `"off"`, `"on"`, `"yes"`, and `"no"` enum strings in YAML.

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
