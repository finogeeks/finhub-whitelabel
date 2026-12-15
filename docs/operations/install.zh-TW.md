[English](./install.md) | [简体中文](./install.zh-CN.md) | [繁體中文](./install.zh-TW.md)

# 安裝與首次啟動

下列指令隨 FinHub 離線發佈套件提供。本儲存庫不實作它們。唯一啟動指令是 `./scripts/fleet.sh up -d`。compose 檔名可能不同：已解壓發佈套件的 README **只**在檔名上優先。

## 前置條件

- Docker + Compose v2、`openssl`、`bun`
- 部署授權（`DEPLOYMENT_LICENSE_KEY`、`DEPLOYMENT_LICENSE_CIPHER`）：預設發佈套件在 `.env.example` 中內建一份，`init-env.sh` 會顯示其客戶標籤、到期時間和席位；否則由供應商簽發。
- 生產環境需設定 LLM 端點與 `LLM_API_KEY`（開發用 mock LLM 不能承載真實使用者）

## 公開入口

在已解壓的發佈根目錄，使用供應商的 manifest、bundle、架構和受信金鑰：

```bash
./scripts/release/finhub-install-bundle.sh \
  --manifest <manifest> \
  --bundle <bundle> \
  --arch amd64 \
  --trusted-keys <trusted-keys>
```

`--arch` 為 `amd64` 或 `arm64`。受信金鑰檔由供應商提供。不要從正在安裝的 bundle 內部取出。

## 引導順序

只有這一條順序。在已解壓的發佈根目錄執行。

```bash
./scripts/init-env.sh
./scripts/gen-secrets.sh
```

1. **`init-env.sh`** — 若無 `.env` 則從 `.env.example` 建立；補齊 Hermes/FinSAFE 艦隊預設值；在 `services/platform/identity-service/keys/` 產生 **JWT PEM** 並寫入 `JWT_PRIVATE_KEY` / `JWT_PUBLIC_KEY` / `IDP_PUBLIC_KEY`；缺失時產生 A2A 委派金鑰；顯示隨套件授權，或在授權為空時提示。

2. **`gen-secrets.sh`** — 透過 `env-secrets-cli.ts` 冪等寫入機器金鑰；**不回顯取值**；`.env` 設為 `600`。需要 `bun`。

**在下列各項寫入 `.env` 之前停下。** 不要編造。任一項為空就不要繼續。

- `DEPLOYMENT_LICENSE_KEY`（發佈套件內建授權時已填好）
- `DEPLOYMENT_LICENSE_CIPHER`（同上）
- `LLM_API_KEY`

若 `.env.example` 將 `LLM_BASE_URL` 標為必填，它也在同一清單上。發佈範例裡的 `APP_URL` 仍是預留字時，改成你的主機名。

只從這裡繼續：

```bash
./scripts/preflight-env.sh
```

仍有預留字或授權缺失時，預檢只列出**變數名稱**。失敗則停下。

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

`$WL_REPO` 是本範本的絕對路徑。該指令掛載品牌、同步人設包、引導管理員、PUT 平台設定，並上傳 Logo。然後用 [`skills/finhub-verify/SKILL.md`](../../skills/finhub-verify/SKILL.md) 給核心列打分。

- 代理安裝合約：[`skills/finhub-deploy/SKILL.md`](../../skills/finhub-deploy/SKILL.md)
- 登入與對話的短清單（不代替驗收）：[`docs/smoke-checklist.md`](../smoke-checklist.zh-TW.md)
- 選用 FinOps：[finops-staff](./finops-staff.zh-TW.md)
- 選用郵件（Reloop）：[郵件渠道](./email-channel.zh-TW.md)

發佈套件若帶 `scripts/test-e2e-api.sh`，它是 `finhub-verify` 用來判斷串流回覆的檢查。它不是第二條啟動順序。
