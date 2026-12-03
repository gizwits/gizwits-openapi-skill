# Gizwits OpenAPI 接口索引

所有请求域名由扫码授权时确定的 `server` 决定（中国 `api.gizwits.com` / 美国 `usapi.gizwits.com` / 欧洲 `euapi.gizwits.com`），`giz_cli.py` 会自动注入 `X-Gizwits-Application-Id` 与 `X-Gizwits-User-token`。

| 模块 | 常用接口 | Method & Path | 详细文档 |
| :--- | :--- | :--- | :--- |
| 用户信息 | 获取当前用户资料 | `GET /app/users` | [auth_and_user.md](auth_and_user.md) |
| 用户信息 | 更新当前用户资料 | `PUT /app/users` | [auth_and_user.md](auth_and_user.md) |
| 设备列表 | 获取已绑定设备列表 | `GET /app/bindings` | [devices.md](devices.md) |
| 设备控制 | 下发控制指令（数据点 / 透传） | `POST /app/control/{did}` | [devices.md](devices.md) |
| 设备状态 | 获取设备最新上报数据 | `GET /app/devdata/{did}/latest` | [devices.md](devices.md) |
| 设备历史 | 查询设备历史数据 | `GET /app/devdata/{did}` | [devices.md](devices.md) |
| 设备绑定 | 绑定设备（DID + Passcode） | `POST /app/bindings` | [devices.md](devices.md) |
| 设备绑定 | 二维码加密内容绑定设备 | `POST /app/bind_latest` | [devices.md](devices.md) |
| 设备绑定 | 解绑设备 | `DELETE /app/bindings` | [devices.md](devices.md) |
| 设备备注 | 修改设备别名与备注 | `PUT /app/bindings/{did}` | [devices.md](devices.md) |
| 设备共享 | 查询共享记录 | `GET /app/sharing` | [sharing_and_scheduler.md](sharing_and_scheduler.md) |
| 设备共享 | 查看/接收二维码共享 | `GET/POST /app/sharing/code/{code}` | [sharing_and_scheduler.md](sharing_and_scheduler.md) |
| 定时任务 | 查询/创建/修改/删除定时任务 | `GET/POST/PUT/DELETE /app/common_scheduler` | [sharing_and_scheduler.md](sharing_and_scheduler.md) |
| 设备分组 | 查询/创建/管理设备分组 | `GET/POST/PUT/DELETE /app/group` | [sharing_and_scheduler.md](sharing_and_scheduler.md) |
| 错误码 | 常见 `error_code` 及重试/重登策略 | — | [error_codes.md](error_codes.md) |

> 注：本目录为初版通用 OpenAPI 参考；如接入公司自定义 AEP 扩展接口，按模块直接补充到对应 `.md` 文件并在本表加一行即可。
