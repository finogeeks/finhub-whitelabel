[English](./admin-and-whitelabel.md) | [简体中文](./admin-and-whitelabel.zh-CN.md) | [繁體中文](./admin-and-whitelabel.zh-TW.md)

# Admin console vs this white-label repo

FinHub already lets an admin change logo and wording, and pull preset skills, from the admin UI. This repo does not replace those screens. It seeds **persona templates**, the **product copy**, and the **logo**. Copy and logo share one store with the admin screens, so `apply-whitelabel.sh` decides on each run which side owns them.

Checked against identity-service `GET/PUT /admin/config/platform-settings`, `POST /admin/config/platform-settings/logo`, and skill-service `POST /admin/skills/sync-preset`.

## Three layers

| Layer | Where it lives | Who changes it | Survives a re-apply or upgrade |
| --- | --- | --- | --- |
| **L0 — release** | Offline release: images, compose/Helm, `.env.example` (with the bundled license), `config/features.yaml` (release `<MIN_FEATURES_YAML_RELEASE>`+), `config/services.yaml` | Vendor | Replaced by the next release. Secrets in `.env` are kept; untouched legacy default flag lines are migrated by `upgrade-env.sh` (which never strips `DURABLE_EXECUTION_*`, `FINCLAW_GUEST_FLAT_WORKSPACE`, or `PLATFORM_POOL_ISOLATION_READY`); a bundled license refreshes from the new release. `upgrade-offline-release.sh` three-way merges `config/features.yaml` (untouched defaults adopt the new release; customer edits and the `# whitelabel-defaults-applied: durable_execution` marker carry forward; a second upgrade run keeps post-upgrade edits). If `config/.features.yaml.shipped` cannot be read, the merge reports `WARN_BASELINE_UNREADABLE` and does not adopt new defaults. Upgrade comments out `AUTH_MODE` lines that are not `mixed`, and `AGENT_MODE=emulated`, including `export` and leading-space forms, because those lines had no effect before; `doctor.sh` warns about both. `AUTH_MODE=local` is also commented out, and the site stays `mixed` as on main. After the upgrade, uncomment `AUTH_MODE=oidc` if you really use OIDC, or `AGENT_MODE=emulated` if you really use the emulated agent. `doctor.sh` queries `identity.identity_providers` for an enabled OIDC provider. Legacy per-service YAML edits migrate using the packed release Compose baseline and main's full precedence: a non-empty process env only when that deployment actually passed the variable, otherwise a non-empty Compose or Helm default that deployment injected, then the legacy file that reader mounted and consumed, then the default. The packed override mounts all of `./config` into ag-ui-server, identity-service, skill-service, and persona-service. When readers disagree, the upgrade writes per-service `CHATKIT_PIN_<SERVICE>_<ENV>` values. A documented env var beats a pin; editing `config/features.yaml` does not. Delete the pin to adopt the shared value. After editing `config/features.yaml`, recreate the stack with `./scripts/fleet.sh up -d --force-recreate`. |
| **L1 — this repo** | `branding/`, `persona-templates.json`, `deploy/compose/` & `deploy/helm/` overlays, `deploy/enabled-capabilities.json` (plus reference templates `deploy/features.yaml.example` and `deploy/durable-execution.env.example`, not read directly by `apply-whitelabel.sh`) | Your fork, in Git | Re-run `./scripts/apply-whitelabel.sh "$WL_REPO"` after every upgrade or repo change. |
| **L2 — admin console** | identity `platform_settings`, tenants, skills, models | Operators, at runtime | Kept. A re-apply does not overwrite copy or logo edited in Admin. |

## What does not collide

| Admin action | Store | This repo |
| --- | --- | --- |
| **Sync preset skills** (skill catalog) | skill-service catalog volume + platform skill rows | Does not mount a catalog, does not call sync-preset, does not hide skills |
| **Persona pack** pin + `replace_platform` | Platform persona templates (`tenantId` null) only | `persona-templates.json`. Each apply replaces the platform templates with the pack; tenant and user personas are not touched. |
| **Upload / remove logo** | `platform_settings.logo_url` → `/platform-uploads/...` | Uploaded from `branding/assets/` by the apply script; see the rule below |
| **Edit product name, login hero, form copy** | Same `platform_settings` row | Written by the apply script; see the rule below |

Preset-skill sync and a white-label deploy can run in either order. Repeating skill sync does not reset branding or the persona pack. The persona prune does not install, hide, or delete skills.

The Compose profile name `persona-skill` is the release **persona** stack. It is not `POST /admin/skills/sync-preset`.

Offline catalogs: the admin button downloads the release `catalog_seed` URL (or your internal mirror). That is a network/release concern. This repo does not change that URL.

## Branding: one row, two writers

Runtime source of truth is identity `site_config` key `platform_settings`, edited under **Admin → Platform settings**.

The apply script sends these keys from [`branding/platform-settings.json`](../branding/platform-settings.json):

| Seed key | Live effect |
| --- | --- |
| `product_name`, `login_hero` | Written (required). |
| `auth_login`, `auth_register`, `family_line`, `auth_show_marquee` | Written when present. Empty strings clear a line. |
| `logo_url` | Not sent. Its file name picks which image in `branding/assets/` is uploaded; otherwise the first image is used. |
| `document_titles` | Not sent. Browser titles follow the Chinese product name. |

### Who wins on a re-run

The apply script stores what it last wrote in `.finhub-whitelabel-state.json` in the release root, then compares three values for the copy and, separately, for the logo:

| Live value compared with the last apply | Result |
| --- | --- |
| Same (nobody edited that field in Admin) | That field takes the Git seed, so repo changes reach the deploy. Other fields are decided on their own. The logo is re-uploaded only when the image file changed and the apply record still has our file fingerprint. |
| Different (edited in Admin) | That field keeps the Admin value; the script names the kept fields. Untouched fields can still take the seed. |
| No record yet | Copy is written when the platform still has the default name or already matches the seed. The logo is uploaded when none is set. Otherwise the live value is kept. |

Flags:

- `--force-platform-settings` — write the Git seed and upload the logo even over Admin edits.
- `--preserve-platform-settings` — do not PUT copy or upload the logo; record a baseline only for fields that already match the seed, so a later auto run has a safe last value. Personas and overlays still apply.

[`branding/theme-tokens.json`](../branding/theme-tokens.json) stays a design reference (`_consumed_by_chatkit: false`).

## How to operate

1. **First install** — after `doctor.sh` is clean, `./scripts/apply-whitelabel.sh "$WL_REPO"` mounts branding, syncs personas, bootstraps the admin, writes the copy, and uploads the logo. Do not do those as separate steps.
2. **Day-2 copy or logo** — use **Platform settings**. Later re-applies keep those edits.
3. **Git as source of copy** — edit the seed and re-run the apply script. If an operator edited the same fields in Admin, the script keeps them and says so; re-run with `--force-platform-settings` once you decide Git wins.
4. **Upgrade** — run the release upgrade script, then `./scripts/apply-whitelabel.sh "$WL_REPO"` again. L2 edits stay.
5. **Preset skills** — use **Sync preset skills** whenever the catalog pin should refresh. Do not expect `persona-templates.json` to change the skill market.
6. **Personas** — keep the pin and the replace in [`persona-pack-pin.md`](./persona-pack-pin.md). That picker is not the skill catalog.
