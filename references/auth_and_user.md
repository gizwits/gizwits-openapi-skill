# 鉴权、区域与用户信息

## 区域域名与请求头（由 `giz_cli.py` 自动注入）

- 中国区：`https://api.gizwits.com`
- 美国区：`https://usapi.gizwits.com`
- 欧洲区：`https://euapi.gizwits.com`
- 自动附加请求头：
  - `X-Gizwits-Application-Id: <app_id>`
  - `X-Gizwits-User-token: <token>`

## 1. 获取当前用户信息

- **Method & Path**: `GET /app/users`
- **快捷命令**: `python3 scripts/giz_cli.py user`
- **常见返回字段**: `uid`, `username`, `phone`, `email`, `name`, `remark`, `is_anonymous`, `lang`

## 2. 修改当前用户信息（写操作，需确认）

- **Method & Path**: `PUT /app/users`
- **示例**:
  ```bash
  python3 scripts/giz_cli.py call PUT /app/users --json '{"name": "新昵称"}' --dry-run
  ```
