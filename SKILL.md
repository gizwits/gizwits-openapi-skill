---
name: gizwits-openapi
description: 调用机智云（Gizwits）OpenAPI 管理与控制物联网设备。支持通过 Gizwits iOS DemoApp 扫码安全授权登录（端到端加密，AI 不接触明文 Token），查询已绑定设备列表、设备最新数据点状态、发送数据点控制指令、查询用户信息、设备共享与定时任务等。
---

# Gizwits OpenAPI Skill

通过本地脚本 `scripts/giz_cli.py` 调用机智云 OpenAPI。登录凭据由用户在 Gizwits iOS DemoApp 上**扫一扫**加密回传并保存在 `~/.config/gizwits-skill/credentials.json`（权限 `0600`）。

## 安全红线（必须严格遵守）

1. **绝不读取或打印明文 Token**：禁止读取 `~/.config/gizwits-skill/credentials.json`，禁止向用户索要 `token`、`appSecret` 或产品 `PS`。所有鉴权头由 `giz_cli.py` 在本地自动注入。
2. **读操作可直接执行，写操作必须先确认**：
   - **可直接执行**：`status`、`user`、`devices`、`device-status`，以及所有 `GET` 查询接口。
   - **必须先向用户确认再执行**：`control`（下发控制指令）、设备绑定/解绑、删除/修改定时任务、接收/取消共享、任何 `POST/PUT/DELETE` 有副作用操作。确认前先用 `--dry-run` 或明确列出 **目标设备名称 / DID / 具体参数**。
3. **不伪造设备状态**：接口返回离线或错误码时如实告知，不编造成功结果。

---

## 标准工作流

### 1. 检查登录状态 / 触发扫码登录

所有 CLI 命令均从本 Skill 目录执行（或使用绝对路径调用 `scripts/giz_cli.py`）：

```bash
python3 scripts/giz_cli.py status
```

若 `logged_in` 为 `false`，或任意命令返回退出码 `2`（`NOT_LOGGED_IN` / `AUTH_EXPIRED`），立即执行扫码登录：

```bash
python3 scripts/giz_cli.py login --client-name "AI Assistant"
```

- 命令会在终端打印二维码（同时生成 `/tmp/gizwits-ai-login-qr.png`），并在二维码下方显示 **4 位数字配对码**。
- 引导用户：**打开 Gizwits iOS DemoApp → 设备页右上角「扫一扫」→ 核对请求端信息并输入 4 位配对码 → 点击「确认授权给 AI」**。
- 授权完成后，命令自动解密并落盘凭据，返回脱敏后的 `server`、`app_id`、`uid_masked`。

### 2. 常用高频命令

```bash
# 查看当前用户信息
python3 scripts/giz_cli.py user

# 列出已绑定设备（含 did / product_key / dev_alias / is_online）
python3 scripts/giz_cli.py devices --limit 50

# 查询设备最新上报的数据点状态
python3 scripts/giz_cli.py device-status <DID>

# 预览控制请求（不实际下发）
python3 scripts/giz_cli.py control <DID> --attrs '{"power": true}' --dry-run

# 经用户确认后下发控制指令
python3 scripts/giz_cli.py control <DID> --attrs '{"power": true}'

# 退出登录（清除本地凭据）
python3 scripts/giz_cli.py logout
```

### 3. 调用任意其他 OpenAPI 接口

需要调用未封装快捷命令的接口时，**先查阅 `references/index.md`** 找到对应模块文档，核对 Path、Method、Query 和 Body 结构后再用通用透传命令调用：

```bash
python3 scripts/giz_cli.py call <METHOD> <PATH> [--query k=v] [--json '{...}'] [--dry-run]
```

例如：
```bash
# 查询历史数据点
python3 scripts/giz_cli.py call GET /app/devdata/<DID> --query type=status --query limit=20

# 查询设备共享列表
python3 scripts/giz_cli.py call GET /app/sharing --query sharing_type=0
```

---

## 按需参考文档（`references/`）

- 接口总索引：[references/index.md](references/index.md)
- 鉴权、区域域名与用户信息：[references/auth_and_user.md](references/auth_and_user.md)
- 设备列表、状态查询、数据点控制与绑定：[references/devices.md](references/devices.md)
- 设备共享、定时任务与分组：[references/sharing_and_scheduler.md](references/sharing_and_scheduler.md)
- 常见错误码与处理策略：[references/error_codes.md](references/error_codes.md)
