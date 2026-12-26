[English](./README.md) | [简体中文](./README.zh-CN.md) | [繁體中文](./README.zh-TW.md)

# Docker Compose 覆盖层

白标覆盖文件：人设固定、platform settings 文件挂载、品牌资源通过 `/static/branding` 对外提供。它们是发布命令的输入，不是第二次启动。

`./scripts/doctor.sh` 干净之后，在已解压的发布目录：

```bash
./scripts/apply-whitelabel.sh "$WL_REPO"
```

该命令挂载此覆盖层、同步人设包、引导管理员、PUT 平台设置，并上传 Logo。唯一启动命令是 `./scripts/fleet.sh up -d`。compose 文件名以已解压发布包的 README 为准。

文档默认示例主机：**`hub.example.com`**。

## Durable execution profile 与 `config/features.yaml`（白标默认）

白标通过 `deploy/.env` 中的 `FLEET_COMPOSE_PROFILES` 启用 `durable-execution` Compose profile（[`deploy/durable-execution.env.example`](../durable-execution.env.example)）。自离线发布版 **`<MIN_FEATURES_YAML_RELEASE>`** 起（`1.1.36` / `1.1.37` 等更早版本不含 `config/features.yaml`，仍通过 `.env` 控制），`apply-whitelabel.sh` 会在 `${DEPLOY_ROOT}/config/features.yaml` 的 `rollout.durable_execution:` 下方写入 `# whitelabel-defaults-applied: durable_execution` 并将无行内注释的 `managed_admission: false` / `dp_chat_start: false` 翻为 `true`（除非 `.env` 显式关闭 `=0`/`false`/`no`/`off`；完整参考见 [`deploy/features.yaml.example`](../features.yaml.example)），并在未设置时向 `.env` 写入 `AI_INFRA_RS_DURABILITY_D1=1`，不在 `.env` 中锁定常规默认开关。白标站点上 `dp_chat_start: true` 仍对 ag-ui-server、durable-execution 与 identity-service 生效；orchestrator 会忽略 `config/features.yaml` 与共享 `.env` 中的该开关。已启用 Host MCP 与轮次上下文绑定；本版本中 orchestrator 对话轮次路由提示默认保持关闭。在 YAML 中关闭时请保留 `# whitelabel-defaults-applied: durable_execution` 标记行以防重跑时被翻回 `true`（从旧版升级的既有白标站点还须从 `.env` 删除 `DURABLE_EXECUTION_MANAGED_ADMISSION=1` / `DURABLE_EXECUTION_DP_CHAT_START=1` 或改为 `0`，因为 `.env` 优先级更高）。执行 `apply-whitelabel.sh` 后请运行 `./scripts/fleet.sh up -d --force-recreate`，随后重建租户 claw 以使 `AI_INFRA_RS_DURABILITY_D1` 生效（单独修改 `config/features.yaml` 中某个开关后，请运行 `./scripts/fleet.sh up -d --force-recreate` 或列出所有读取该开关的服务）。优先级：`env 覆盖 > config/dev.yaml（仅本地开发）> config/features.yaml > 旧版单服务 YAML 回退 > 代码默认值`。Phase 1 仅 Compose — 本模板无 Helm durable 工作负载。见 [`docs/capabilities.zh-CN.md`](../../docs/capabilities.zh-CN.md#durable-执行)。

## 文件

| File | Role |
|------|------|
| `docker-compose.whitelabel.override.yml` | Persona pin、platform settings 挂载、**`api-gateway`** 将品牌资源挂到 `/usr/share/nginx/html/static/branding`（URL `/static/branding`） |
| `docker-compose.services-config.override.yml` | 可选：将 `config/services.yaml` 挂到 **identity-service** 与 **orchestrator** 的 `/app/config/services.yaml`（仅在你编辑该文件时合并） |

## 环境路径

```bash
export WL_PERSONA_PACK_HOST_PATH=/path/to/finhub-whitelabel/persona-templates.json
export WL_PLATFORM_SETTINGS_HOST_PATH=/path/to/finhub-whitelabel/branding/platform-settings.json
export WL_BRANDING_ASSETS_HOST_PATH=/path/to/finhub-whitelabel/branding/assets
export WL_SERVICES_YAML_HOST_PATH=/path/to/your-release/config/services.yaml   # 仅在使用 services-config 可选覆盖层时设置
```

`apply-whitelabel.sh` 会为挂载设置这些路径。人设同步时，发布包也可能读取 `PERSONA_TEMPLATE_PACK_HOST_PATH` — 同一 pack 文件。

不要用 `docker compose up` 做白标步骤，也不要用它启动。PUT 只保存 `product_name` 和 `login_hero`，Logo 由脚本另行上传：[`docs/admin-and-whitelabel.zh-CN.md`](../../docs/admin-and-whitelabel.zh-CN.md)。人设固定的含义：[`docs/persona-pack-pin.zh-CN.md`](../../docs/persona-pack-pin.zh-CN.md)。

## 可选 `services.yaml`（identity-service 与 orchestrator）

当 **identity-service** 与 **orchestrator** 必须读取同一份已编辑的 `config/services.yaml`（服务发现及 `features.honeytokens`、`features.auth_fabric`；其余运行时开关位于 `config/features.yaml`）时，合并可选覆盖层并重启这两个服务：

```bash
# compose 文件名：已解压发布包 README。不能代替 ./scripts/fleet.sh up -d。
docker compose -f <compose-file-from-release-readme> \
  -f deploy/compose/docker-compose.whitelabel.override.yml \
  -f deploy/compose/docker-compose.services-config.override.yml \
  up -d identity-service orchestrator
```

`WL_SERVICES_YAML_HOST_PATH` 默认为发布包根目录下的 `./config/services.yaml`。若不维护自定义 `services.yaml`，请勿添加该 `-f` 文件。
