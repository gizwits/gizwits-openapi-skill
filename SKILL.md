---
name: gizwits-openapi
description: 调用机智云（Gizwits）官方 OpenAPI（62 个接口全覆盖）管理与控制物联网设备。支持通过 Gizwits iOS DemoApp 扫码安全授权登录（端到端加密，AI 不接触明文 Token），支持产品数据点定义查询、设备列表与状态监控、远程控制、设备分组、用户场景、设备联动规则、定时任务、设备分享、消息中心与聚合统计数据。
---

# Gizwits OpenAPI Skill

基于机智云官方 OpenAPI 文档（`GizwitsOpenAPI_new`，62 个接口），通过本地脚本 `scripts/giz_cli.py` 黑盒注入凭据执行请求。登录凭据由用户在 Gizwits iOS DemoApp 上**扫一扫**端到端加密回传，落盘至 `~/.config/gizwits-skill/credentials.json`（权限 `0600`）。

## 安全红线（必须严格遵守）

1. **绝不读取或打印明文 Token**：禁止读取 `~/.config/gizwits-skill/credentials.json`，禁止向用户索要 `token`、`appSecret` 或产品 `PS`。所有鉴权头由 `giz_cli.py` 本地自动注入。
2. **读操作可直接执行，写操作必须先确认**：
   - **可直接执行**：`status`、`user`、`messages`、`devices`、`device-detail`、`device-status`、`datapoints`、`device-logs`、`agg-data`、`sharing`、`groups`、`group-devices`、`scenes`、`rules`、`schedulers`、`api-version`，以及任意 `GET` 查询。
   - **必须先向用户确认再执行**：`control`、`group-control`、`scene-run`，以及设备绑定/解绑、分享/Owner 权限转移、创建/修改/删除分组、场景、联动规则、定时任务、修改用户资料等任何有副作用的操作。执行前先明确列出 **目标对象（名称/DID/ID）与具体参数**（可用 `--dry-run` 预览）。
3. **控制前先查数据点定义**：下发 `control` / `group-control` 前，先用 `datapoints <product_key> --summary` 核对数据点字段名、类型、取值范围与只读属性（避免 `9025 attr invalid`），并用 `devices` 核对设备是否在线（避免 `9042 device offline`）。
4. **不伪造设备状态**：接口返回离线、未绑定或错误码时如实告知，不编造成功结果。

---

## 标准工作流

### 1. 检查登录状态 / 扫码授权登录

```bash
python3 scripts/giz_cli.py status
```

若 `logged_in` 为 `false`，或任意命令返回退出码 `2`（`NOT_LOGGED_IN` / `AUTH_EXPIRED`，对应官方错误码 `9004` / `9006`），按当前运行环境选择合适的二维码输出方式发起登录：

- **命令行 / 终端对话环境（推荐用字符二维码）**：
  ```bash
  python3 scripts/giz_cli.py login --start-only --qr-mode terminal --client-name "AI Assistant"
  ```
  - 立刻返回 JSON（含 `qr_terminal` 与 `pair_code`，**不暴露密钥**）。
  - 将 `qr_terminal` 原样放进等宽代码块发给用户，并在下方醒目写出 **4 位配对码**，提示用户打开 **Gizwits iOS DemoApp → 设备页右上角「扫一扫」→ 输入 4 位配对码 → 点击「确认授权给 AI」**。
- **图形界面 / 支持图片展示的聊天环境（推荐用含配对码的 PNG 图片）**：
  ```bash
  python3 scripts/giz_cli.py login --start-only --qr-mode image --client-name "AI Assistant"
  ```
  - 立刻生成 PNG 图片（默认 `/tmp/gizwits-ai-login-qr.png`），**图片底部已自带大号 4 位 `PAIR CODE`**，直接把图片展示给用户扫码并输入图中的配对码即可。
- **展示二维码后，等待手机端确认**：
  ```bash
  python3 scripts/giz_cli.py login --wait
  ```
  - 确认后 CLI 自动本地解密并落盘至 `~/.config/gizwits-skill/credentials.json`（`0600`），同时自动清理临时会话与临时二维码图片，只返回脱敏后的 `server`、`app_id`、`uid_masked`。
- **用户直接在本地终端手动执行**：直接运行 `python3 scripts/giz_cli.py login`（`--qr-mode auto` 会自动识别 TTY 命令行直接打印字符二维码并阻塞等待；浅色终端可加 `--light-terminal`）。

### 2. 高频快捷命令

```bash
# 账户与消息
python3 scripts/giz_cli.py user
python3 scripts/giz_cli.py messages --type 1 --limit 20

# 设备发现、数据点定义与状态监控
python3 scripts/giz_cli.py devices --limit 50 --show-proto-ver
python3 scripts/giz_cli.py datapoints <PRODUCT_KEY> --summary
python3 scripts/giz_cli.py device-detail <DID>
python3 scripts/giz_cli.py device-status <DID>
python3 scripts/giz_cli.py device-logs <DID> --type online --start-time <START_SEC> --end-time <END_SEC>

# 设备控制（先 --dry-run 预览并获用户确认后再去掉 --dry-run）
python3 scripts/giz_cli.py control <DID> --attrs '{"power": true}' --dry-run

# 分组、场景、联动、定时与分享
python3 scripts/giz_cli.py groups
python3 scripts/giz_cli.py group-devices <GROUP_ID>
python3 scripts/giz_cli.py group-control <GROUP_ID> --attrs '{"power": false}' --dry-run
python3 scripts/giz_cli.py scenes
python3 scripts/giz_cli.py scene-run <SCENE_ID> --dry-run
python3 scripts/giz_cli.py rules
python3 scripts/giz_cli.py schedulers --did <DID>
python3 scripts/giz_cli.py sharing --sharing-type 0

# 高级聚合数据与系统状态
python3 scripts/giz_cli.py agg-data <DID> --start-ts <MS> --end-ts <MS> --attrs temp --aggregator avg --unit hours
python3 scripts/giz_cli.py api-version
```

### 3. 全量 62 个 OpenAPI 通用调用

需要调用未封装快捷命令的接口（如修改设备别名、建/改/删定时任务、联动规则、设备分享、场景管理等）时，**先查阅 `references/index.md`** 定位所属模块文档，确认精确 Method / Path / Query / Body 后调用：

```bash
python3 scripts/giz_cli.py call <METHOD> <PATH> [--query k=v] [--json '{...}'] [--no-user-token] [--dry-run]
```

> 注意：标有 `AppSecret签名`、`ProductSecret签名`（如 `/app/bind_mac`）或 `AppToken`（如短信/图片验证码）的极少数接口需要应用或产品密钥，不在 DemoApp 扫码授权范围内，不可调用或索要密钥。

---

## 按需查阅官方参考文档（`references/`）

- **全量 62 接口总索引**：[references/index.md](references/index.md)
- **用户管理（10）与消息中心（2）**：[references/users_and_messages.md](references/users_and_messages.md)
- **绑定管理（7）、设备远程监控（5）与聚合数据（1）**：[references/bindings_and_devices.md](references/bindings_and_devices.md)
- **设备分享与 Owner 转移（8）**：[references/sharing.md](references/sharing.md)
- **设备分组（8）与用户场景（6）**：[references/groups_and_scenes.md](references/groups_and_scenes.md)
- **设备联动规则（5）**：[references/rules.md](references/rules.md)
- **设备定时任务（4）与通用定时任务（4）**：[references/schedulers.md](references/schedulers.md)
- **系统信息（2）与官方完整错误码表（67 条）**：[references/system_and_errors.md](references/system_and_errors.md)
