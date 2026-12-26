[English](./admin-and-whitelabel.md) | [简体中文](./admin-and-whitelabel.zh-CN.md) | [繁體中文](./admin-and-whitelabel.zh-TW.md)

# 管理端与白标仓库的边界

FinHub 管理端已经可以改 Logo、文案，并拉取预置技能。本仓库不取代这些页面。它种子**人设模板**、**产品文案**和 **Logo**。文案和 Logo 与管理端写的是同一条设置，所以 `apply-whitelabel.sh` 每次运行都会判断这两项归哪一方。

对照实现：identity-service `GET/PUT /admin/config/platform-settings`、`POST /admin/config/platform-settings/logo`，skill-service `POST /admin/skills/sync-preset`。

## 三层定制

| 层 | 内容在哪 | 谁来改 | 重新应用或升级后是否保留 |
| --- | --- | --- | --- |
| **L0 — 发布包** | 离线发布包：镜像、compose/Helm、`.env.example`（含随包 license）、`config/features.yaml`（自 `<MIN_FEATURES_YAML_RELEASE>`+ 起）、`config/services.yaml` | 供应商 | 由下一个发布包替换。`.env` 里的密钥会保留；未改动的旧版默认开关行由 `upgrade-env.sh` 迁移（绝不清理 `DURABLE_EXECUTION_*`、`FINCLAW_GUEST_FLAT_WORKSPACE` 与 `PLATFORM_POOL_ISOLATION_READY`）；随包 license 随新发布包刷新。`upgrade-offline-release.sh` 会对 `config/features.yaml` 做三方合并（未改动的默认值采纳新版本默认；客户修改与 `# whitelabel-defaults-applied: durable_execution` 标记一并保留；再次运行升级时保留升级后的修改）。若无法读取 `config/.features.yaml.shipped`，合并会输出 `WARN_BASELINE_UNREADABLE`，且不会采纳新默认值。升级会注释掉不是 `mixed` 的 `AUTH_MODE` 行以及 `AGENT_MODE=emulated`，并匹配 `export` 与行首空白形式，因为这些行原先无效；`doctor.sh` 会重复这两条警告。`AUTH_MODE=local` 也会被注释掉，站点保持 `mixed`，与 `main` 相同。若站点确实使用 OIDC，请在升级后取消 `AUTH_MODE=oidc` 的注释；若确实使用 emulated agent，请取消 `AGENT_MODE=emulated` 的注释。`doctor.sh` 会查询 `identity.identity_providers` 中是否存在已启用的 OIDC 提供方。旧的按服务 YAML 按打包后的发布 Compose 以及 `main` 当时的完整优先级迁移：只有该部署真正把变量传进进程时，非空的旧 `.env` 才算进程环境；否则看该部署注入的非空 Compose/Helm 默认值；然后是该服务挂载且当时会读取的旧 YAML；最后是默认值。打包后的 override 把整个 `./config` 挂进 ag-ui-server、identity-service、skill-service 和 persona-service。读者不一致时，升级会写入按服务的 `CHATKIT_PIN_<SERVICE>_<ENV>`。文档中的环境变量优先于 pin；修改 `config/features.yaml` 不会盖过 pin。要改用共享值，删除对应的 pin 行。修改 `config/features.yaml` 后，请用 `./scripts/fleet.sh up -d --force-recreate` 重建整个栈。 |
| **L1 — 本仓库** | `branding/`、`persona-templates.json`、`deploy/compose/` 与 `deploy/helm/` 覆盖层、`deploy/enabled-capabilities.json`（另含仅供参考的 `deploy/features.yaml.example` 与 `deploy/durable-execution.env.example`，`apply-whitelabel.sh` 不直接读取这两个示例文件） | 你们的 fork，用 Git 管理 | 每次升级或仓库改动后，重新执行 `./scripts/apply-whitelabel.sh "$WL_REPO"`。 |
| **L2 — 管理端** | identity `platform_settings`、租户、技能、模型 | 运维，在运行时修改 | 保留。重新应用不会覆盖在管理端改过的文案或 Logo。 |

## 不会互相覆盖的部分

| 管理端操作 | 写入位置 | 本仓库 |
| --- | --- | --- |
| **同步预置技能**（技能目录） | skill-service 的 catalog 卷和平台技能行 | 不挂 catalog，不调用 sync-preset，也不隐藏技能 |
| **人设包**固定 + `replace_platform` | 仅平台人设模板（`tenantId` 为空） | `persona-templates.json`。每次应用都会用人设包替换平台模板；租户和用户自建的人设不受影响。 |
| **上传 / 移除 Logo** | `platform_settings.logo_url`，路径为 `/platform-uploads/...` | 由应用脚本从 `branding/assets/` 上传，规则见下 |
| **改产品名、登录主文案、表单文案** | 同一条 `platform_settings` | 由应用脚本写入，规则见下 |

预置技能同步和白标部署谁先谁后都可以。再次同步技能不会重置品牌或人设包。人设修剪不会安装、隐藏或删除技能。

Compose profile 名 `persona-skill` 是发布包里的**人设**栈，不是 `POST /admin/skills/sync-preset`。

离线目录：管理端按钮下载的是发布包里的 `catalog_seed` 地址（或你们的内网镜像）。这是网络和发布包的事，本仓库不改这个 URL。

## 品牌：一条设置，两个写入方

运行时以 identity 的 `site_config` 键 `platform_settings` 为准，在**管理端 → 平台设置**里修改。

应用脚本从 [`branding/platform-settings.json`](../branding/platform-settings.json) 发送这些键：

| 种子字段 | 线上效果 |
| --- | --- |
| `product_name`、`login_hero` | 写入（必填）。 |
| `auth_login`、`auth_register`、`family_line`、`auth_show_marquee` | 存在时写入。空字符串表示清空该行。 |
| `logo_url` | 不发送。其中的文件名决定上传 `branding/assets/` 里的哪张图；找不到时用第一张图。 |
| `document_titles` | 不发送。浏览器标题跟着中文产品名走。 |

### 重复执行时谁说了算

应用脚本把上次写入的值记在发布根目录的 `.finhub-whitelabel-state.json`，然后对文案和 Logo 分别比较三方的值：

| 线上值与上次应用相比 | 结果 |
| --- | --- |
| 相同（没人在管理端改过该字段） | 该字段写入 Git 种子，仓库改动因此能到达部署；其它字段各自判断。图片文件变了、且应用记录里仍有我们上传时的指纹，才重新上传 Logo。 |
| 不同（在管理端改过该字段） | 该字段保留管理端的值，脚本会列出保留了哪些字段；未改过的字段仍可写入种子。 |
| 还没有记录 | 平台仍是默认名称、或已经等于种子时写入文案。未设置 Logo 时上传 Logo。其余情况保留线上值。 |

参数：

- `--force-platform-settings` — 即使管理端改过，也写入 Git 种子并上传 Logo。
- `--preserve-platform-settings` — 不 PUT 文案、不上传 Logo；只给已经等于种子的字段记下基线，方便之后默认模式安全比较。人设和覆盖层照常应用。

[`branding/theme-tokens.json`](../branding/theme-tokens.json) 仍只是设计参照（`_consumed_by_chatkit: false`）。

## 建议怎么用

1. **首次安装** — `doctor.sh` 干净之后，`./scripts/apply-whitelabel.sh "$WL_REPO"` 挂载品牌、同步人设、引导管理员、写入文案并上传 Logo。不要拆成单独步骤。
2. **上线后改文案或 Logo** — 用**平台设置**。之后重新应用会保留这些改动。
3. **以 Git 为文案来源** — 改种子后重新执行应用脚本。若运维在管理端改过同一字段，脚本会保留并提示；确定以 Git 为准时，用 `--force-platform-settings` 再执行一次。
4. **升级** — 先执行发布包的升级脚本，再执行一次 `./scripts/apply-whitelabel.sh "$WL_REPO"`。L2 的改动保留。
5. **预置技能** — 目录 pin 要刷新时，用**同步预置技能**。不要指望 `persona-templates.json` 改变技能市场。
6. **人设** — 固定和替换仍按 [`persona-pack-pin.zh-CN.md`](./persona-pack-pin.zh-CN.md)。人设选择器不是技能目录。
