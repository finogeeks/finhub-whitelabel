[English](./customize.md) | [简体中文](./customize.zh-CN.md) | [繁體中文](./customize.zh-TW.md)

# 定制白标 FinHub

典型 v1 部署的**种子**改动在**本仓库**完成 — 无需 fork chatkit-web 或 chatkit-middleware。堆栈起来之后，日常的 Logo、文案和预置技能在 FinHub 管理端修改。边界见 [`admin-and-whitelabel.zh-CN.md`](./admin-and-whitelabel.zh-CN.md)。

定制分三层。**L0** 是供应商发布包（镜像、compose/Helm、含随包 license 的 `.env.example`）。**L1** 是本仓库，用 Git 管理，通过 `./scripts/apply-whitelabel.sh "$WL_REPO"` 应用；每次升级或仓库改动后重新执行。**L2** 是运维在管理端做的修改；重新应用 L1 会保留这些修改。详见[三层定制](./admin-and-whitelabel.zh-CN.md#三层定制)。

## 1. 产品名称与登录主文案

编辑 [`branding/platform-settings.json`](../branding/platform-settings.json)：

- `product_name`、`login_hero`（必填），以及 `auth_login`、`auth_register`、`family_line`、`auth_show_marquee`（存在时）— 由应用脚本写入。重复执行时，只有没人在**管理端 → 平台设置**改过的字段才会再次写入；要让 Git 为准，加 `--force-platform-settings`。
- `document_titles`、`logo_url` — 只用于本仓库校验和静态预览，不发送。浏览器标题跟着中文产品名走。`logo_url` 里的文件名决定上传 `branding/assets/` 里的哪张图。

编辑后运行 `./scripts/validate-artifacts.sh`。

## 2. Logo 与静态品牌

替换 [`branding/assets/`](../branding/assets/) 下的文件，供本地预览（方标、字标、favicon、OG）。

运行中的登录标是通过管理端 Logo 接口上传的文件（`/platform-uploads/...`）。应用脚本在首次安装时上传，图片文件变了会再上传；运维在管理端换过 Logo 时则不动。仅挂载 `branding/assets/` 不会写入 `logo_url`。

默认人设包里的 `avatar_url` 是 `/static/branding/acme-mark.svg`。Compose 覆盖层把 `branding/assets/` 挂到 `api-gateway` 的 `/usr/share/nginx/html/static/branding`，nginx 从这个目录提供该 URL。请求后的 content-type 必须是 `image/*`。

## 3. 人设入门包

编辑 [`persona-templates.json`](../persona-templates.json)：

- 一次性修剪请保持 `"sync_mode": "replace_platform"`
- 恰好一个模板设置 `"is_default": true`
- 使用 `template_format`：`soul_identity`，含 `soul_template` 与 `identity_template`
- `avatar_url` 可为空或指向您托管的头像

固定与同步步骤见 [`persona-pack-pin.md`](./persona-pack-pin.md)。

## 4. 主机、TLS 与 ingress

- **Compose** — 在发布 `.env` 与反向代理中设置公开 URL；种子化 platform settings 时使用 `ADMIN_BASE`（见 `deploy/compose/README.md`）。
- **Helm** — 在 `deploy/helm/values-whitelabel.yaml` 中覆盖 `ingress.hosts`（默认示例：`hub.example.com`）。

除非那就是您的真实生产主机，否则不要在 fork 中将厂商参考主机名硬编码为**必需**默认值。

## 5. 主题令牌（可选）

[`branding/theme-tokens.json`](../branding/theme-tokens.json) 是团队用的**设计 SoT**（`_consumed_by_chatkit: false`）。在上游平台主题支持出现之前，这些键可能不会被应用。

## 6. OAuth（可选）

仅在需要将 Identity 作为 OAuth 提供方用于 embed 或第三方 RP 时：

- 在 `config/features.yaml` 中将 `operator.identity.oauth_provider_enabled` 设为 `true`（或在 `.env` 中显式覆盖 `OAUTH_PROVIDER_ENABLED=true`），并按 [`deploy/oauth-provider.env.example`](../deploy/oauth-provider.env.example) 配置 `OAUTH_ISSUER` / `OAUTH_LOGIN_URL`
- 遵循 [`skills/finhub-deploy/SKILL.md`](../skills/finhub-deploy/SKILL.md) 中的 **Phase 1.5**

默认 FinHub 白标路径**不**需要 OAuth。

## 7. 功能开关与 Durable 执行（Compose 默认）

自 FinHub 离线发布版 **`<MIN_FEATURES_YAML_RELEASE>`** 起（`1.1.36` / `1.1.37` 等更早版本不含 `config/features.yaml`，仍读取 `.env` / Helm `servicesEnv`），共享运行时 rollout 与 operator 开关统一由 **`config/features.yaml`** 管理（优先级：显式非空 env 覆盖 > `config/dev.yaml`（仅本地开发）> `config/features.yaml` > 旧版单服务 YAML 回退 > 代码默认值；YAML 中 `"off"`、`"on"`、`"yes"`、`"no"` 枚举字符串必须加双引号）。`features.honeytokens` 与 `features.auth_fabric` 保留在 `config/services.yaml`。

- 白标参考 `config/features.yaml`（参考模板，`apply-whitelabel.sh` 不会直接复制该文件）：[`deploy/features.yaml.example`](../deploy/features.yaml.example)
- Compose profile 与应急 `.env` 覆盖参考：[`deploy/durable-execution.env.example`](../deploy/durable-execution.env.example)
- Helm 路径：保持 `configBundle.enabled: false`，通过 `servicesEnv.<service>.<FLAG>` 覆盖单个开关（见 [`deploy/helm/README.zh-CN.md`](../deploy/helm/README.zh-CN.md)）
- `apply-whitelabel.sh` 会将 `durable-execution`（与 `readonly` 模式的 `finops-staff`）合并入 `FLEET_COMPOSE_PROFILES`，在 `${DEPLOY_ROOT}/config/features.yaml` 的 `rollout.durable_execution:` 下方写入 `# whitelabel-defaults-applied: durable_execution` 并将无行内注释的 `managed_admission: false` / `dp_chat_start: false` 翻为 `true`（除非 `.env` 显式关闭 `=0`/`false`/`no`/`off`），并在未设置时写入 `AI_INFRA_RS_DURABILITY_D1=1` — 不在 `.env` 中锁定默认开关。白标站点上 `dp_chat_start: true` 仍对 ag-ui-server、durable-execution 与 identity-service 生效；orchestrator 会忽略 `config/features.yaml` 与共享 `.env` 中的该开关。已启用 Host MCP 与轮次上下文绑定；本版本中 orchestrator 对话轮次路由提示默认保持关闭。在 YAML 中关闭时请保留 `# whitelabel-defaults-applied: durable_execution` 标记行以防重跑时被重新打开（从旧版升级的既有白标站点还须从 `.env` 删除 `DURABLE_EXECUTION_MANAGED_ADMISSION=1` / `DURABLE_EXECUTION_DP_CHAT_START=1` 或改为 `0`，因为 `.env` 优先级更高）。执行 `apply-whitelabel.sh` 后请运行 `./scripts/fleet.sh up -d --force-recreate` 并重建租户 claw 以使 `AI_INFRA_RS_DURABILITY_D1` 生效（单独修改 `config/features.yaml` 中某个开关后，请运行 `./scripts/fleet.sh up -d --force-recreate` 或列出所有读取该开关的服务）
- 说明：[Durable 执行](./capabilities.zh-CN.md#durable-执行)

Phase 1 范围内本仓库**不包含** Helm durable-execution 工作负载。

## 8. 声明启用的能力

在 [`deploy/enabled-capabilities.json`](../deploy/enabled-capabilities.json) 列出本部署打开的 「可选」和「看本版」验收 ID，例如 `{"version": 1, "enabled": ["MR-03"]}`。ID 取自 [`acceptance.zh-CN.md`](./acceptance.zh-CN.md)；每项怎么打开见 [`capabilities.zh-CN.md`](./capabilities.zh-CN.md)。这个文件本身不会打开任何功能。`apply-whitelabel.sh` 会列出它，发布包的 `./scripts/finhub-verify.sh` 会要求每个声明的行都达到 Pass；未声明的行保持 N/A。

## 9. 部署

向您的 **AI 代理** 提供：

- 另一份离线发布 tarball URL（默认地址在 [`tarball.md`](./tarball.md)）
- 本 fork 路径
- 用于 platform-settings PUT 的管理员凭据

加载 [`skills/finhub-deploy/SKILL.md`](../skills/finhub-deploy/SKILL.md)。

## 可选的后续工作

- `data/` 下的知识 / 资源种子（不在 v1 模板中）
- 从 `theme-tokens.json` 完整消费 CSS 主题
- 更多人设角色 — 保持 slug 唯一，变更后重新运行同步
