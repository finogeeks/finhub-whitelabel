# Set up FinHub for the person you work with

You are a coding agent with a shell, and the person is in this chat. FinHub is an enterprise-grade, multi-tenant agent governance platform that runs on-premises on the customer's own servers. This repository, `finogeeks/finhub-whitelabel`, is the public white-label template: branding, persona pack, and deploy overlays. The install scripts and container images ship in the **vendor offline release**, not in this repository. Follow these steps in order, and run each **Check** before moving on.

This file is the Docker Compose install path. **Kubernetes is not this path**: do not run `helm upgrade` or any Helm install as another way to start FinHub.

A default release ships a bundled deployment license in `.env.example` (copied by `init-env.sh`). `LLM_API_KEY` is **optional** at install: preflight, `fleet.sh`, and `apply-whitelabel.sh` do not require it. Configure real inference later in Admin or in `.env`.

**Check you have all of it.** This file has nine numbered steps, and its last line is `End of setup file.` If you see fewer steps or no such line, you were given a summary or a truncated copy. Do not start. Fetch the exact file with `curl -fsSL https://raw.githubusercontent.com/finogeeks/finhub-whitelabel/main/docs/agent-setup.md` and read all of it.

## Rules for you

- Never invent `DEPLOYMENT_LICENSE_KEY` or `DEPLOYMENT_LICENSE_CIPHER`. A default release includes a bundled license pair in `.env.example` (marked `# deployment-license-source=bundled`). Never invent `LLM_API_KEY` either; leave it empty at install unless the person supplies a real key.
- Never print secrets, license material, passwords, bearer tokens, or signature material to the chat, logs, or any report. Refer to them by variable **name** only.
- Do not install Docker, Docker Compose, `openssl`, `bun`, or any other system toolchain without asking the person first. Check what is already installed. An offline `deploy/` tree that ships `deploy/bin/bun` does **not** need a host-wide Bun install.
- On any error or failed check, stop that step and show the person the exact command output (with secret values redacted). Do not work around a failure, skip a step, or replace a missing script with another command.
- Do not silently edit shell profiles (`~/.bashrc`, `~/.zshrc`, `~/.profile`) or agent/IDE config files. Ask first and show the exact change.
- Do not rely on `cd` persisting between shell calls; pass explicit paths or chain commands inside one shell invocation.
- Optional features stay **off** unless the person asks: email (Reloop), finops-staff, monitoring, identity OAuth, and honeytokens. Never enable unattended finops-staff auto-act or closed-loop.
- Do not commit `.env`, password files, or verify reports to git.

---

## 1. Use the built-in release, then ask where to clone and which branding

There is one install shape: the pack-release tarball below. Do **not** ask for a manifest, a `.minisig`, trusted keys, `finhub-install-bundle.sh`, or where to put the archive. That script is not part of this install. If the unpacked tree does not contain it, continue.

Before you clone or apply branding, ask these two questions together and wait, unless the person already answered both in the same message:

1. **White-label clone:** Where should the clone of `https://github.com/finogeeks/finhub-whitelabel` go (suggest `$HOME/src/finhub-whitelabel`), or where is an existing clone?
2. **Branding:** Is the branding already customized in that clone (product name, login hero, logo, persona pack), or should the repository seeds in `branding/` and `persona-templates.json` be used as they are?

Do not clone, and do not run `apply-whitelabel.sh`, until both answers are in. Downloading and unpacking the built-in tarball does not wait on these answers.

| Item | Value |
|------|--------|
| Tarball | `https://temp-1251849568.cos.ap-guangzhou.myqcloud.com/download/finclaw/chatkit-offline-release-1.1.37-linux-amd64-02c63229.tar.gz` |
| Architecture | `linux-amd64` (`uname -m` must be `x86_64`). There is no built-in arm64 URL. If the host is not `x86_64`, stop and say so. |
| Unpack parent | `/opt/finhub/release` when that directory is writable; otherwise `$HOME/finhub/release` |
| White-label clone | The path from question 1. Suggest `$HOME/src/finhub-whitelabel` only as the suggestion inside that question. |
| Branding | The choice from question 2. Use the repository seeds only when they say so. |

If the person pasted a different `chatkit-offline-release-*.tar.gz` URL, use that URL instead of the table. A public site URL in the same message (for example `https://finhub.example.com`) is `APP_URL`: set it in `$DEPLOY_ROOT/.env` after `init-env.sh`, and do not print the rest of the file.

If the person already wants an optional feature (email, finops-staff, monitoring, OAuth, honeytokens), note it and leave it for after the stack is verified.

Download and unpack only when `deploy/scripts/fleet.sh` is not already present under the unpack parent:

```sh
URL="https://temp-1251849568.cos.ap-guangzhou.myqcloud.com/download/finclaw/chatkit-offline-release-1.1.37-linux-amd64-02c63229.tar.gz"
PARENT="/opt/finhub/release"
mkdir -p /opt/finhub/download "$PARENT" || PARENT="$HOME/finhub/release"
mkdir -p "$(dirname "$PARENT")/download" "$PARENT"
TAR="$(dirname "$PARENT")/download/$(basename "$URL")"
if ! find "$PARENT" -mindepth 4 -maxdepth 4 -type f -path '*/deploy/scripts/fleet.sh' | grep -q .; then
  curl -fL --retry 3 -o "$TAR" "$URL"
  tar -xzf "$TAR" -C "$PARENT"
fi
TOP="$(find "$PARENT" -mindepth 1 -maxdepth 1 -type d -name 'chatkit-offline-release-*' | head -1)"
DEPLOY_ROOT="$TOP/deploy"
```

Ignore any `finhub-install-bundle.sh` instructions inside the package `OFFLINE-INSTALL.md`. That file wins **only** on compose file names.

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
- Docker Engine responds and `docker compose version` reports Compose **v2**. If Docker or Compose v2 is missing or the daemon is not running, tell the person and ask before installing or starting anything.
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

Use the clone path from step 1. If that path is not already a git clone:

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

---

## 5. Initialize the environment and generate secrets

```sh
cd "$DEPLOY_ROOT" && ./scripts/init-env.sh
cd "$DEPLOY_ROOT" && ./scripts/gen-secrets.sh
```

`init-env.sh` creates `.env` from `.env.example` when `.env` is missing. On a default release it confirms that a bundled deployment license is already present (never prints the key or cipher). `gen-secrets.sh` fills generated secrets, does not overwrite non-empty values, does not print values, and sets `.env` mode `600`. It does **not** mint `DEPLOYMENT_LICENSE_KEY`, `DEPLOYMENT_LICENSE_CIPHER`, or `LLM_API_KEY`.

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

**Check:** `doctor.sh` is clean (no failures). Do not apply white-label overlays while doctor reports a failure. If it fails, stop and show the exact output; `./scripts/doctor.sh --logs` shows recent logs.

---

## 8. Apply the white-label

Only after doctor is clean:

```sh
cd "$DEPLOY_ROOT" && WL_REPO="<absolute-clone-path>" && ./scripts/apply-whitelabel.sh "$WL_REPO"
```

That one release command mounts the branding, syncs the persona pack (`--config` and `--prune` together; a bare `--dry-run` replaces the compose command and drops the pack path), bootstraps the admin, writes the product copy from `branding/platform-settings.json` (including `product_name`, `login_hero`, and the optional form-copy fields when present), and uploads the logo. Registration sends `privacy_policy_accepted: true`. Each persona template needs a non-empty `avatar_url`. Do not do these as separate steps, do not merge compose overrides by hand, and do not PUT settings by hand. The compose file it merges is named by the unpacked release README. A later re-run keeps copy and logo edited in Admin (per field); pass `--force-platform-settings` only when the person asks for the Git seed to win. It lists `deploy/enabled-capabilities.json` when present; that file does not turn features on by itself.

The printed Admin URL is `APP_URL` when set, otherwise the gateway. Bearer calls for platform settings use identity (`--admin-api`, or `http://127.0.0.1:26101` when the gateway is `localhost:26100`). Gateway `/admin/*` accepts the browser cookie, not that bearer. `LLM_API_KEY` stays optional. Browser rows that need a model key or an edge login (U-14, A-15) stay manual until a person completes them. A-04 / RT-07 need a tenant deployment that actually stops chat; a shared claw that still returns HTTP 200 is a Fail, not a branding miss.

**Check:** The command exits 0. It prints the admin URL; record it. If it writes a one-time password file, record the file **path** and its **mode** (it should be `600`). Never print the password or a bearer token. If branding still shows the upstream defaults, re-run this same command only when doctor is clean. If it reports kept Admin edits, tell the person; do not pass `--force-platform-settings` unless they ask.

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

**Check:** The deploy is **done only when every Core row is Pass, every declared Opt-in / This release row is Pass, and every other row is Pass or N/A**. Do not close the deploy on `doctor.sh` alone. If rows fail, list the Fail IDs and show the person.

Optional features (email, finops-staff, monitoring, OAuth, honeytokens) stay off unless the person asked for them. If they asked, do that only after the verify above, following the matching guide in the clone, and keep them out of the start sequence.

### Final report

Report to the person:

- Release version (from the package directory name), the tarball URL used, `DEPLOY_ROOT`, and `WL_REPO`.
- Which contract commands ran, in order: `init-env.sh` → `gen-secrets.sh` → `preflight-env.sh` → `load-images.sh` → `fleet.sh up -d` → `doctor.sh` → `apply-whitelabel.sh`. Name any that were missing or did not run. Do not report a missing `finhub-install-bundle.sh`.
- The compose file name from the package README, if it differed.
- `DEPLOYMENT_LICENSE_KEY` / `DEPLOYMENT_LICENSE_CIPHER`: present or waiting. `LLM_API_KEY`: optional (empty is OK). **Names only.**
- `apply-whitelabel.sh`: the admin URL, and the password file path and mode if it wrote one. Never the password.
- finhub-verify counts: Core Pass, Core Fail, declared Pass / declared total, other N/A, the Fail IDs, and whether the gate passed.
- Optional features: left off, or enabled because the person asked.

End of setup file.
