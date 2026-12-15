[English](./install.md) | [简体中文](./install.zh-CN.md) | [繁體中文](./install.zh-TW.md)

# 安装与首次启动

下列脚本随 FinHub 离线发布包提供。本仓库不实现它们。唯一启动命令是 `./scripts/fleet.sh up -d`。compose 文件名可能不同：已解压发布包的 README **只**在文件名上优先。

## 前置条件

- Docker + Compose v2、`openssl`、`bun`
- 部署许可证（`DEPLOYMENT_LICENSE_KEY`、`DEPLOYMENT_LICENSE_CIPHER`）：默认发布包在 `.env.example` 中内置一份，`init-env.sh` 会显示其客户标签、到期时间和席位；否则由供应商签发。
- 生产环境需配置 LLM 端点与 `LLM_API_KEY`（开发用 mock LLM 不能承载真实用户）

## 公开入口

在已解压的发布根目录，使用供应商的 manifest、bundle、架构和受信密钥：

```bash
./scripts/release/finhub-install-bundle.sh \
  --manifest <manifest> \
  --bundle <bundle> \
  --arch amd64 \
  --trusted-keys <trusted-keys>
```

`--arch` 为 `amd64` 或 `arm64`。受信密钥文件由供应商提供。不要从正在安装的 bundle 内部取出。

## 引导顺序

只有这一条顺序。在已解压的发布根目录执行。

```bash
./scripts/init-env.sh
./scripts/gen-secrets.sh
```

1. **`init-env.sh`** — 若无 `.env` 则从 `.env.example` 创建；补齐 Hermes/FinSAFE 舰队默认值；在 `services/platform/identity-service/keys/` 生成 **JWT PEM** 并写入 `JWT_PRIVATE_KEY` / `JWT_PUBLIC_KEY` / `IDP_PUBLIC_KEY`；缺失时生成 A2A 委托密钥；显示随包许可证，或在许可证为空时提示。

2. **`gen-secrets.sh`** — 通过 `env-secrets-cli.ts` 幂等写入机器密钥；**不回显取值**；`.env` 设为 `600`。需要 `bun`。

**在下列各项写入 `.env` 之前停下。** 不要编造。任一项为空就不要继续。

- `DEPLOYMENT_LICENSE_KEY`（发布包内置许可证时已填好）
- `DEPLOYMENT_LICENSE_CIPHER`（同上）
- `LLM_API_KEY`

若 `.env.example` 将 `LLM_BASE_URL` 标为必填，它也在同一清单上。发布示例里的 `APP_URL` 仍是占位符时，改成你的主机名。

只从这里继续：

```bash
./scripts/preflight-env.sh
```

仍有占位符或许可证缺失时，预检只列出**变量名**。失败则停下。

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
