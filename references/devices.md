# 设备列表、状态查询、控制与绑定

## 1. 查询已绑定设备列表

- **Method & Path**: `GET /app/bindings`
- **快捷命令**: `python3 scripts/giz_cli.py devices [--limit 20] [--skip 0] [--show-disabled]`
- **Query 参数**:
  - `limit`: 返回条数（默认 20）
  - `skip`: 偏移量（默认 0）
  - `show_disabled`: `1` 时包含已禁用设备
- **常见返回字段** (`devices[]`):
  - `did`: 设备唯一 ID（后续查询状态、控制均需要）
  - `product_key`: 产品 PK
  - `mac`: 设备 MAC
  - `dev_alias`: 设备别名
  - `remark`: 备注
  - `is_online`: 是否在线（boolean）
  - `is_disabled`: 是否禁用
  - `role`: 角色（`owner` / `normal` / `special` / `guest`）

## 2. 查询设备最新状态（数据点快照）

- **Method & Path**: `GET /app/devdata/{did}/latest`
- **快捷命令**: `python3 scripts/giz_cli.py device-status <DID>`
- **常见返回字段**:
  - `did`: 设备 ID
  - `updated_at`: 最近上报时间戳（秒）
  - `attr`: 数据点键值字典（如 `{"power": true, "brightness": 80}`）

## 3. 控制设备（写操作，必须先向用户确认！）

- **Method & Path**: `POST /app/control/{did}`
- **快捷命令**:
  - 数据点控制：`python3 scripts/giz_cli.py control <DID> --attrs '{"power": true}'`
  - 原始字节透传：`python3 scripts/giz_cli.py control <DID> --raw '[16, 1, 0]'`
- **建议流程**:
  1. 先查 `devices` 确认目标设备的 `did`、`dev_alias` 与 `is_online == true`；
  2. 先查 `device-status <DID>` 确认数据点字段名和取值类型（布尔/数值/枚举/扩展）；
  3. 向用户复述目标设备名称、DID 与待修改的数据点值，获得确认后再去掉 `--dry-run` 下发；
  4. 下发 1~2 秒后可再次查 `device-status <DID>` 验证状态已更新。

## 4. 查询设备历史数据

- **Method & Path**: `GET /app/devdata/{did}`
- **示例**:
  ```bash
  python3 scripts/giz_cli.py call GET /app/devdata/<DID> \
    --query type=status --query start_time=1733200000 --query end_time=1733210000 --query limit=20
  ```

## 5. 修改设备别名 / 备注（写操作，需确认）

- **Method & Path**: `PUT /app/bindings/{did}`
- **Body**: `{"dev_alias": "客厅香薰机", "remark": "主卧"}`

## 6. 绑定 / 解绑设备（写操作，需确认）

- **明文绑定**: `POST /app/bindings`
  - Body: `{"devices": [{"did": "<DID>", "passcode": "<PASSCODE>"}]}`
- **加密二维码内容绑定**: `POST /app/bind_latest`
  - Body: `{"qr_content": "<RAW_QR>", "set_owner": 0}`
- **解绑设备（高危，必须二次确认！）**: `DELETE /app/bindings`
  - Body: `{"devices": [{"did": "<DID>"}]}`
