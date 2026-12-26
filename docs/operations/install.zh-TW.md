[English](./install.md) | [简体中文](./install.zh-CN.md) | [繁體中文](./install.zh-TW.md)

# 安裝與首次啟動

下列指令隨 FinHub 離線發佈套件提供。本儲存庫不實作它們。唯一啟動指令是 `./scripts/fleet.sh up -d`。compose 檔名可能不同：已解壓發佈套件的 README **只**在檔名上優先。

## 前置條件

- Docker + Compose v2、`openssl`；套件內有 `deploy/bin/bun` 時主機不必再裝 `bun`
- 部署授權（`DEPLOYMENT_LICENSE_KEY`、`DEPLOYMENT_LICENSE_CIPHER`）：預設發佈套件在 `.env.example` 中內建一份。
- `LLM_API_KEY` 安裝時可選（之後在管理端或 `.env` 設定真實推論；起棧可用 mock）

## 安裝套件

下載並解壓 [`docs/tarball.md`](../tarball.md) 中的 tarball（步驟見 [`docs/agent-setup.md`](../agent-setup.md)）。它是 linux-amd64。在解壓出的 **`deploy/`** 裡工作。不要尋找 `finhub-install-bundle.sh`。

## 引導順序

只有這一條順序。在 **`deploy/`** 下執行。

```bash
./scripts/init-env.sh
./scripts/gen-secrets.sh
```

1. **`init-env.sh`** — 若無 `.env` 則從 `.env.example` 建立；補齊 Hermes/FinSAFE 艦隊預設值；在 `services/platform/identity-service/keys/` 產生 **JWT PEM** 並寫入 `JWT_PRIVATE_KEY` / `JWT_PUBLIC_KEY` / `IDP_PUBLIC_KEY`；缺失時產生 A2A 委派金鑰；有隨套件授權時確認已內建，為空時提示。

2. **`gen-secrets.sh`** — 透過 `env-secrets-cli.ts` 冪等寫入機器金鑰；**不回顯取值**；`.env` 設為 `600`。需要 `bun`。

確認隨套件授權已在。`LLM_API_KEY` 可留空。

- `DEPLOYMENT_LICENSE_KEY`（發佈套件內建授權時已填好）
- `DEPLOYMENT_LICENSE_CIPHER`（同上）
- `LLM_API_KEY`（可選）

發佈範例裡的 `APP_URL` 仍是預留字時，改成你的主機名。繼續：

```bash
./scripts/preflight-env.sh
```

仍有預留字或授權缺失時，預檢只列出**變數名稱**；**不要求** `LLM_API_KEY`。在 `<MIN_FEATURES_YAML_RELEASE>`+ 發佈版上，預檢（與 `doctor.sh`）還會檢核 `config/features.yaml`，缺失、無法解析或含未知鍵時回傳非零。預檢還會拒絕無效的 `.env` `AUTH_MODE`（必須為 `local`、`oidc` 或 `mixed`，含 `export` 與列首空白形式），並在有效模式為 `oidc` 時發出警告。`doctor.sh` 會查詢 `identity.identity_providers` 中是否存在已啟用的 OIDC 提供方，找到時不再發出崩潰循環警告；若無法檢查資料庫，該警告為條件性提示。當 `config/features.yaml` 無法解析時（例如空檔或未閉合引號），讀取該檔案的服務會拒絕啟動。預檢更嚴格：還會拒絕執行時載入器仍可能接受的檔案，包括使用 Tab 縮排的文件。失敗則停下。

```bash
./scripts/load-images.sh
./scripts/fleet.sh up -d
```

`./scripts/fleet.sh up -d` 是唯一啟動指令。它會再次預檢、啟動 compose、等待 identity 與 fleet-manager，並依發佈說明協調租戶 claw。預檢必須通過。

```bash
./scripts/doctor.sh
./scripts/doctor.sh --logs
```

不要略過預檢。預檢失敗表示人工清單仍未完成。那些值寫好之後，從 `./scripts/preflight-env.sh` 繼續。

## 地端部署：預設零外部依賴

- **Turnstile** — 選用。air-gapped 註冊請勿設定 `TURNSTILE_SECRET`、`TURNSTILE_HOSTNAMES`、`TURNSTILE_SITEKEY`。
- **finops-staff 通知** — 未設定前不外呼（見 [finops-notifications](./finops-notifications.zh-TW.md)）。
- **Slack / 飛書等** — 對話能力不依賴外聯。

## `doctor.sh` 乾淨之後

```bash
./scripts/apply-whitelabel.sh "$WL_REPO"
```

`$WL_REPO` 是本範本的絕對路徑。該指令掛載品牌、同步人設包、引導管理員、PUT 平台設定、上傳 Logo，並在 `<MIN_FEATURES_YAML_RELEASE>`+ 發佈版上於 `config/features.yaml` 寫入 `# whitelabel-defaults-applied: durable_execution` 標記並開啟 durable-execution 預設值（尊重 `.env` 中的顯式 `=0` 關閉；若後續在 YAML 中關閉請保留該標記列）。由於繫結掛載的 `config/features.yaml` 修改後一般 `up -d` 不會重建容器，執行 `apply-whitelabel.sh` 後請執行 `./scripts/fleet.sh up -d --force-recreate`，隨後重建租戶 claw 以使 `AI_INFRA_RS_DURABILITY_D1` 生效。然後用 [`skills/finhub-verify/SKILL.md`](../../skills/finhub-verify/SKILL.md) 給核心列打分。

- 代理安裝合約：[`skills/finhub-deploy/SKILL.md`](../../skills/finhub-deploy/SKILL.md)
- 登入與對話的短清單（不代替驗收）：[`docs/smoke-checklist.md`](../smoke-checklist.zh-TW.md)
- 選用 FinOps：[finops-staff](./finops-staff.zh-TW.md)
- 選用郵件（Reloop）：[郵件渠道](./email-channel.zh-TW.md)

發佈套件若帶 `scripts/test-e2e-api.sh`，它是 `finhub-verify` 用來判斷串流回覆的檢查。它不是第二條啟動順序。
