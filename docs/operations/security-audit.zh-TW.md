[English](./security-audit.md) | [简体中文](./security-audit.zh-CN.md) | [繁體中文](./security-audit.zh-TW.md)

# 安全稽核日誌

管理台「稽核日誌」有兩個 tab：執行日誌（原有）和安全日誌（FinSafe 代理出站與核心拒絕）。蒐集預設關閉。開關只認 `config/security-audit.yaml` 的 `enabled`。不要用 `FLEET_COMPOSE_PROFILES=security-audit` 單獨打開。

## 開啟

1. 使用 Linux 主機和 `./scripts/fleet.sh`。
2. 主機前提：`auditd` 在執行，並且稽核日誌分區有剩餘空間；Landlock ABI ≥ 7，否則核心拒絕記錄可能缺失，部分核心上檔案拒絕也可能沒有記錄；讀取器需要 host pid、host net 和 `CAP_AUDIT_READ`。
3. 把 `config/security-audit.yaml` 的 `enabled` 設為 `true`。按寫出 JSONL 的行程在主機上的 `stat` 結果填寫 `ai_infra_host_uid` 和 `adapter_host_uid`。未開 dockerd `userns-remap` 時預期都為 `0`。
4. 從發佈包載入映像 `finsafe-audit-agent`。
5. 執行 `./scripts/fleet.sh up -d`，再跑 `./scripts/doctor.sh`。

關閉時把 `enabled` 改回 `false`，再執行 `./scripts/fleet.sh up -d`。資料表會保留。

## 目錄

```text
<host_dir>/
├── kernel/
└── proxy/
    ├── ai-infra/<容器名>/
    └── adapters/<容器名>/
```

三個外送器分開執行。預設 24 小時後刪除已送完且空閒的 `proxy-*.jsonl`。核心讀取器檔案保留。

每條事件大約 0.5 KiB。增量主要來自放行的出站連線：`每輪出站連線數 × 日輪數 × 0.5 KiB`。

## 限制

- 沒有 TLS 內容檢查，因此沒有 pii / dlp / 改寫 / 未檢查。網路事件只有網域和連接埠。
- 工作階段的第一次執行日誌入庫前，該工作階段的安全事件不顯示。
- FinClaw 短期模式的核心拒絕只計數、不列表，因為這些 cell 沒有帶標籤的 cgroup 葉子。
- 姿態為 `naked` 的 FinClaw 租戶不經過 FinSafe，沒有安全事件。
- Hermes、Codex、DSH 的生產 broker 策略使用 host 網路，這些常駐 broker 本身不寫代理 JSONL。
- macOS 無核心拒絕。

## 排障

目錄屬主 → 讀取器 `--check` → 三個外送器 `--check` → 產生的外送 URL → conversation-store 日誌 → 未關聯計數 → 管理員是否有 `security_events:read`。

## 保留期

預設不刪除。需要刪除舊分區時：

```sql
SELECT drop_chunks('security_event', older_than => INTERVAL '180 days');
```

執行日誌保留期不要短於安全日誌。
