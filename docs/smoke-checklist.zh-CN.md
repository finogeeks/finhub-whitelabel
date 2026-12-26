[English](./smoke-checklist.md) | [简体中文](./smoke-checklist.zh-CN.md) | [繁體中文](./smoke-checklist.zh-TW.md)

# 冒烟清单

`./scripts/doctor.sh` 干净且 `./scripts/apply-whitelabel.sh "$WL_REPO"` 完成之后的短清单。它不代替 [`skills/finhub-verify/SKILL.md`](../skills/finhub-verify/SKILL.md)。该技能为 [`docs/acceptance.zh-CN.md`](./acceptance.zh-CN.md) 打分。

## 基础设施

- [ ] 正在运行的启动命令是 `./scripts/fleet.sh up -d`，且 `./scripts/doctor.sh` 干净。
- [ ] 登录 / 应用 URL 可访问（您配置的主机，例如 `https://hub.example.com`）。

## 品牌（Option B）

- [ ] 启动页与登录页显示来自 `branding/platform-settings.json` 的**您的** `product_name` 和 `login_hero`（非上游默认产品字符串）。
- [ ] 登录标是在**管理端 → 平台设置**上传的文件。仅有种子里的 `logo_url` 不会生效。见 [`admin-and-whitelabel.zh-CN.md`](./admin-and-whitelabel.zh-CN.md)。
- [ ] `GET /platform/settings` 的 `product_name` 与 `login_hero` 与种子一致。浏览器标题跟着中文产品名。`auth_login` / `auth_register` 只用于本地预览。

## Persona pack

- [ ] `PERSONA_TEMPLATE_CONFIG_PATH` 指向您挂载的 `persona-templates.json`。
- [ ] `./scripts/apply-whitelabel.sh` 已完成人设同步（`replace_platform`）。不要再单独跑一次 compose 同步。
- [ ] 人设选择器**仅**列出您 pack 中的模板（无完整默认目录 clutter）。
- [ ] 默认角色与 JSON 中 `is_default: true` 的模板一致（例如 **General**）。

## 部署前校验

- [ ] `./scripts/validate-artifacts.sh` 在 fork 上退出码为 0。

## 邮件渠道（仅当启用 Reloop connector）

- [ ] `email-connector` 健康（端口 `26464` 上 `GET /internal/health` 或发布包 doctor）。
- [ ] Admin → 渠道 → 邮件已保存；`POST /internal/test-connection` 成功（服务令牌）。
- [ ] 状态含 `transport_ready`、`domain_verified`（Webhook 就绪时含 `webhook_configured`）。
- [ ] API 冒烟：provision → bind → 入站邮件更新 `last_inbound_at`（见 [邮件渠道](./operations/email-channel.zh-CN.md)）。

## OAuth（仅当运行了 Phase 1.5）

- [ ] `config/features.yaml` 中 `operator.identity.oauth_provider_enabled: true`（或显式 `.env` 覆盖 `OAUTH_PROVIDER_ENABLED=true`）且 issuer URL 与主机一致。
- [ ] OAuth authorize 端点不返回 “provider disabled” 404。

## Honeytoken（仅当发布包配置纳入了租户）

出厂设置是 `enabled: false` 且 `tenants: {}`。租户列表为空时不注册路由。此时本节约过不勾。有人打开这条路径时，只有扫描器真正加载了包才算通过。见 [功能目录](./capabilities.zh-CN.md#honeytoken)。

- [ ] 模式为 `shadow` 或 `alert`，除非误报复核之后已经接受 `deny`。
- [ ] 安装过程把包放到每个扫描器读取的位置，且已有扫描器加载该包。
- [ ] 一次受控触发出现在该扫描器的记录里。控制台的 `enabled` 标志不能通过此项。
- [ ] **[GAP / 未来标准]** 新租户自动纳入，无需把每个租户 id 粘进配置 — 依赖万用 `all_tenants`（仅设计，未发布）。在此之前须在 `config/services.yaml` 中列出各租户 UUID。

## 冷路径标准（产品）

新客户或 **AI 代理** 应能在**不编辑 chatkit 源代码**的情况下，凭已解压的发布包、本仓库路径，发布包的许可证（随包内置），到达品牌化登录界面与修剪后的人设 pack（`LLM_API_KEY` 安装时可选）。
