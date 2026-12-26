[English](./smoke-checklist.md) | [简体中文](./smoke-checklist.zh-CN.md) | [繁體中文](./smoke-checklist.zh-TW.md)

# Smoke checklist

Short companion after `./scripts/doctor.sh` is clean and `./scripts/apply-whitelabel.sh "$WL_REPO"` has finished. It does not replace [`skills/finhub-verify/SKILL.md`](../skills/finhub-verify/SKILL.md), which scores [`docs/acceptance.md`](./acceptance.md).

## Infrastructure

- [ ] `./scripts/fleet.sh up -d` is the start that is running, and `./scripts/doctor.sh` is clean.
- [ ] Login / app URL responds (your configured host, e.g. `https://hub.example.com`).

## Core product (Phase 1)

- [ ] Sign in with bootstrap or configured admin credentials.
- [ ] Send a chat message and receive a **streamed** assistant reply (tokens/chunks arrive over time — not only a single blocking response).

## Branding (Option B)

- [ ] Splash and login show **your** `product_name` and `login_hero` from `branding/platform-settings.json` (not upstream default product strings).
- [ ] Login mark is the file uploaded in **Admin → Platform settings**. The seed `logo_url` alone does not set it. See [`admin-and-whitelabel.md`](./admin-and-whitelabel.md).
- [ ] `GET /platform/settings` matches the seed for `product_name` and `login_hero`. Browser titles follow the Chinese product name. `auth_login` / `auth_register` are preview-only.

## Persona pack

- [ ] `PERSONA_TEMPLATE_CONFIG_PATH` points at your mounted `persona-templates.json`.
- [ ] `./scripts/apply-whitelabel.sh` completed the persona sync (`replace_platform`). Do not run a separate compose sync.
- [ ] Persona picker lists **only** templates from your pack (no full default catalog clutter).
- [ ] Default role matches the template with `is_default: true` in your JSON (e.g. **General**).

## Validation before deploy

- [ ] `./scripts/validate-artifacts.sh` exits 0 on the fork.
- [ ] Optional: `python3 scripts/preview-login.py` and review `artifacts/brand-preview/login-preview-en.html`.

## Brand preview vs live login (after Phase 2)

- [ ] Generate local reference PNGs: `python3 scripts/capture-preview-screenshots.py` (see [`scripts/README.md`](../scripts/README.md)).
- [ ] Capture **deployed** login screenshots (desktop + mobile) at your public URL.
- [ ] Compare product name, logo/mark, login hero copy, auth titles, and theme colors against `artifacts/brand-preview/login-preview-*.png`.
- [ ] Treat differences in layout, fonts, or optional chrome as expected unless branding seed or assets are wrong — preview is labelled **approximate** ([`docs/brand-preview.md`](./brand-preview.md)).

## Email channel (only if Reloop connector enabled)

- [ ] `email-connector` healthy (`GET /internal/health` on port `26464` or release doctor).
- [ ] Admin → Channels → Email saved; `POST /internal/test-connection` succeeds (service token).
- [ ] Status shows `transport_ready` and `domain_verified` (and `webhook_configured` when wired).
- [ ] API smoke: provision → bind → inbound mail updates `last_inbound_at` (see [email channel](./operations/email-channel.md)).

## OAuth (only if Phase 1.5 ran)

- [ ] `operator.identity.oauth_provider_enabled: true` in `config/features.yaml` (or explicit `OAUTH_PROVIDER_ENABLED=true` override) and issuer URLs match your host.
- [ ] OAuth authorize endpoint does not return "provider disabled" 404.

## Honeytokens (only if the release config enrolls tenants)

The shipped setting is `enabled: false` with `tenants: {}`. An empty tenant list registers no routes. Leave this section unchecked in that case. When someone turns the path on, it passes only if a scanner has actually loaded the bundle. See [capabilities](./capabilities.md#honeytokens).

- [ ] Mode is `shadow` or `alert`, unless false-positive review has already accepted `deny`.
- [ ] Setup placed the bundle where each scanner reads it, and a scanner has loaded that bundle.
- [ ] A controlled trip shows up in that scanner's record. A console `enabled` flag does not pass this item.
- [ ] **[GAP / future bar]** New tenants are included without pasting each tenant id into config — requires wildcard `all_tenants` (design only; not shipped). Until then, list each tenant UUID in `config/services.yaml`.

## Cold-path bar (product)

A new customer or agent should reach branded login chrome and a pruned persona pack **without editing chatkit source**, given: the unpacked release, this repo path, the release license (bundled). `LLM_API_KEY` is optional at install.
