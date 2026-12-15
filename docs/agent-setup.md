# Set up FinHub for the person you work with

You are a coding agent with a shell, and the person is in this chat. FinHub is an enterprise-grade, multi-tenant agent governance platform that runs on-premises on the customer's own servers. This repository, `finogeeks/finhub-whitelabel`, is the public white-label template: branding, persona pack, and deploy overlays. The install scripts and container images ship in the **vendor offline release**, not in this repository. Follow these steps in order, and run each **Check** before moving on.

This file is the Docker Compose install path. **Kubernetes is not this path**: do not run `helm upgrade` or any Helm install as another way to start FinHub.

A default release ships a bundled deployment license in `.env.example` (copied by `init-env.sh`). `LLM_API_KEY` is **optional** at install: preflight, `fleet.sh`, and `apply-whitelabel.sh` do not require it. Configure real inference later in Admin or in `.env`.

**Check you have all of it.** This file has nine numbered steps, and its last line is `End of setup file.` If you see fewer steps or no such line, you were given a summary or a truncated copy. Do not start. Fetch the exact file with `curl -fsSL https://raw.githubusercontent.com/finogeeks/finhub-whitelabel/main/docs/agent-setup.md` and read all of it.

## Rules for you

- Never invent `DEPLOYMENT_LICENSE_KEY` or `DEPLOYMENT_LICENSE_CIPHER`. A default release includes a bundled license pair in `.env.example` (marked `# deployment-license-source=bundled`). Never invent `LLM_API_KEY` either; leave it empty at install unless the person supplies a real key.
- Never print secrets, license material, passwords, bearer tokens, or signature material to the chat, logs, or any report. Refer to them by variable **name** only.
- Do not install Docker, Docker Compose, `openssl`, `bun`, or any other system toolchain without asking the person first. Check what is already installed.
- On any error or failed check, stop that step and show the person the exact command output (with secret values redacted). Do not work around a failure, skip a step, or replace a missing script with another command.
- Do not silently edit shell profiles (`~/.bashrc`, `~/.zshrc`, `~/.profile`) or agent/IDE config files. Ask first and show the exact change.
- Do not rely on `cd` persisting between shell calls; pass explicit paths or chain commands inside one shell invocation.
- Optional features stay **off** unless the person asks: email (Reloop), finops-staff, monitoring, identity OAuth, and honeytokens. Never enable unattended finops-staff auto-act or closed-loop.
- Do not commit `.env`, password files, or verify reports to git.

---

## 1. Ask the person, all at once

Ask these three questions together before changing anything:

1. **Vendor offline release:** Where is it? You need the paths of the release **manifest**, the **bundle**, the **architecture** (`amd64` or `arm64`, which must match the host), and the vendor **trusted keys** file. Also ask where the release is unpacked (the unpacked release root), or whether it still needs unpacking. If it is still packed, ask before unpacking it and where to put it.
2. **White-label clone:** Where should the clone of `https://github.com/finogeeks/finhub-whitelabel` go (suggest `~/src/finhub-whitelabel`), or where is an existing clone?
3. **Branding:** Is the branding already customized in that clone (product name, login hero, logo, persona pack), or should the repository seeds in `branding/` and `persona-templates.json` be used as they are?

If the person already wants an optional feature (email, finops-staff, monitoring, OAuth, honeytokens), note it and leave it for after the stack is verified.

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
- `openssl` and `bun` are present (`gen-secrets.sh` needs `bun`). If either is missing, ask before installing it.
- `uname -m` agrees with the architecture the person gave (`x86_64` → `amd64`, `aarch64`/`arm64` → `arm64`).

Then confirm the release inputs exist, without printing their contents:

```sh
ls -l <manifest> <bundle> <trusted-keys>
ls <unpacked-release-root>/scripts/release/finhub-install-bundle.sh \
   <unpacked-release-root>/scripts/init-env.sh \
   <unpacked-release-root>/scripts/gen-secrets.sh \
   <unpacked-release-root>/scripts/preflight-env.sh \
   <unpacked-release-root>/scripts/load-images.sh \
   <unpacked-release-root>/scripts/fleet.sh \
   <unpacked-release-root>/scripts/doctor.sh \
   <unpacked-release-root>/scripts/apply-whitelabel.sh
```

**Check:** Every path exists. The trusted keys file is the vendor trust file, **not** keys shipped inside the bundle being installed. If a contract script is missing, stop and report the missing name. Do not replace it with `docker compose up`, a hand-written `.env`, or a skipped preflight.

---

## 3. Prepare the white-label clone

If there is no clone yet, clone the public template to the location from step 1:

```sh
git clone https://github.com/finogeeks/finhub-whitelabel <clone-path>
```

If the clone already exists, do not pull, reset, or overwrite it without asking; it may hold the person's branding.

From the clone root, validate the artifacts:

```sh
cd <clone-path> && ./scripts/validate-artifacts.sh
```

**Check:** `validate-artifacts.sh` exits 0. Set `WL_REPO` to the **absolute** path of this clone and use it in step 8. If the person said branding still needs customizing, tell them and ask whether to customize first (guide: `docs/customize.md` in the clone) or continue with the seeds.

---

## 4. Install the bundle

The command contract below is the only install sequence. Run every command from the **unpacked release root**. There is no shorter sequence and no substitute. In order:

1. `./scripts/release/finhub-install-bundle.sh` — manifest, bundle, arch, trusted keys
2. `./scripts/init-env.sh`
3. `./scripts/gen-secrets.sh`
4. Confirm `DEPLOYMENT_LICENSE_KEY` / `DEPLOYMENT_LICENSE_CIPHER` are present (bundled); `LLM_API_KEY` may stay empty
5. `./scripts/preflight-env.sh`
6. `./scripts/load-images.sh`
7. `./scripts/fleet.sh up -d` — the only start command
8. `./scripts/doctor.sh`
9. `./scripts/apply-whitelabel.sh "$WL_REPO"`
10. finhub-verify (step 9)

The unpacked release README wins **only** on compose file names. If it names a compose file other than the one you expected, use that name and report the difference. Do not let it replace the command names above.

Run the public entry:

```sh
cd <unpacked-release-root> && ./scripts/release/finhub-install-bundle.sh \
  --manifest <manifest> \
  --bundle <bundle> \
  --arch amd64 \
  --trusted-keys <trusted-keys>
```

Use `--arch arm64` on an arm64 host.

**Check:** The command exits 0. Record the release version from the manifest. Do not print signature material. On failure, stop and show the exact output.

---

## 5. Initialize the environment and generate secrets

```sh
cd <unpacked-release-root> && ./scripts/init-env.sh
cd <unpacked-release-root> && ./scripts/gen-secrets.sh
```

`init-env.sh` creates `.env` from `.env.example` when `.env` is missing. On a default release it confirms that a bundled deployment license is already present (never prints the key or cipher). `gen-secrets.sh` fills generated secrets, does not overwrite non-empty values, does not print values, and sets `.env` mode `600`. It does **not** mint `DEPLOYMENT_LICENSE_KEY`, `DEPLOYMENT_LICENSE_CIPHER`, or `LLM_API_KEY`.

**Check:** Both commands exit 0, and `.env` exists with mode `600`:

```sh
cd <unpacked-release-root> && ls -l .env
```

Confirm the license is present (names only, never values). `LLM_API_KEY` may be empty:

```sh
cd <unpacked-release-root> && for k in DEPLOYMENT_LICENSE_KEY DEPLOYMENT_LICENSE_CIPHER; do
  if grep -Eq "^[[:space:]]*${k}=.+" .env; then echo "$k: present"; else echo "$k: waiting"; fi
done
```

If either license line is `waiting`, stop and ask for a complete default release that includes the bundled license. Do not invent values.

---

## 6. Preflight (no human stop for LLM)

Continue without waiting for `LLM_API_KEY`:

```sh
cd <unpacked-release-root> && ./scripts/preflight-env.sh
```

**Check:** Preflight exits 0. When something is still empty or a placeholder, preflight lists variable **names** (it does **not** require `LLM_API_KEY`). If it fails, stop and tell the person the names it listed. Do not skip preflight and do not start the fleet.

---

## 7. Load images, start the fleet, and run doctor

```sh
cd <unpacked-release-root> && ./scripts/load-images.sh
cd <unpacked-release-root> && ./scripts/fleet.sh up -d
```

`./scripts/fleet.sh up -d` is the **only** start command. It runs preflight again, and preflight must pass. Do not use `docker compose up` or Helm instead.

**Check:** Both commands exit 0 and the containers are running.

```sh
cd <unpacked-release-root> && ./scripts/doctor.sh
```

**Check:** `doctor.sh` is clean (no failures). Do not apply white-label overlays while doctor reports a failure. If it fails, stop and show the exact output; `./scripts/doctor.sh --logs` shows recent logs.

---

## 8. Apply the white-label

Only after doctor is clean:

```sh
cd <unpacked-release-root> && WL_REPO="<absolute-clone-path>" && ./scripts/apply-whitelabel.sh "$WL_REPO"
```

That one release command mounts the branding, syncs the persona pack, bootstraps the admin, writes the product copy from `branding/platform-settings.json` (including `product_name`, `login_hero`, and the optional form-copy fields when present), and uploads the logo. Do not do these as separate steps, do not merge compose overrides by hand, and do not PUT settings by hand. The compose file it merges is named by the unpacked release README. A later re-run keeps copy and logo edited in Admin (per field); pass `--force-platform-settings` only when the person asks for the Git seed to win. It lists `deploy/enabled-capabilities.json` when present; that file does not turn features on by itself.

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

- Release version from the manifest, the release workdir, and `WL_REPO`.
- Which contract commands ran, in order (`finhub-install-bundle.sh` → `init-env.sh` → `gen-secrets.sh` → `preflight-env.sh` → `load-images.sh` → `fleet.sh up -d` → `doctor.sh` → `apply-whitelabel.sh`). Name any that were missing or did not run.
- The compose file name from the unpacked release README, if it differed.
- `DEPLOYMENT_LICENSE_KEY` / `DEPLOYMENT_LICENSE_CIPHER`: present or waiting. `LLM_API_KEY`: optional (empty is OK). **Names only.**
- `apply-whitelabel.sh`: the admin URL, and the password file path and mode if it wrote one. Never the password.
- finhub-verify counts: Core Pass, Core Fail, declared Pass / declared total, other N/A, the Fail IDs, and whether the gate passed.
- Optional features: left off, or enabled because the person asked.

End of setup file.
