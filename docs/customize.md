[English](./customize.md) | [简体中文](./customize.zh-CN.md) | [繁體中文](./customize.zh-TW.md)

# Customize your white-label FinHub

All customer-facing **seed** changes for a typical v1 deploy live **in this repository** — no chatkit-web or chatkit-middleware forks required. After the stack is up, day-2 logo, wording, and preset skills are changed in the FinHub admin console. Boundaries: [`admin-and-whitelabel.md`](./admin-and-whitelabel.md).

Customization has three layers. **L0** is the vendor release (images, compose/Helm, `.env.example` with the bundled license). **L1** is this repo, versioned in Git and applied with `./scripts/apply-whitelabel.sh "$WL_REPO"`; re-run it after every upgrade or repo change. **L2** is what operators change in the admin console; re-applying L1 keeps those edits. Details: [Three layers](./admin-and-whitelabel.md#three-layers).

## 1. Product name and login hero

Edit [`branding/platform-settings.json`](../branding/platform-settings.json):

- `product_name`, `login_hero` (required), and `auth_login`, `auth_register`, `family_line`, `auth_show_marquee` (when present) — written by the apply script. A re-run writes them again only where nobody edited the same fields in **Admin → Platform settings**; use `--force-platform-settings` to make Git win.
- `document_titles`, `logo_url` — kept for this repo's validator and static preview, not sent. Browser titles follow the Chinese product name. The file name in `logo_url` picks which image in `branding/assets/` is uploaded.

Run `./scripts/validate-artifacts.sh` after edits.

## 2. Logos and static brand

Replace files under [`branding/assets/`](../branding/assets/) for the local preview (mark, wordmark, favicon, OG).

The running login mark is the file uploaded through the admin logo API (`/platform-uploads/...`). The apply script uploads it on first install and again when the image file changes, unless an operator replaced the logo in Admin. Mounting `branding/assets/` alone does not set `logo_url`.

Persona `avatar_url` values in the default pack are `/static/branding/acme-mark.svg`. The compose overlay mounts `branding/assets/` on `api-gateway` at `/usr/share/nginx/html/static/branding`, which is the directory nginx serves for that URL. After a request, the response content-type must be `image/*`.

## 3. Persona starter pack

Edit [`persona-templates.json`](../persona-templates.json):

- Keep `"sync_mode": "replace_platform"` for one-shot prune
- Set exactly one template with `"is_default": true`
- Use `template_format`: `soul_identity` with `soul_template` and `identity_template`
- `avatar_url` may be empty or point at your hosted avatars

See [`persona-pack-pin.md`](./persona-pack-pin.md) for pin + sync steps.

## 4. Host, TLS, and ingress

- **Compose** — set public URL in your release `.env` and reverse proxy; use `ADMIN_BASE` when seeding platform settings (see `deploy/compose/README.md`).
- **Helm** — override `ingress.hosts` in `deploy/helm/values-whitelabel.yaml` (default example: `hub.example.com`).

Do not hardcode vendor reference hostnames as **required** defaults in your fork unless that is your real production host.

## 5. Theme tokens (optional)

[`branding/theme-tokens.json`](../branding/theme-tokens.json) is a **design SoT** for your team (`_consumed_by_chatkit: false`). Upstream may not apply these keys until platform theme support exists.

## 6. OAuth (opt-in)

Only if you need Identity as an OAuth provider for embed or third-party RPs:

- Copy [`deploy/oauth-provider.env.example`](../deploy/oauth-provider.env.example) into your release env
- Follow **Phase 1.5** in [`skills/finhub-deploy/SKILL.md`](../skills/finhub-deploy/SKILL.md)

Default FinHub white-label path does **not** require OAuth.

## 7. Durable execution (Compose default)

White-label Compose deploys the `durable-execution` profile and turns on background work started from chat by default. The other runtime gates stay off until you set them in `.env`.

- Reference block: [`deploy/durable-execution.env.example`](../deploy/durable-execution.env.example)
- `apply-whitelabel.sh` sets the same defaults in `deploy/.env` itself (it does not read that file) and keeps profiles and explicit values you already chose. Release 1.1.37 and older do not set them
- Detail: [Durable execution](./capabilities.md#durable-execution)

Helm durable-execution workload is **out of scope** in this repo for Phase 1.

## 8. Declare enabled capabilities

List the Opt-in and "this release" acceptance IDs this deploy turns on in [`deploy/enabled-capabilities.json`](../deploy/enabled-capabilities.json), for example `{"version": 1, "enabled": ["MR-03"]}`. IDs come from [`acceptance.md`](./acceptance.md); how to turn each one on is in [`capabilities.md`](./capabilities.md). The file does not switch anything on by itself. `apply-whitelabel.sh` lists it, and the release `./scripts/finhub-verify.sh` then requires each declared row to reach Pass; undeclared rows stay N/A.

## 9. Deploy

Give your agent:

- A different offline tarball URL (the default is in [`tarball.md`](./tarball.md))
- Path to this fork
- Admin credentials for platform-settings PUT

Load [`skills/finhub-deploy/SKILL.md`](../skills/finhub-deploy/SKILL.md).

## 10. Optional later

- Knowledge / resource seeds under `data/` (not in v1 template)
- Full CSS theme consumption from `theme-tokens.json`
- Additional persona roles — keep slugs unique and re-run sync after changes
