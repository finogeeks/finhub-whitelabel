---
name: finhub-deploy
description: >-
  Customer FinHub install from an offline release. Default (Path A): unpack
  pack-release tarball, cd deploy/, then init-env → gen-secrets → preflight
  (no LLM_API_KEY stop) → load-images → fleet.sh up -d → doctor →
  apply-whitelabel → finhub-verify. Path B (optional): signed
  finhub-install-bundle.sh when manifest/minisig/trusted-keys exist.
  Does not deploy finai-os-site or finaios-embed.
---
# FinHub white-label deploy

This skill lives in **finogeeks/finhub-whitelabel** (`skills/finhub-deploy/SKILL.md`). Load it from this clone. The offline release supplies the scripts. This repo does not reimplement them.

Use the name **chatkit** only when a path, service, or image in the release still uses that legacy name.

Operator map: [`AGENTS.md`](../../AGENTS.md), [`docs/operations/install.md`](../../docs/operations/install.md), [`docs/agent-deploy-runbook.md`](../../docs/agent-deploy-runbook.md), [`docs/acceptance.md`](../../docs/acceptance.md), [`docs/agent-setup.md`](../../docs/agent-setup.md).

## Delivery shapes

| Shape | What the customer has | Workdir | `finhub-install-bundle.sh` |
|-------|----------------------|---------|----------------------------|
| **A (default)** | Pack-release tarball / extracted `chatkit-offline-release-*-linux-<arch>/` with `deploy/` | `$PACKAGE_ROOT/deploy` | **Not required** (absent by design) |
| **B (signed)** | Manifest + `.minisig` + bundle tar + `trusted-keys` | Extracted `deploy/` after install-bundle | Required |

COS / community downloads are almost always **Path A**. Do not stop or invent Path B inputs when those four files are missing.

## Command contract

Run every command below from **`DEPLOY_ROOT`** (the `deploy/` directory). The only start command is:

```bash
./scripts/fleet.sh up -d
```

### Path A (default)

1. Unpack if needed; set `DEPLOY_ROOT` to `…/chatkit-offline-release-…/deploy`
2. `./scripts/init-env.sh`
3. `./scripts/gen-secrets.sh`
4. Confirm bundled `DEPLOYMENT_LICENSE_*` are present; `LLM_API_KEY` may stay empty
5. `./scripts/preflight-env.sh`
6. `./scripts/load-images.sh`
7. `./scripts/fleet.sh up -d`
8. `./scripts/doctor.sh`
9. `./scripts/apply-whitelabel.sh "$WL_REPO"`
10. [`skills/finhub-verify/SKILL.md`](../finhub-verify/SKILL.md)

### Path B (only when signed inputs exist)

1. `./scripts/release/finhub-install-bundle.sh` — manifest, bundle, arch, trusted keys (optional `--load-images`)
2. Then Path A from `init-env.sh` onward (skip `load-images.sh` if already loaded)

If a **required** script for the chosen path is missing, stop and report the missing name. On Path A, missing `finhub-install-bundle.sh` is **not** a failure. Do not replace a missing Path A script with `docker compose up`, a hand-written `.env`, or a skipped preflight.

The unpacked release README / `OFFLINE-INSTALL.md` wins **only** on compose file names. If it names a file other than the one you expected, use that name and report the difference.

finai-os-site (finaios.ai) and finaios-embed (embed.finaios.ai) are Finogeeks' hosted edge. This skill does not deploy them. An on-prem install is the offline release plus this template.

## Scope

| Provided by | Contents |
|-------------|----------|
| **Offline release (Path A)** | `deploy/scripts/{init-env,gen-secrets,preflight-env,load-images,fleet,doctor,apply-whitelabel}.sh`, images, compose/Helm, `.env.example`, often `deploy/bin/bun` |
| **Signed install (Path B)** | Plus manifest / minisig / trusted-keys and a host that ships `scripts/release/finhub-install-bundle.sh` |
| **This repo** | Branding, persona pack, compose/Helm overlays, this skill, [`finhub-verify`](../finhub-verify/SKILL.md) |

## Phase 0 — This fork

1. `./scripts/validate-artifacts.sh` from this repo root (exit 0).
2. Optional static preview: [`skills/finhub-brand/SKILL.md`](../finhub-brand/SKILL.md).
3. `WL_REPO` = absolute path of this clone.

## Phase 1 — Bundle and fleet

### 1. Entry

**Path A:** `cd "$DEPLOY_ROOT"` — skip install-bundle.

**Path B only:**

```bash
./scripts/release/finhub-install-bundle.sh \
  --manifest <manifest> \
  --bundle <bundle> \
  --arch amd64 \
  --trusted-keys <trusted-keys>
```

`--arch` is `amd64` or `arm64`, and must match the host. `<trusted-keys>` is the vendor trust file. Do not point it at keys shipped inside the bundle you are installing. Record the version from the manifest. Do not print signature material.

### 2. Initialize and generate secrets

```bash
./scripts/init-env.sh
./scripts/gen-secrets.sh
```

`init-env.sh` creates `.env` from `.env.example` when `.env` is missing. `gen-secrets.sh` fills generated secrets, does not overwrite non-empty values, does not print values, and sets `.env` mode `600`. It does **not** mint `DEPLOYMENT_LICENSE_KEY`, `DEPLOYMENT_LICENSE_CIPHER`, or `LLM_API_KEY`.

### 3. Confirm license, then preflight

Confirm license lines are present (bundled). `LLM_API_KEY` is optional — do not stop for it.

- [ ] `DEPLOYMENT_LICENSE_KEY` (bundled in a default release)
- [ ] `DEPLOYMENT_LICENSE_CIPHER` (same)
- [ ] `LLM_API_KEY` (optional; Admin or `.env` later for real inference)

Continue with:

```bash
./scripts/preflight-env.sh
```

Preflight lists variable **names** when something is still empty; it does **not** require `LLM_API_KEY`. If it fails, stop. Do not start the fleet.

### 4. Images and the only start command

```bash
./scripts/load-images.sh
./scripts/fleet.sh up -d
```

`fleet.sh up -d` runs preflight again. Preflight must pass.

### 5. Doctor

```bash
./scripts/doctor.sh
```

Do not apply white-label overlays while doctor reports a failure. Phase 1 smoke before branding is optional and is not acceptance. Acceptance is Phase 3.

## Phase 2 — White-label (one command)

After doctor is clean:

```bash
./scripts/apply-whitelabel.sh "$WL_REPO"
```

That release command does all of the following. Do not perform them as separate steps.

1. Branding mount (this repo's compose overlay: persona pack, platform-settings file, `branding/assets`).
2. Persona sync (dry-run, then apply `replace_platform` for `persona-templates.json`, with `--config` and `--prune` on both). Templates need a non-empty `avatar_url`. Registration includes `privacy_policy_accepted`.
3. Admin bootstrap (create or reuse the bootstrap admin). The script prints the admin URL. If it writes a one-time password file, that file is mode `600`. Report the path and the mode only. Never print the password or a bearer token.
4. `PUT` of `branding/platform-settings.json` (`product_name` and `login_hero` only).
5. Logo upload from `branding/assets` through the admin logo API.

The compose file the script merges is named by the unpacked release README. Details of what the pin means: [`docs/persona-pack-pin.md`](../../docs/persona-pack-pin.md). What the PUT stores: [`docs/admin-and-whitelabel.md`](../../docs/admin-and-whitelabel.md).

Kubernetes (acceptance DP-02) is not this path. Do not `helm upgrade` as a second way to start. `deploy/helm/` stays in this repo for a later Kubernetes install.

## Phase 3 — Verify

Follow [`skills/finhub-verify/SKILL.md`](../finhub-verify/SKILL.md). The deploy is not done until every Core row is Pass and every other acceptance row is Pass or N/A.

[`docs/smoke-checklist.md`](../../docs/smoke-checklist.md) is a short companion for login and streamed chat. It does not replace the acceptance scores.

## Opt-in, after the stack is up

Default off. Enable only when the operator asks. The compose file name comes from the unpacked release README. These are not start commands and they are not a substitute for `./scripts/fleet.sh up -d`.

- **Email** — [`docs/operations/email-channel.md`](../../docs/operations/email-channel.md). Self-host Reloop. Do not use Reloop Cloud for production.
- **finops-staff** — [`docs/operations/finops-staff.md`](../../docs/operations/finops-staff.md). Keep `FINOPS_STAFF_AUTO_ACT_DISABLED=true` and `FINOPS_STAFF_CLOSED_LOOP_ENABLED=false`. Uncomment `FINOPS_STAFF_*` stubs, then re-run `./scripts/gen-secrets.sh` (names only on stdout).
- **Monitoring** — [`skills/finhub-monitoring/SKILL.md`](../finhub-monitoring/SKILL.md).
- **Identity OAuth** — [`deploy/oauth-provider.env.example`](../../deploy/oauth-provider.env.example). `OAUTH_PROVIDER_ENABLED=true` only when asked. Register the client with the tool the release README names. This skill does not deploy an embed worker.
- **Honeytokens** — [`skills/finhub-honeytokens-setup/SKILL.md`](../finhub-honeytokens-setup/SKILL.md), then [`skills/finhub-honeytokens-verify/SKILL.md`](../finhub-honeytokens-verify/SKILL.md).

## Troubleshooting

| Symptom | What to do |
|---------|------------|
| Missing `finhub-install-bundle.sh` on a pack-release tree | Use **Path A**. Not an error. |
| A Path A contract script is missing | Stop. Report the name. Do not improvise a shorter sequence. |
| `preflight-env.sh` lists names | Fill those names. Run `./scripts/preflight-env.sh` again. Do not start the fleet. |
| License rejected | Use the bundled pair from the release `.env.example`. Never substitute random hex. If that fails, ask for a newer complete release. |
| LLM errors or empty replies | Set `LLM_API_KEY` in `.env` or configure model `api_key` in Admin; `LLM_BASE_URL` when required. A mock or lab model is not a production model. |
| Branding still upstream | Re-run `./scripts/apply-whitelabel.sh "$WL_REPO"` only when doctor is clean. Do not PUT by hand. If it reports kept Admin edits, the operator decides whether to pass `--force-platform-settings`. |
| Persona sync: config path required, or `avatar_url` too short | The pack `avatar_url` must be non-empty. Re-run `apply-whitelabel.sh` (it passes `--config /pack/persona-pack.json --prune`). Do not invoke the sync with only `--dry-run`. |
| Admin login 200, platform-settings 401 | Gateway admin routes want the browser cookie. The script uses identity `:26101` for Bearer when the gateway is `localhost:26100`. Otherwise pass `--admin-api http://127.0.0.1:26101`. |
| Persona picker shows the full catalog | The apply script's persona sync did not apply. Read its log. Do not compose-merge a second overlay by hand. |

## Teardown

Confirm with the operator first.

```bash
./scripts/fleet.sh down
```

Add a volume wipe only when the operator agrees. This clone can stay.

## Hard rules

- Do not invent `DEPLOYMENT_LICENSE_KEY` or `DEPLOYMENT_LICENSE_CIPHER`. Do not invent `LLM_API_KEY`; leave empty unless the operator supplies one.
- No install stop for `LLM_API_KEY`. Run `./scripts/preflight-env.sh` after gen-secrets.
- Do not skip preflight.
- `./scripts/fleet.sh up -d` is the only start command.
- White-label is `./scripts/apply-whitelabel.sh "$WL_REPO"` after doctor is clean, then `finhub-verify`. Re-run it after every upgrade; it keeps copy and logo edited in Admin.
- Upgrades refresh the bundled license from the new release (`upgrade-offline-release.sh`).
- OAuth, email, finops-staff, honeytokens, and monitoring stay off unless asked. Do not enable unattended auto-act or closed-loop.
- Release README wins only on compose file names.
- Path A does not require `finhub-install-bundle.sh`.

## Report back

- Delivery shape (**Path A** or **Path B**), release version, `DEPLOY_ROOT`, `WL_REPO`.
- Which contract commands ran, in order. For Path A, do **not** list install-bundle as missing. Name any Path A script that was missing.
- Human checklist: present or still waiting. Names only.
- `apply-whitelabel.sh`: admin URL, password file path and mode if it wrote one. Never the password.
- `finhub-verify`: Core Pass / Core Fail / other Pass / other N/A, and whether the gate passed.
- Opt-in features: enabled or left off.
