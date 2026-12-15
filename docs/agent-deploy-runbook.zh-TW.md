[English](./agent-deploy-runbook.md) | [简体中文](./agent-deploy-runbook.zh-CN.md) | [繁體中文](./agent-deploy-runbook.zh-TW.md)

# 代理部署執行手冊

供維運人員與編碼代理使用的端到端路徑：從離線發佈套件啟動**已授權**的 FinHub 堆疊，再套用本白標儲存庫。

## 前置條件

| 項目 | 說明 |
|------|------|
| 主機 | Docker Engine + Compose v2（或依發佈套件使用 Kubernetes + Helm） |
| 主機工具 | `openssl`、`bun`（部分離線套件已內建） |
| 部署授權 | `DEPLOYMENT_LICENSE_KEY`、`DEPLOYMENT_LICENSE_CIPHER`：預設發佈套件的 `.env.example` 已內建。不可自行產生。 |
| LLM | `LLM_API_KEY` 安裝時可選；真實推論在管理端或 `.env` 設定 |
| 白標 fork | 克隆 [`finogeeks/finhub-whitelabel`](https://github.com/finogeeks/finhub-whitelabel)；執行 `./scripts/validate-artifacts.sh` |

地端部署：除非公開註冊需要 Cloudflare Turnstile，否則**不要**設定 `TURNSTILE_*`。見[環境變數參考](./operations/env-reference.zh-TW.md)。

選用：Identity OAuth、finops-staff、**Reloop 郵件渠道**、**蜜標（honeytokens）**、監控（自建或重用 Prometheus 堆疊）、Turnstile、Slack — 均為 **opt-in**。監控接線見 [`docs/operations/monitoring.zh-TW.md`](./operations/monitoring.zh-TW.md)、[`skills/finhub-monitoring/SKILL.md`](../skills/finhub-monitoring/SKILL.md)。郵件見 [`docs/operations/email-channel.zh-TW.md`](./operations/email-channel.zh-TW.md)。堆疊支援什麼（含 honeytoken 與適配器後的運行時）：[`docs/capabilities.zh-TW.md`](./capabilities.zh-TW.md)。蜜標維運步驟：[`docs/operations/honeytokens.zh-TW.md`](./operations/honeytokens.zh-TW.md)、[`skills/finhub-honeytokens-setup/SKILL.md`](../skills/finhub-honeytokens-setup/SKILL.md)、[`skills/finhub-honeytokens-verify/SKILL.md`](../skills/finhub-honeytokens-verify/SKILL.md)。

## 階段 A — 發佈套件執行環境（`deploy/`）

**形態 A（預設）：** 解壓 pack-release 離線包，工作目錄為 `…/chatkit-offline-release-…/deploy`。**不要**要求 `finhub-install-bundle.sh`。

**形態 B（選用）：** 僅當你有 manifest + bundle + arch + trusted-keys 時：

```bash
./scripts/release/finhub-install-bundle.sh \
  --manifest <manifest> \
  --bundle <bundle> \
  --arch amd64 \
  --trusted-keys <trusted-keys>
```

然後在 `deploy/` 下執行唯一啟動順序。確認隨套件 `DEPLOYMENT_LICENSE_*`；`LLM_API_KEY` 可留空。不要略過預檢。

```bash
./scripts/init-env.sh
./scripts/gen-secrets.sh
./scripts/preflight-env.sh
./scripts/load-images.sh
./scripts/fleet.sh up -d
./scripts/doctor.sh
```

`./scripts/fleet.sh up -d` 是唯一啟動指令。已解壓發佈套件的 README 只在 compose 檔名上優先。細節見[安裝與首次啟動](./operations/install.zh-TW.md)。

## 階段 B — 白標（一條發佈指令）

`doctor.sh` 乾淨之後：

```bash
./scripts/apply-whitelabel.sh "$WL_REPO"
```

該指令掛載品牌、同步人設包、引導管理員、PUT 平台設定，並上傳 Logo。不要手工合併 compose 覆寫層，也不要手工 PUT。Kubernetes 不是這條路徑。

## 階段 C — 選用 finops-staff

受監督的診斷與**人工核准**修復，預設關閉。這不是啟動指令。`./scripts/fleet.sh up -d` 之後，僅在維運要求時、按已解壓發佈套件 README 中的 compose 檔名啟用。未經安全確認前保持 `readonly`。見 [finops-staff](./operations/finops-staff.zh-TW.md)。

## 階段 C.5 — 郵件渠道（選用）

選用 Reloop 智能體郵件；**預設關閉**。自建 Reloop；在 Reloop 主控台手動註冊 Webhook。**Compose：** `email` profile + `.env` 對端 URL，重啟 identity-service 與 delivery（connector 未執行前郵件路徑 502）。**Helm：** 僅 `--set services.email-connector.enabled=true`（chart 接線對等服務與 nginx；關閉時不渲染路由）。見 [郵件渠道](./operations/email-channel.zh-TW.md)。

## 階段 D — 驗收

[`skills/finhub-verify/SKILL.md`](../skills/finhub-verify/SKILL.md) 給 [`docs/acceptance.zh-TW.md`](./acceptance.zh-TW.md) 的每一列打分。每一列核心都是 Pass，其餘每一列是 Pass 或 N/A，部署才算完成。[`docs/smoke-checklist.zh-TW.md`](./smoke-checklist.zh-TW.md) 是登入與串流對話的短清單，不代替這些分數。

## 代理核對清單

- [ ] 交付形態：A（僅 `deploy/`）或 B（先跑簽名 install-bundle）
- [ ] 僅形態 B：`./scripts/release/finhub-install-bundle.sh`（manifest、bundle、arch、trusted keys）
- [ ] `init-env.sh` → `gen-secrets.sh`（冪等；`.env` 權限 600）
- [ ] `.env` 中已有 `DEPLOYMENT_LICENSE_KEY`、`DEPLOYMENT_LICENSE_CIPHER`（發佈套件內建；非指令產生）
- [ ] `LLM_API_KEY` 可選（安裝時可空）
- [ ] 已跑 `preflight-env.sh`，無 LLM 停頓
- [ ] `load-images.sh`，然後 `./scripts/fleet.sh up -d`；`doctor.sh` 乾淨
- [ ] `./scripts/apply-whitelabel.sh "$WL_REPO"`
- [ ] `finhub-verify`：每一列核心為 Pass
- [ ] 密鑰未進入 git、對話紀錄或日誌

## 相關文件

- [`AGENTS.md`](../AGENTS.md) — 代理入口索引
- [`docs/operations/day-2-ops.md`](./operations/day-2-ops.zh-TW.md) — 升級與維護
