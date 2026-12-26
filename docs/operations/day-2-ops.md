[English](./day-2-ops.md) | [简体中文](./day-2-ops.zh-CN.md) | [繁體中文](./day-2-ops.zh-TW.md)

# Day-2 operations

Maintenance tasks after first successful `fleet.sh up`. Commands live in your **release tree**; names below match current FinHub offline releases.

## Upgrade

1. Obtain a new offline tarball from your vendor; read release notes.
2. **Backup** (below) before changing running state.
3. Stop fleet: `./scripts/fleet.sh down` (use `--keep-tenant-claws` only when release docs recommend it).
4. Replace images: `load-images.sh` or registry pull per README.
5. Merge any new `.env.example` keys — run `./scripts/init-env.sh` (no-op copy when `.env` exists) and `./scripts/gen-secrets.sh` for new placeholders only.
6. `./scripts/preflight-env.sh` then `./scripts/fleet.sh up -d`.
7. `./scripts/doctor.sh` and [`smoke-checklist.md`](../smoke-checklist.md).

Re-apply white-label compose override (`./scripts/apply-whitelabel.sh "$WL_REPO"`) from [`skills/finhub-deploy/SKILL.md`](../../skills/finhub-deploy/SKILL.md) after every upgrade, then run `./scripts/fleet.sh up -d --force-recreate` and recreate tenant claws so `AI_INFRA_RS_DURABILITY_D1` reaches them. On offline releases **`<MIN_FEATURES_YAML_RELEASE>`+** (the first release supporting `config/features.yaml`), `./scripts/upgrade-offline-release.sh` three-way merges `config/features.yaml` against `config/.features.yaml.shipped`: untouched defaults adopt the new release (`UPDATE_DEFAULT`), customized leaf values and the `# whitelabel-defaults-applied: durable_execution` marker carry forward (`CARRY_FEATURE`), a second upgrade run keeps post-upgrade edits (`KEEP_TARGET_EDIT`), and `--force-recreate` is passed when `config/features.yaml` changed. Legacy per-service YAML edits migrate using the packed release Compose baseline (`docker-compose.yml` plus `docker-compose.override.yml`, which mounts all of `./config` into ag-ui-server, identity-service, skill-service, and persona-service) and main's full precedence: a non-empty process env only when that deployment actually passed the variable, otherwise a non-empty Compose or Helm default that deployment injected, then the legacy file that reader mounted and consumed, then the default. Shared `config/features.yaml` receives a migrated value only when every runtime reader got the same main value. When readers disagree, the shared file keeps the unseen-reader main value, and the upgrade writes per-service `CHATKIT_PIN_<SERVICE>_<ENV>` values (`PIN_SERVICE_ENV`). A documented env var beats a `CHATKIT_PIN_*` pin; editing `config/features.yaml` does not. Delete the pin to adopt the shared value. Helm writes `config/.legacy-helm-service-env.yaml`, and the chart applies `bundleOn` and `bundleOff` from that file itself. White-label Helm keeps `configBundle.enabled` false, so the chart uses `bundleOff`. An operator `servicesEnv` key still wins. `upgrade-env.sh` preserves `.env` entries (`DURABLE_EXECUTION_MANAGED_ADMISSION`, `DURABLE_EXECUTION_DP_CHAT_START`) and runtime pins (`FINCLAW_GUEST_FLAT_WORKSPACE`, `PLATFORM_POOL_ISOLATION_READY`). It comments out `AUTH_MODE` lines that are not `mixed`, and `AGENT_MODE=emulated`, including `export` and leading-space forms such as `export AUTH_MODE=oidc` and ` AUTH_MODE=oidc`, because those lines had no effect before (Compose ran identity-service as `mixed`; `fleet.sh` forced `orchestrator`). It also comments out `A2A_GATEWAY_EXTERNAL_ALLOW_PRIVATE_HOSTS` and `A2A_GATEWAY_EXTERNAL_ALLOW_HTTP`, because Compose did not pass those lines. `AUTH_MODE=local` is also commented out, and the site stays `mixed` as on main: old Compose never forwarded that line, so local login and OIDC both worked. The upgrade report prints `COMMENTED_INERT_FLAG`, and `doctor.sh` warns about both. After the upgrade, uncomment `AUTH_MODE=oidc` if you really use OIDC (`AUTH_MODE=oidc` requires at least one enabled identity provider) or `AGENT_MODE=emulated` if you really use the emulated agent (`AGENT_MODE=emulated` switches the site to the mock agent). Leave `AUTH_MODE=local` commented unless you intentionally want local-only login. `doctor.sh` queries `identity.identity_providers` for an enabled OIDC provider: active `AUTH_MODE=oidc` stops the crash-loop warning when an enabled provider exists; if doctor cannot check the database, the warning is conditional. Other previously ignored Compose `.env` lines that now take effect still report `NEWLY_ACTIVE_FLAG`. If `config/.features.yaml.shipped` cannot be read, the three-way merge reports `WARN_BASELINE_UNREADABLE` and does not adopt new defaults. After editing `config/features.yaml`, recreate the stack with `./scripts/fleet.sh up -d --force-recreate`. Note for existing white-label sites upgraded from pre-`features.yaml` releases: because `.env` keeps `DURABLE_EXECUTION_MANAGED_ADMISSION=1` and `DURABLE_EXECUTION_DP_CHAT_START=1` and `.env` wins over `config/features.yaml`, a YAML opt-out (`false`) does nothing until you remove those two lines from `.env` or set them to `0`. If upgrading manually without `upgrade-offline-release.sh`, carry forward your custom `config/features.yaml` edits (keeping `# whitelabel-defaults-applied: durable_execution` intact if you opted out in YAML) and recreate containers with `./scripts/fleet.sh up -d --force-recreate` (and recreate tenant claws if `AI_INFRA_RS_DURABILITY_D*` changed).

**Helm:** `helm upgrade` with updated chart and values (carry your `servicesEnv.<service>` flag overrides in your site values file); roll finops-staff only when `finopsStaff.enabled=true`.

## Backup and restore

| Asset | Guidance |
|-------|----------|
| `.env` | Encrypted backup off-host; includes JWT inline keys — **secret** |
| `services/platform/identity-service/keys/` | PEM files; backup with `.env` |
| Postgres / conversation data | Use volume snapshots or vendor runbook for DB container/volume names in your release |
| Persona/branding | Source of truth in your `finhub-whitelabel` fork (git) |
| Tenant claw workspaces | Named volume from `CLAW_FLEET_DOCKER_WORKSPACES_VOLUME` (default `chatkit_workspaces` in compose docs) |

Restore: stop fleet → restore volumes/DB → restore `.env` and keys → `preflight` → `fleet up` → doctor.

## Logs

```bash
./scripts/fleet.sh logs -f              # aggregate
./scripts/fleet.sh ps
./scripts/doctor.sh --logs
```

Optional `LOG_FILES=./fleet.log ./scripts/fleet.sh up -d` on Linux when piping output.

Platform observability (Prometheus, Alertmanager) is optional and release-specific; wire finops webhooks only when [finops-staff](./finops-staff.md) is enabled.

## Secret rotation

| Secret | Approach |
|--------|----------|
| Machine secrets (`INTERNAL_SERVICE_TOKEN`, cookie secrets, etc.) | Set new value in `.env`, run targeted service restart per release README; prefer vendor rotation runbook for ordering (identity → fleet → claws) |
| `USER_SECRETS_KEK` | Use `USER_SECRETS_KEK_PREVIOUS` + version fields when release supports re-encryption |
| JWT PEM | Regenerate via init-env procedures; forces re-login |
| finops webhook tokens | Rotate in `.env`, `gen-secrets.sh` only if placeholder; restart finops-staff |
| Deployment license | A bundled license is refreshed from the new release on upgrade (`upgrade-offline-release.sh`) |

`gen-secrets.sh` **does not overwrite** non-placeholder operator values.

## finops-staff lifecycle

- Enable/disable profile without touching chat: compose `down` on finops overlay only.
- Keep `FINOPS_STAFF_AUTO_ACT_DISABLED=true` and `FINOPS_STAFF_CLOSED_LOOP_ENABLED=false` after upgrades unless SecAI directs otherwise (not offered in customer docs).

## Teardown

```bash
./scripts/fleet.sh down
# Optional: remove volumes when release docs confirm data destruction steps
docker volume ls | grep chatkit   # inspect before prune
```

## Troubleshooting

| Symptom | Checks |
|---------|--------|
| identity-service exit / unhealthy | `DEPLOYMENT_LICENSE_KEY` / `DEPLOYMENT_LICENSE_CIPHER` set; preflight passed |
| preflight failures | Run `./scripts/preflight-env.sh` — output lists **names** only |
| Placeholder secrets | Re-run `gen-secrets.sh` |
| Claws stuck `starting` | `doctor.sh`; tune `CLAW_FLEET_MANAGER_*` timeouts in `.env` per release |
| LLM errors | Admin model `api_key` or `LLM_API_KEY`, `LLM_BASE_URL`, model name |
| finops webhook 401 | `FINOPS_STAFF_ALERT_WEBHOOK_TOKEN` matches Alertmanager bearer |
| Notification missing | Channel listed in `FINOPS_STAFF_NOTIFY_CHANNELS` but URL empty → startup warning; or alert `severity` below `FINOPS_STAFF_NOTIFY_MIN_SEVERITY` (default `warning`) — diagnose succeeds, notify skipped |
| Preflight did not pass | Confirm the release bundled `DEPLOYMENT_LICENSE_*`, then run `./scripts/preflight-env.sh`. `LLM_API_KEY` is not required by preflight. Do not start the fleet while it fails. |

When finops-staff is enabled, verify posture with `GET http://<host>:26116/internal/doctor` (authenticated per release docs). Expect `auto_act_disabled: true` and `closed_loop_enabled: false` on customer stacks, plus notify channel lists matching your `.env`.

## Related

- [Install](./install.md) · [Environment reference](./env-reference.md) · [Agent deploy runbook](../agent-deploy-runbook.md)
