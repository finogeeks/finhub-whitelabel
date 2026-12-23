# Set up FinHub for the person you work with

Version: 2 (2026-12-16). Supersedes the nine-step edition; this file has **ten numbered steps (0–9)**.

You are a coding agent with a shell, and the person is in this chat. FinHub is an enterprise-grade, multi-tenant agent governance platform that runs on-premises on the customer's own servers. This repository, `finogeeks/finhub-whitelabel`, is the public white-label template: branding, persona pack, and deploy overlays. The install scripts and container images ship in the **vendor offline release**, not in this repository. Complete the documentation preflight below before any deployment action, then follow the numbered steps in order, running each **Check** before moving on.

This file is the Docker Compose install path. **Kubernetes is not this path**: do not run `helm upgrade` or any Helm install as another way to start FinHub.

A default release ships a bundled deployment license in `.env.example` (copied by `init-env.sh`). `LLM_API_KEY` is **optional** at install: preflight, `fleet.sh`, and `apply-whitelabel.sh` do not require it. Configure real inference **in Admin after install** — Admin writes the database config, which is primary. `.env` only **seeds** that database config at first init; editing `.env` afterwards does not change the running configuration.

**Check you have all of it.** This file has an unnumbered documentation preflight, ten numbered steps (0–9), and its last line is `End of setup file.` If you see fewer steps or no such line, you were given a summary or a truncated copy. Do not start. Fetch the exact file with `curl -fsSL https://raw.githubusercontent.com/finogeeks/finhub-whitelabel/main/docs/agent-setup.md` and read all of it.

**Required second fetch.** The default tarball URL is **not** in this file. Before step 0 or any download, run:

```sh
curl -fsSL https://raw.githubusercontent.com/finogeeks/finhub-whitelabel/main/docs/tarball.md
```

That file is a single `https://…tar.gz` line. If this curl fails, or the body is not one `https://` URL ending in `.tar.gz`, stop and tell the person. Do not invent a URL, do not reuse a URL from memory or from an older `agent-setup.md`, and do not read the URL from a clone that you have not just confirmed matches `main`.

## Rules for you

- Never invent `DEPLOYMENT_LICENSE_KEY` or `DEPLOYMENT_LICENSE_CIPHER`. A default release includes a bundled license pair in `.env.example` (marked `# deployment-license-source=bundled`). Never invent `LLM_API_KEY` either; leave it empty at install unless the person supplies a real key.
- Never print secrets, license material, passwords, bearer tokens, or signature material to the chat, logs, or any report. Refer to them by variable **name** only. The single exception is the access handoff file (step 9, Part 2): a mode-`600` file written for the person may contain the bootstrap password; the chat still gets only its **path**.
- Do not install Docker, Docker Compose, `openssl`, `bun`, or any other system toolchain without asking the person first. Check what is already installed. When the person consents to a Docker install, use Appendix A. An offline `deploy/` tree that ships `deploy/bin/bun` does **not** need a host-wide Bun install.
- On any error or failed check, stop that step and show the person the exact command output (with secret values redacted). Do not work around a failure, skip a step, or replace a missing script with another command.
- Do not silently edit shell profiles (`~/.bashrc`, `~/.zshrc`, `~/.profile`) or agent/IDE config files. Ask first and show the exact change.
- Do not rely on `cd` persisting between shell calls; pass explicit paths or chain commands inside one shell invocation.
- Optional features stay **off** unless the person asks: email (Reloop), finops-staff, monitoring, identity OAuth, and honeytokens. Exception: in releases newer than 1.1.37, `apply-whitelabel.sh` adds the `finops-staff` profile itself, read-only; that is expected. Never enable unattended finops-staff auto-act or closed-loop.
- Do not commit `.env`, password files, or verify reports to git.
- **Judge results by observable evidence, never by HTTP status alone.** The SPA gateway serves `index.html` with status 200 for missing paths, and governance denials arrive as HTTP 200 with an in-stream SSE `RUN_ERROR`. A 200 is not a Pass; read the body, the content-type, or the SSE terminal event.
- **Automated scorer output is a claim, not a conclusion.** Confirm every Fail and every chat-related Pass against captured SSE terminal events before recording it (step 9).
- Do not kill long-running steps early. Step 4 lists expected durations; a quiet `load-images.sh` for several minutes is normal.

---

## Before any deployment action: read the repository documentation

Do not download, install, or configure anything until you have read and understood the repository documentation that governs this install. This is a prerequisite, not an optional warm-up: the contracts you will rely on (single start command, license/LLM policy, configuration hierarchy, branding precedence, the acceptance gate) are defined across these files. Acting without them produces wrong conclusions and broken white-label deliveries.

Fetch each file with `curl -fsSL https://raw.githubusercontent.com/finogeeks/finhub-whitelabel/main/<path>`, or read it from an existing clone. For `docs/tarball.md`, prefer the raw `main` fetch: a clone may be stale, and that one-line file is the moving URL. Read the edition in the person's language when one exists (`.zh-CN.md` / `.zh-TW.md`); the English edition is the fallback.

| Document | Why you must read it before deploying |
|------|--------|
| `README.md` | What this repository ships vs what the vendor offline release ships; repo layout. |
| `docs/tarball.md` | One line: the current default linux-amd64 tarball URL. Fetch it from raw `main`. Do not copy a URL from an older `agent-setup.md` or from a stale clone. |
| `docs/agent-deploy-runbook.md` | The deployment runbook: the operational sequence and expectations behind the steps in this file. |
| `docs/platform.md` | Platform architecture: services, gateway, admin API, and where configuration lives (Admin/DB primary; `.env` seeds once at first init). |
| `docs/admin-and-whitelabel.md` | Admin model and white-label mechanics: what `apply-whitelabel.sh` owns, and the per-field precedence of Admin edits vs Git seeds. |
| `docs/capabilities.md` | Which capabilities exist in this build; the basis for N/A decisions in step 9. |
| `docs/smoke-checklist.md` | Post-install smoke expectations, including governance checks. |
| `docs/customize.md` | **Only if the person chose customized branding** (step 0 question 2): how to edit branding assets and the persona pack correctly. |
| `docs/acceptance.md` + `skills/finhub-verify/SKILL.md` | Required in full before step 9 — they define what "done" means. Read them here if you can; step 9 re-checks that you did. |

Precedence: this file remains the install-path contract. If a repository document disagrees with this file about install procedure, this file wins; the unpacked release README / `OFFLINE-INSTALL.md` wins **only** on compose file names; `docs/acceptance.md` and the verify skill win on verification details (step 9).

**Check:** You can state, without re-reading: (1) the only start command, and why Helm and bare `docker compose up` are forbidden; (2) where inference configuration lives, and why editing `.env` after install does not take effect; (3) what `apply-whitelabel.sh` owns vs what Admin edits own; (4) what makes the deploy "done" (the step 9 gate); (5) you fetched `https://raw.githubusercontent.com/finogeeks/finhub-whitelabel/main/docs/tarball.md` and the current tarball URL is that one line. List any document you could not fetch. If `docs/tarball.md` cannot be fetched from raw `main`, stop. If another core document (runbook, platform, admin-and-whitelabel) is missing from both raw fetch and clone, stop and tell the person — do not improvise the contract from memory.

---

## 0. Prerequisites: resources, Docker, and what to ask the person

Confirm the host can run FinHub **before** downloading 6.3 GiB, and collect the answers you need. Requirements below were observed on release 1.1.37 (30 containers, idle); size up for production concurrency.

| Requirement | Value |
|------|--------|
| Architecture | `x86_64` (`uname -m`). No built-in arm64 URL; on any other arch, stop and say so. |
| CPU / RAM | 4 vCPU / 8 GiB minimum; 8 vCPU / 16 GiB recommended. Observed idle: ~2.6 GiB container memory total. |
| Free disk | **≥ 60 GiB** on the unpack parent's filesystem (100 GiB comfortable). Observed footprint: 6.3 GiB tarball + ~12 GiB unpacked tree + ~23 GiB loaded images ≈ 51 GiB. |
| Ports | 26100 (gateway) and 26101 (admin API) free. |
| Docker | Engine running, `docker compose` plugin **v2 or later** — any v2+ version string (v2.x … v5.x) satisfies this; do not require the literal string "v2". |
| Outbound network | Reachable: the tarball host (Tencent COS), `github.com` and `raw.githubusercontent.com` (clone + docs). |

Check the host (non-mutating):

```sh
uname -m
nproc
free -h | head -2
df -h /opt "$HOME" 2>/dev/null
docker version --format '{{.Server.Version}}' || true
docker compose version || true
ss -tln 2>/dev/null | grep -E ':26100|:26101' || true
```

**If Docker or the compose plugin is missing, or the daemon is not running:** tell the person, show the Appendix A options for their distribution, and ask for consent. Install only after they agree, then re-run the checks. Do not leave the person stuck: a missing prerequisite with no install path is a dead end for non-expert users.

**Ask these five questions together and wait**, unless the person already answered them in the same message. Downloading and unpacking (step 1) does **not** wait on these answers; cloning and applying branding do.

1. **White-label clone:** Where should the clone of `https://github.com/finogeeks/finhub-whitelabel` go (suggest `$HOME/src/finhub-whitelabel`), or where is an existing clone?
2. **Branding:** Is the branding already customized in that clone (product name, login hero, logo, persona pack), or should the repository seeds in `branding/` and `persona-templates.json` be used as they are?
3. **Access:** Is this the person's local machine or a remote server, and from where will they open the UI (this browser / public IP / domain)? Record the URL the person can actually reach — it becomes `APP_URL` in step 8. For slow or cross-border links, offer an SSH tunnel instead of direct access: `ssh -L 26100:localhost:26100 <user>@<server>`, then browse `http://localhost:26100`.
4. **LLM:** Do they have an inference API key? Collect **provider base URL, model name, and key together** (all optional at install; a key without its base URL/model is not usable). Never print the key back.
5. **Admin:** Which email should be the administrator? The bootstrap default is `admin@example.com`; note their choice for the final report.

**Check:** the documentation preflight is complete; arch is `x86_64`; disk and ports meet the table; Docker answers are recorded (present, or consent obtained and install done); all five answers are in or explicitly deferred by the person.

---

## 1. Download and unpack the built-in release

There is one install shape: the pack-release tarball named in [`docs/tarball.md`](./tarball.md). Do **not** ask for a manifest, a `.minisig`, trusted keys, `finhub-install-bundle.sh`, or where to put the archive. That script is not part of this install. If the unpacked tree does not contain it, continue.

Re-fetch `docs/tarball.md` from raw `main` in this step even if you already read it in the preflight. Do not reuse a URL remembered from an older `agent-setup.md` or from a clone.

| Item | Value |
|------|--------|
| Tarball | The single URL from raw `main` `docs/tarball.md`. If the person pasted a different `chatkit-offline-release-*.tar.gz` URL, that override wins. |
| Architecture | `linux-amd64` (`uname -m` must be `x86_64`). There is no built-in arm64 URL. If the host is not `x86_64`, stop and say so. |
| Unpack parent | `/opt/finhub/release` when that directory is writable; otherwise `$HOME/finhub/release` |
| White-label clone | The path from question 1. |
| Branding | The choice from question 2. Use the repository seeds only when they say so. |

If the download URL returns 403/404, the temporary bucket link may have expired: stop and ask the person for a current release URL; do not substitute another package. Update `docs/tarball.md` on `main` when the vendor publishes a new object.

If the person already wants an optional feature (email, finops-staff, monitoring, OAuth, honeytokens), note it and leave it for after the stack is verified.

Download and unpack only when `deploy/scripts/fleet.sh` is not already present under the unpack parent. The tarball is ~6.3 GiB: run the download where a long transfer survives (background job or a persistent shell), and resume with `curl -C -` if it drops.

```sh
# Default URL is the only line in docs/tarball.md on raw main.
URL="$(curl -fsSL https://raw.githubusercontent.com/finogeeks/finhub-whitelabel/main/docs/tarball.md | tr -d '[:space:]')"
# If the person pasted a different chatkit-offline-release-*.tar.gz URL, replace URL with that value now.
case "$URL" in
  https://*.tar.gz) ;;
  *) echo "ERROR: docs/tarball.md is missing or is not a single https://…tar.gz URL" >&2; exit 1 ;;
esac
PARENT="/opt/finhub/release"
mkdir -p /opt/finhub/download "$PARENT" || PARENT="$HOME/finhub/release"
mkdir -p "$(dirname "$PARENT")/download" "$PARENT"
TAR="$(dirname "$PARENT")/download/$(basename "$URL")"
if ! find "$PARENT" -mindepth 4 -maxdepth 4 -type f -path '*/deploy/scripts/fleet.sh' | grep -q .; then
  curl -fL --retry 3 -C - -o "$TAR" "$URL"
  tar -xzf "$TAR" -C "$PARENT"
fi
TOP="$(find "$PARENT" -mindepth 1 -maxdepth 1 -type d -name 'chatkit-offline-release-*' | head -1)"
DEPLOY_ROOT="$TOP/deploy"
```

**Verify integrity.** If the release notes or download page publish a sha256 for the tarball, check it before unpacking (`sha256sum "$TAR"` and compare). After unpacking, run the in-package checksum verification from the release root when a `CHECKSUMS` file is present (`sha256sum -c CHECKSUMS`, ignoring lines for files not shipped). Report any mismatch and stop; do not install from a corrupt tree.

Ignore any `finhub-install-bundle.sh` instructions inside the package `OFFLINE-INSTALL.md`. That file wins **only** on compose file names.

**Check:** `DEPLOY_ROOT` is set to an absolute path, the tarball checksum (when published) matched, and in-package checksums passed or the file is absent.

---

## 2. Check the host and the files (non-mutating)

Run checks that do not change the machine:

```sh
docker version --format '{{.Server.Version}}' || true
docker compose version || true
command -v openssl && openssl version || true
command -v bun && bun --version || true
uname -m
```

**Check:**
- Docker Engine responds and `docker compose version` reports the Compose plugin, **v2 or later** (v2.x through v5.x are all fine). If Docker or the plugin is missing or the daemon is not running, return to the step 0 install-with-consent branch.
- `openssl` is present. Host `bun` is optional when the release ships `deploy/bin/bun` (pack-release packages do).
- `uname -m` agrees with the package arch (`x86_64` → `amd64`, `aarch64`/`arm64` → `arm64`).

Confirm the contract scripts under `DEPLOY_ROOT` from step 1 (names only):

```sh
ls "$DEPLOY_ROOT"/scripts/init-env.sh \
   "$DEPLOY_ROOT"/scripts/gen-secrets.sh \
   "$DEPLOY_ROOT"/scripts/preflight-env.sh \
   "$DEPLOY_ROOT"/scripts/load-images.sh \
   "$DEPLOY_ROOT"/scripts/fleet.sh \
   "$DEPLOY_ROOT"/scripts/doctor.sh \
   "$DEPLOY_ROOT"/scripts/apply-whitelabel.sh
```

**Check:** Every path in that list exists. A missing `scripts/release/finhub-install-bundle.sh` is expected. Do not stop for it, and do not replace a missing contract script with `docker compose up`, a hand-written `.env`, or a skipped preflight.

---

## 3. Prepare the white-label clone

Use the clone path from step 0 question 1. If that path is not already a git clone:

```sh
mkdir -p "$(dirname "$WL_REPO")"
git clone https://github.com/finogeeks/finhub-whitelabel "$WL_REPO"
```

If the clone already exists, do not pull, reset, or overwrite it without asking; it may hold the person's branding.

From the clone root, validate the artifacts:

```sh
cd "$WL_REPO" && ./scripts/validate-artifacts.sh
```

**Check:** `validate-artifacts.sh` exits 0. Set `WL_REPO` to the **absolute** path of this clone and use it in step 8. If they said the branding still needs customizing, stop and ask whether to customize first (guide: `docs/customize.md` in the clone) or continue with the seeds. If they chose the seeds, continue with `branding/` and `persona-templates.json` as they are. Do not apply a different brand than the one they chose.

---

## 4. Bring up the release

All later steps run from **`DEPLOY_ROOT`** (the `deploy/` directory from step 1). The only start command is `./scripts/fleet.sh up -d`. The package `OFFLINE-INSTALL.md` / README wins **only** on compose file names.

From `DEPLOY_ROOT`, in order:

1. `./scripts/init-env.sh`
2. `./scripts/gen-secrets.sh`
3. Confirm `DEPLOYMENT_LICENSE_KEY` / `DEPLOYMENT_LICENSE_CIPHER` are present (bundled); `LLM_API_KEY` may stay empty
4. `./scripts/preflight-env.sh`
5. `./scripts/load-images.sh`
6. `./scripts/fleet.sh up -d`
7. `./scripts/doctor.sh`
8. `./scripts/apply-whitelabel.sh "$WL_REPO"`
9. finhub-verify (step 9)

Expected durations (do not kill a step that is inside its window): `load-images.sh` several minutes (≈23 GiB of images); `fleet.sh up -d` tens of seconds, with the chat runtime ready a few seconds after the containers start; `doctor.sh` under a minute; `apply-whitelabel.sh` tens of seconds.

---

## 5. Initialize the environment and generate secrets

```sh
cd "$DEPLOY_ROOT" && ./scripts/init-env.sh
cd "$DEPLOY_ROOT" && ./scripts/gen-secrets.sh
```

`init-env.sh` creates `.env` from `.env.example` when `.env` is missing. On a default release it confirms that a bundled deployment license is already present (never prints the key or cipher). `gen-secrets.sh` fills generated secrets, does not overwrite non-empty values, does not print values, and sets `.env` mode `600`. It does **not** mint `DEPLOYMENT_LICENSE_KEY`, `DEPLOYMENT_LICENSE_CIPHER`, or `LLM_API_KEY`.

If the person supplied LLM values in step 0, write `LLM_API_KEY`, `LLM_BASE_URL`, and `LLM_MODEL` into `.env` now (before first init seeds the database). If they did not, leave them empty; configuration happens in Admin later.

**Check:** Both commands exit 0, and `.env` exists with mode `600`:

```sh
cd "$DEPLOY_ROOT" && ls -l .env
```

Confirm the license is present (names only, never values). `LLM_API_KEY` may be empty:

```sh
cd "$DEPLOY_ROOT" && for k in DEPLOYMENT_LICENSE_KEY DEPLOYMENT_LICENSE_CIPHER; do
  if grep -Eq "^[[:space:]]*${k}=.+" .env; then echo "$k: present"; else echo "$k: waiting"; fi
done
```

If either license line is `waiting`, stop and ask for a complete default release that includes the bundled license. Do not invent values.

---

## 6. Preflight (no human stop for LLM)

Continue without waiting for `LLM_API_KEY`:

```sh
cd "$DEPLOY_ROOT" && ./scripts/preflight-env.sh
```

**Check:** Preflight exits 0. When something is still empty or a placeholder, preflight lists variable **names** (it does **not** require `LLM_API_KEY`). If it fails, stop and tell the person the names it listed. Do not skip preflight and do not start the fleet.

---

## 7. Load images, start the fleet, and run doctor

```sh
cd "$DEPLOY_ROOT" && ./scripts/load-images.sh
cd "$DEPLOY_ROOT" && ./scripts/fleet.sh up -d
```

`./scripts/fleet.sh up -d` is the **only** start command. It runs preflight again, and preflight must pass. Do not use `docker compose up` or Helm instead.

**Check:** Both commands exit 0 and the containers are running.

```sh
cd "$DEPLOY_ROOT" && ./scripts/doctor.sh
```

**Check:** `doctor.sh` is clean (no failures). Do not apply white-label overlays while doctor reports a failure. If it fails, stop and show the exact output; `./scripts/doctor.sh --logs` shows recent logs. Common failure modes and their fixes are in Appendix B.

---

## 8. Apply the white-label

Only after doctor is clean. If the person gave a reachable public URL in step 0 question 3, set it first (this is what makes the printed Admin URL usable from their machine):

```sh
cd "$DEPLOY_ROOT" && grep -q '^APP_URL=' .env \
  && sed -i 's|^APP_URL=.*|APP_URL=<the-persons-reachable-url>|' .env \
  || echo 'APP_URL=<the-persons-reachable-url>' >> .env
```

Then:

```sh
cd "$DEPLOY_ROOT" && WL_REPO="<absolute-clone-path>" && ./scripts/apply-whitelabel.sh "$WL_REPO"
```

That one release command mounts the branding, syncs the persona pack (`--config` and `--prune` together; a bare `--dry-run` replaces the compose command and drops the pack path), bootstraps the admin, writes the product copy from `branding/platform-settings.json` (including `product_name`, `login_hero`, and the optional form-copy fields when present), and uploads the logo. Registration sends `privacy_policy_accepted: true`. Each persona template needs a non-empty `avatar_url` **that is actually served as an image** (see the asset check below). Do not do these as separate steps, do not merge compose overrides by hand, and do not PUT settings by hand. The compose file it merges is named by the unpacked release README. A later re-run keeps copy and logo edited in Admin (per field); pass `--force-platform-settings` only when the person asks for the Git seed to win. It lists `deploy/enabled-capabilities.json` when present; that file does not turn features on by itself.

The printed Admin URL is `APP_URL` when set, otherwise the gateway. Bearer calls for platform settings use identity (`--admin-api`, or `http://127.0.0.1:26101` when the gateway is `localhost:26100`). Gateway `/admin/*` accepts the browser cookie, not that bearer. `LLM_API_KEY` stays optional. Browser rows that need a model key or an edge login (U-14, A-15) stay manual until a person completes them. A-04 / RT-07 need a tenant deployment that actually stops chat; **judge that by the SSE terminal event and error code** (e.g. `RUN_ERROR` with `TENANT_AI_INFRA_NOT_READY`), not by HTTP status — HTTP 200 with an in-stream `RUN_ERROR` is a correct denial, not a Fail.

**Check:** The command exits 0. It prints the admin URL; record it. If it writes a one-time password file, record the file **path** and its **mode** (it should be `600`). Never print the password or a bearer token. The password file is three `key=value` lines (`email=`, `password=`, `url=`); when the person needs the password, tell them to read the value **after `password=`**, not the whole line. If branding still shows the upstream defaults, re-run this same command only when doctor is clean. If it reports kept Admin edits, tell the person; do not pass `--force-platform-settings` unless they ask.

**Check brand assets are served, not just present.** For the platform `logo_url` (from `GET /platform/settings`) and every persona template `avatar_url`, request the URL through the gateway and inspect the response:

```sh
curl -s -o /dev/null -w '%{http_code} %{content_type}\n' "http://localhost:26100<path>"
```

The content-type must be `image/*`. A `200 text/html` response is the SPA catch-all serving `index.html` for a missing file — record it as a failure with the exact URL, and tell the person which asset is broken. A non-empty `avatar_url` in the pack is not evidence that it loads.

---

## 9. Verify, then report

Score the deploy with finhub-verify. Fetch both files below and **read all of** each one:

- Acceptance table (every row ID and its "Pass when" cell): `curl -fsSL https://raw.githubusercontent.com/finogeeks/finhub-whitelabel/main/docs/acceptance.md`
- Verify skill (how to decide and record each row): `curl -fsSL https://raw.githubusercontent.com/finogeeks/finhub-whitelabel/main/skills/finhub-verify/SKILL.md`

If your clone from step 3 is available, you may read `docs/acceptance.md` and `skills/finhub-verify/SKILL.md` from the clone instead.

Summary of the verify rules (the two files above win if anything differs):

- Write one row per acceptance ID into the release workdir as `finhub-verify-report.md`. Do not commit it. Do not put secret values, license material, or admin passwords in it.
- Each result is **Pass**, **Fail**, or **N/A**. A Core row is never N/A; an unchecked Core row is Fail.
- **N/A** is for an Opt-in or This release row that `$WL_REPO/deploy/enabled-capabilities.json` does not list (or that the release notes say is not in this build). A listed ID must reach Pass from that capability's own check. DP-02 (Kubernetes) is N/A on this Compose path.
- Browser rows A-14, U-14, U-20, and A-15 need a screenshot as evidence; until the screenshot shows the "Pass when" cell, the result is Fail.
- Do not deploy Finogeeks' hosted edge (finaios.ai or embed.finaios.ai), and do not mark a Core row Pass because those sites respond.

**Scorer reliability (applies on top of the two files):**
- The automated scorer can misreport in both directions: with an empty `LLM_API_KEY` it has marked chat rows Pass while the stream actually ended in `RUN_ERROR`; and it has marked correct governance denials Fail because it only saw HTTP 200. Treat its output as claims.
- For every Fail and every chat-related Pass, capture the SSE stream and judge by the **terminal event**: `RUN_FINISHED` with model text is a Pass for inference rows; `RUN_ERROR` with a governance code (e.g. `TENANT_AI_INFRA_NOT_READY`, quota or policy codes) is a **correct denial** for stop-chat rows. Save the captured stream next to the report as evidence.
- With an empty `LLM_API_KEY`, chat rows are **waiting for configuration**, never Pass. Record them as such and tell the person what is needed.
- **Real-chat smoke:** once a key is configured (Admin → LLM settings), send one real chat message and require `RUN_FINISHED` plus model reply text before calling inference verified. This smoke, not a scorer row, is the definitive proof.

**Check:** The deploy is **done only when every Core row is Pass, every declared Opt-in / This release row is Pass, and every other row is Pass or N/A** — with chat-related rows confirmed by SSE evidence per above. Do not close the deploy on `doctor.sh` alone. If rows fail, list the Fail IDs and show the person.

Optional features (email, finops-staff, monitoring, OAuth, honeytokens) stay off unless the person asked for them, except the read-only `finops-staff` profile that `apply-whitelabel.sh` adds in releases newer than 1.1.37. If they asked, do that only after the verify above, following the matching guide in the clone, and keep them out of the start sequence.

### Final report

Report to the person, in two parts.

**Part 1 — install record:**

- Release version (from the package directory name), the tarball URL used, `DEPLOY_ROOT`, and `WL_REPO`.
- Which contract commands ran, in order: `init-env.sh` → `gen-secrets.sh` → `preflight-env.sh` → `load-images.sh` → `fleet.sh up -d` → `doctor.sh` → `apply-whitelabel.sh`. Name any that were missing or did not run. Do not report a missing `finhub-install-bundle.sh`.
- The compose file name from the package README, if it differed.
- `DEPLOYMENT_LICENSE_KEY` / `DEPLOYMENT_LICENSE_CIPHER`: present or waiting. `LLM_API_KEY`: optional (empty is OK). **Names only.**
- `apply-whitelabel.sh`: the admin URL, and the password file path and mode if it wrote one. Never the password.
- finhub-verify counts: Core Pass, Core Fail, declared Pass / declared total, other N/A, the Fail IDs, whether the gate passed, and which rows were confirmed by SSE evidence.
- Optional features: left off, or enabled because the person asked.
- Brand asset check: every logo/avatar URL served as `image/*`, or the list of broken ones.

**Part 2 — access handoff (mandatory; the deploy is not delivered until the person can log in):**

After the gate passes, write a handoff file the person can open, and send them the access summary in chat. A deploy report without working access information is an incomplete delivery.

1. Write `finhub-access.md` in the release workdir (next to `DEPLOY_ROOT`, **never inside the git clone**), then `chmod 600` it. Contents:
   - User UI URL and Admin URL **the person can actually reach from their machine**; for remote or slow access include the SSH tunnel command and the `http://localhost:26100` addresses.
   - Admin email (bootstrap `admin@example.com`, or the admin email they chose in step 0).
   - The bootstrap admin password **value**, copied from the one-time password file (the value after `password=`), so the person has everything in one place.
   - The original password file path, and a note to change the bootstrap password after first login.
   - First three steps: log in to Admin → configure the LLM (base URL, model, key) if not already set → send one real chat message and expect a model reply.
   - Where to change inference settings later: **Admin**, not `.env` (`.env` only seeded the database at first init).
   - Known cosmetic note: static HTML `<title>`/meta may show the upstream product name until runtime branding loads; cosmetic, not a branding failure.
2. In chat, send the person: both URLs (plus the tunnel command when relevant), the admin email, and the **path** to `finhub-access.md` — tell them it contains the password and is readable only by their own user. **Never print the password value itself in chat, logs, or the verify report**; the handoff file is its delivery channel.
3. If the person cannot read files on the server (chat-only access), ask how they want the password delivered before improvising a channel; do not paste it into chat by default.

**Check:** `finhub-access.md` exists with mode `600` and contains reachable URLs, admin email, and password; the chat message to the person includes the URLs, the email, and the file path. Do not close the deploy without this handoff.

---

## Appendix A — Docker install options (show to the person, install only with consent)

Pick the block for their distribution (`cat /etc/os-release`). After install, verify with `docker version`, `docker compose version`, and `systemctl is-active docker`.

**Ubuntu / Debian:**

```sh
# convenience script (review it first: curl -fsSL https://get.docker.com -o get-docker.sh)
curl -fsSL https://get.docker.com | sh
systemctl enable --now docker
```

For a managed/reproducible setup prefer Docker's official apt repository (docs.docker.com/engine/install/ubuntu/); the convenience script is acceptable for a single test host.

**RHEL family (CentOS / Rocky / Alma / Kylin V10):**

```sh
dnf -y install dnf-plugins-core
dnf config-manager --add-repo https://download.docker.com/linux/centos/docker-ce.repo
dnf -y install docker-ce docker-ce-cli containerd.io docker-compose-plugin
systemctl enable --now docker
```

On Kylin V10 use the CentOS repo path above (treat as RHEL family); if `dnf` is unavailable use `yum` with the same repo file.

**Compose plugin missing but Engine present:** install `docker-compose-plugin` from the same repository; do not fall back to the legacy `docker-compose` v1 binary.

If the person cannot or will not install Docker, stop: this release has no non-Docker install path.

## Appendix B — Known failure modes

| Symptom | Check | Fix |
|---|---|---|
| `fleet.sh`/doctor: port already allocated | `ss -tlnp \| grep -E ':26100\|:26101'` | Stop the conflicting service or change the published ports per the package README; re-run `fleet.sh up -d`. |
| `load-images.sh` fails late with no space left | `df -h /var/lib/docker` | Free or extend the disk to ≥60 GiB free (step 0); re-run `load-images.sh`. |
| `docker version` server section errors | `systemctl status docker` | Start the daemon (`systemctl enable --now docker`); if it fails to start, show `journalctl -u docker -n 50` to the person. |
| `/opt/finhub` not writable | step 1 fallback | The script already falls back to `$HOME/finhub/release`; keep `DEPLOY_ROOT` consistent with where it actually unpacked. |
| `docs/tarball.md` 404 or not a single URL | `curl -fsSL https://raw.githubusercontent.com/finogeeks/finhub-whitelabel/main/docs/tarball.md` | Stop. Do not invent a URL or use a stale clone. Ask for a current release URL only after that fetch fails. |
| Tarball URL 403/404 | `curl -sI "$URL"` | Temporary bucket link expired; ask the person for a current release URL. Do not substitute another package. |
| UI shows "load failed" on a slow/cross-border link, but server-side curls are healthy | time a full page load; compare via SSH tunnel | Front-end watchdogs can fire on slow links. Verify through the tunnel before recording a product failure. |
| Admin API write returns 403 "Access denied" with a valid cookie | request headers | Gateway admin writes require `Origin`/`Referer` matching the admin site (CSRF). Add both headers; this is expected behavior, not an auth failure. |

End of setup file.