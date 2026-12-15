[English](./install.md) | [简体中文](./install.zh-CN.md) | [繁體中文](./install.zh-TW.md)

# 安装与首次启动

下列脚本随 FinHub 离线发布包提供。本仓库不实现它们。唯一启动命令是 `./scripts/fleet.sh up -d`。compose 文件名可能不同：已解压发布包的 README **只**在文件名上优先。

## 前置条件

- Docker + Compose v2、`openssl`；包内有 `deploy/bin/bun` 时主机不必再装 `bun`
- 部署许可证（`DEPLOYMENT_LICENSE_KEY`、`DEPLOYMENT_LICENSE_CIPHER`）：默认发布包在 `.env.example` 中内置一份。
- `LLM_API_KEY` 安装时可选（之后在管理端或 `.env` 配置真实推理；起栈可用 mock）

## 交付形态

| 形态 | 你拿到什么 | 工作目录 | 是否需要 `finhub-install-bundle.sh` |
|------|------------|----------|-------------------------------------|
| **A（默认）** | pack-release / COS 离线包，解压为 `chatkit-offline-release-*-linux-<arch>/` | `deploy/` | **否**（包内本来就没有） |
| **B（签名安装）** | manifest + `.minisig` + bundle + `trusted-keys` | 安装脚本解出后的 `deploy/` | **是** |

## 公开入口（仅形态 B）

仅当你有签名四件套，且环境里带有该脚本时：

```bash
./scripts/release/finhub-install-bundle.sh \
  --manifest <manifest> \
  --bundle <bundle> \
  --arch amd64 \
  --trusted-keys <trusted-keys>
```

`--arch` 为 `amd64` 或 `arm64`。受信密钥文件由供应商提供。不要从正在安装的 bundle 内部取出。形态 A 请跳过整节。

## 引导顺序

只有这一条顺序。在 **`deploy/`** 下执行（形态 A 解压后，或形态 B 安装脚本完成后）。

```bash
./scripts/init-env.sh
./scripts/gen-secrets.sh
```

1. **`init-env.sh`** — 若无 `.env` 则从 `.env.example` 创建；补齐 Hermes/FinSAFE 舰队默认值；在 `services/platform/identity-service/keys/` 生成 **JWT PEM** 并写入 `JWT_PRIVATE_KEY` / `JWT_PUBLIC_KEY` / `IDP_PUBLIC_KEY`；缺失时生成 A2A 委托密钥；有随包许可证时确认已内置，为空时提示。

2. **`gen-secrets.sh`** — 通过 `env-secrets-cli.ts` 幂等写入机器密钥；**不回显取值**；`.env` 设为 `600`。需要 `bun`。

确认随包许可证已在。`LLM_API_KEY` 可留空。

- `DEPLOYMENT_LICENSE_KEY`（发布包内置许可证时已填好）
- `DEPLOYMENT_LICENSE_CIPHER`（同上）
- `LLM_API_KEY`（可选）

发布示例里的 `APP_URL` 仍是占位符时，改成你的主机名。继续：

```bash
./scripts/preflight-env.sh
```

仍有占位符或许可证缺失时，预检只列出**变量名**；**不要求** `LLM_API_KEY`。失败则停下。

```bash
./scripts/load-images.sh
./scripts/fleet.sh up -d
```

`./scripts/fleet.sh up -d` 是唯一启动命令。它会再次预检、启动 compose、等待 identity 与 fleet-manager，并按发布说明协调租户 claw。预检必须通过。

```bash
./scripts/doctor.sh
./scripts/doctor.sh --logs
```

不要跳过预检。预检失败表示人工清单仍未完成。那些值写好之后，从 `./scripts/preflight-env.sh` 继续。

## 本地部署：默认零外部依赖

- **Turnstile** — 可选。air-gapped 注册请勿设置 `TURNSTILE_SECRET`、`TURNSTILE_HOSTNAMES`、`TURNSTILE_SITEKEY`。
- **finops-staff 通知** — 未配置前不发外呼（见 [finops-notifications](./finops-notifications.zh-CN.md)）。
- **Slack / 飞书等** — 对话能力不依赖外联。

## `doctor.sh` 干净之后

```bash
./scripts/apply-whitelabel.sh "$WL_REPO"
```

`$WL_REPO` 是本模板的绝对路径。该脚本挂载品牌、同步人设包、引导管理员、PUT 平台设置，并上传 Logo。然后用 [`skills/finhub-verify/SKILL.md`](../../skills/finhub-verify/SKILL.md) 给核心行打分。

- 代理安装合同：[`skills/finhub-deploy/SKILL.md`](../../skills/finhub-deploy/SKILL.md)
- 登录与对话的短清单（不代替验收）：[`docs/smoke-checklist.md`](../smoke-checklist.zh-CN.md)
- 可选 FinOps：[finops-staff](./finops-staff.zh-CN.md)
- 可选邮件（Reloop）：[邮件渠道](./email-channel.zh-CN.md)

发布包若带 `scripts/test-e2e-api.sh`，它是 `finhub-verify` 用来判断流式回复的检查。它不是第二条启动顺序。
