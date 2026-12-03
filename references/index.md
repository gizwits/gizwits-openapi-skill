# Gizwits OpenAPI 完整接口索引

来源：机智云官方 OpenAPI 文档（`https://devdocs.gizwits.com/zh-cn/Cloud/GizwitsOpenAPI_new.html`），共收录 **62** 个接口。

- **区域域名**：中国 `https://api.gizwits.com`｜美国 `https://usapi.gizwits.com`｜欧洲 `https://euapi.gizwits.com`（由 DemoApp 扫码自动带入）。
- **自动鉴权**：`giz_cli.py` 自动注入 `X-Gizwits-Application-Id` 与 `X-Gizwits-User-token`；标有 `AppSecret签名` / `ProductSecret签名` / `AppToken` 的接口需额外密钥，不属于扫码默认作用域。
- **读写护栏**：`GET` 查询可直接调用；`POST` / `PUT` / `DELETE` 写操作请先向用户确认参数（可使用 `--dry-run` 预览）。

| 模块 | 接口名称 | Method & Path | 鉴权 | 详情 |
| :--- | :--- | :--- | :--- | :--- |
| 用户管理 | 创建用户 | `POST /app/users` | 仅 AppID（扫码即用） | [users_and_messages.md](users_and_messages.md) |
| 用户管理 | 获取用户信息 | `GET /app/users` | AppID + UserToken（扫码即用） | [users_and_messages.md](users_and_messages.md) |
| 用户管理 | 修改用户信息 | `PUT /app/users` | AppID + UserToken（扫码即用） | [users_and_messages.md](users_and_messages.md) |
| 用户管理 | 用户登录 | `POST /app/login` | 仅 AppID（扫码即用） | [users_and_messages.md](users_and_messages.md) |
| 用户管理 | 获取APP Token | `POST /app/request_token` | AppID + AppSecret签名 | [users_and_messages.md](users_and_messages.md) |
| 用户管理 | 请求重置密码 | `POST /app/reset_password` | 仅 AppID（扫码即用） | [users_and_messages.md](users_and_messages.md) |
| 用户管理 | 验证码的获取和校验 | `POST /app/sms_code` | AppID + AppToken | [users_and_messages.md](users_and_messages.md) |
| 用户管理 | 获取图片验证码 | `GET /app/verify/codes` | AppID + AppToken | [users_and_messages.md](users_and_messages.md) |
| 用户管理 | 校验图片验证码并发送验证码 | `POST /app/verify/codes` | AppID + AppToken | [users_and_messages.md](users_and_messages.md) |
| 用户管理 | 校验短信验证码 | `PUT /app/verify/codes` | AppID + AppToken | [users_and_messages.md](users_and_messages.md) |
| 消息中心 | 查询消息列表 | `GET /app/messages?type=1&limit=20&skip=0` | AppID + UserToken（扫码即用） | [users_and_messages.md](users_and_messages.md) |
| 消息中心 | 标记已读和删除消息 | `PUT /app/messages/{id}?status=1` | AppID + UserToken（扫码即用） | [users_and_messages.md](users_and_messages.md) |
| 绑定管理 | 通过 MAC 地址绑定设备 | `POST /app/bind_mac` | AppID + UserToken + ProductSecret签名 | [bindings_and_devices.md](bindings_and_devices.md) |
| 绑定管理 | 解绑设备 | `DELETE /app/bindings` | AppID + UserToken（扫码即用） | [bindings_and_devices.md](bindings_and_devices.md) |
| 绑定管理 | 获取绑定列表 | `GET /app/bindings` | AppID + UserToken（扫码即用） | [bindings_and_devices.md](bindings_and_devices.md) |
| 绑定管理 | 通过二维码绑定设备 | `POST /app/bind_latest` | AppID + UserToken（扫码即用） | [bindings_and_devices.md](bindings_and_devices.md) |
| 绑定管理 | 修改绑定信息 | `PUT /app/bindings/{did}` | AppID + UserToken（扫码即用） | [bindings_and_devices.md](bindings_and_devices.md) |
| 绑定管理 | 查询设备绑定的Guest用户 | `GET /app/{did}/bindings` | AppID + UserToken（扫码即用） | [bindings_and_devices.md](bindings_and_devices.md) |
| 绑定管理 | 解绑 Guest 用户 | `DELETE /app/{did}/bindings` | AppID + UserToken（扫码即用） | [bindings_and_devices.md](bindings_and_devices.md) |
| 设备远程监控 | 获取设备最新状态 | `GET /app/devdata/{did}/latest` | 仅 AppID（扫码即用） | [bindings_and_devices.md](bindings_and_devices.md) |
| 设备远程监控 | 获取产品数据点定义 | `GET /app/datapoint?product_key={product_key}` | 仅 AppID（扫码即用） | [bindings_and_devices.md](bindings_and_devices.md) |
| 设备远程监控 | 获取设备详情 | `GET /app/devices/{did}` | AppID + UserToken（扫码即用） | [bindings_and_devices.md](bindings_and_devices.md) |
| 设备远程监控 | 获取设备的通信日志和上下线记录 | `GET /app/devices/{did}/raw_data?type={type}&start_time={start_time}&end_time={end_time}` | AppID + UserToken（扫码即用） | [bindings_and_devices.md](bindings_and_devices.md) |
| 设备远程监控 | 远程控制设备 | `POST /app/control/{did}` | AppID + UserToken（扫码即用） | [bindings_and_devices.md](bindings_and_devices.md) |
| 设备分享 | 创建分享邀请 | `POST /app/sharing` | AppID + UserToken（扫码即用） | [sharing.md](sharing.md) |
| 设备分享 | 查询分享邀请 | `GET /app/sharing?sharing_type={sharing_type}` | AppID + UserToken（扫码即用） | [sharing.md](sharing.md) |
| 设备分享 | 取消/收回分享 | `DELETE /app/sharing/{id}` | AppID + UserToken（扫码即用） | [sharing.md](sharing.md) |
| 设备分享 | 接受/拒绝分享 | `PUT /app/sharing/{id}` | AppID + UserToken（扫码即用） | [sharing.md](sharing.md) |
| 设备分享 | 获取二维码分享信息 | `GET /app/sharing/code/{code}` | AppID + UserToken（扫码即用） | [sharing.md](sharing.md) |
| 设备分享 | 接受二维码分享邀请 | `POST /app/sharing/code/{code}` | AppID + UserToken（扫码即用） | [sharing.md](sharing.md) |
| 设备分享 | 修改用户备注信息 | `PUT /app/sharing/{id}/alias?user_alias={user_alias}` | AppID + UserToken（扫码即用） | [sharing.md](sharing.md) |
| 设备分享 | owner 权限转移 | `POST /app/sharing/{did}/transfer?uid={uid}` | AppID + UserToken（扫码即用） | [sharing.md](sharing.md) |
| 设备分组 | 查询用户所有的分组 | `GET /app/group` | AppID + UserToken（扫码即用） | [groups_and_scenes.md](groups_and_scenes.md) |
| 设备分组 | 创建分组 | `POST /app/group` | AppID + UserToken（扫码即用） | [groups_and_scenes.md](groups_and_scenes.md) |
| 设备分组 | 删除设备分组 | `DELETE /app/group/{id}` | AppID + UserToken（扫码即用） | [groups_and_scenes.md](groups_and_scenes.md) |
| 设备分组 | 修改分组信息 | `PUT /app/group/{id}` | AppID + UserToken（扫码即用） | [groups_and_scenes.md](groups_and_scenes.md) |
| 设备分组 | 查询分组的设备信息 | `GET /app/group/{id}/devices` | AppID + UserToken（扫码即用） | [groups_and_scenes.md](groups_and_scenes.md) |
| 设备分组 | 将设备列表添加到分组 | `POST /app/group/{id}/devices?show_detail={show_detail}` | AppID + UserToken（扫码即用） | [groups_and_scenes.md](groups_and_scenes.md) |
| 设备分组 | 将设备列表从分组移除 | `DELETE /app/group/{id}/devices` | AppID + UserToken（扫码即用） | [groups_and_scenes.md](groups_and_scenes.md) |
| 设备分组 | 对设备分组内的设备统一控制 | `POST /app/group/{id}/control` | AppID + UserToken（扫码即用） | [groups_and_scenes.md](groups_and_scenes.md) |
| 设备联动 | 查询规则可用变量 | `GET /app/rules/params?product_key={product_key}` | AppID + UserToken（扫码即用） | [rules.md](rules.md) |
| 设备联动 | 查询联动规则列表 | `GET /app/rules?limit=20&skip=0` | AppID + UserToken（扫码即用） | [rules.md](rules.md) |
| 设备联动 | 创建联动规则 | `POST /app/rules` | AppID + UserToken（扫码即用） | [rules.md](rules.md) |
| 设备联动 | 删除联动规则 | `DELETE /app/rules/{rule_id}` | AppID + UserToken（扫码即用） | [rules.md](rules.md) |
| 设备联动 | 修改联动规则 | `PUT /app/rules/{rule_id}` | AppID + UserToken（扫码即用） | [rules.md](rules.md) |
| 用户场景 | 查询用户所有的场景 | `GET /app/scene` | AppID + UserToken（扫码即用） | [groups_and_scenes.md](groups_and_scenes.md) |
| 用户场景 | 创建场景 | `POST /app/scene` | AppID + UserToken（扫码即用） | [groups_and_scenes.md](groups_and_scenes.md) |
| 用户场景 | 删除场景 | `DELETE /app/scene/{id}` | AppID + UserToken（扫码即用） | [groups_and_scenes.md](groups_and_scenes.md) |
| 用户场景 | 修改场景信息 | `PUT /app/scene/{id}` | AppID + UserToken（扫码即用） | [groups_and_scenes.md](groups_and_scenes.md) |
| 用户场景 | 查询场景任务执行状态 | `GET /app/scene/{id}/task` | AppID + UserToken（扫码即用） | [groups_and_scenes.md](groups_and_scenes.md) |
| 用户场景 | 执行场景任务 | `POST /app/scene/{id}/task` | AppID + UserToken（扫码即用） | [groups_and_scenes.md](groups_and_scenes.md) |
| 定时任务管理 | 获取定时任务 | `GET /app/devices/{did}/scheduler?limit=20&skip=0` | AppID + UserToken（扫码即用） | [schedulers.md](schedulers.md) |
| 定时任务管理 | 创建定时任务 | `POST /app/devices/{did}/scheduler` | AppID + UserToken（扫码即用） | [schedulers.md](schedulers.md) |
| 定时任务管理 | 修改定时任务 | `PUT /app/devices/{did}/scheduler/{id}` | AppID + UserToken（扫码即用） | [schedulers.md](schedulers.md) |
| 定时任务管理 | 删除定时任务 | `DELETE /app/devices/{did}/scheduler/{id}` | AppID + UserToken（扫码即用） | [schedulers.md](schedulers.md) |
| 通用定时任务 | 获取定时任务 | `GET /app/common_scheduler?did={did}&group_id={group_id}&scene_id={scene_id}&limit={limit}&skip={skip}` | AppID + UserToken（扫码即用） | [schedulers.md](schedulers.md) |
| 通用定时任务 | 创建定时任务 | `POST /app/common_scheduler` | AppID + UserToken（扫码即用） | [schedulers.md](schedulers.md) |
| 通用定时任务 | 修改定时任务 | `PUT /app/common_scheduler/{id}` | AppID + UserToken（扫码即用） | [schedulers.md](schedulers.md) |
| 通用定时任务 | 删除定时任务 | `DELETE /app/common_scheduler/{id}` | AppID + UserToken（扫码即用） | [schedulers.md](schedulers.md) |
| 高级数据接口 | 获取设备聚合数据 | `PUT /app/devdata/{did}/agg_data` | AppID + UserToken（扫码即用） | [bindings_and_devices.md](bindings_and_devices.md) |
| 系统信息 | 查询 Open API 版本 | `GET /status` | 仅 AppID（扫码即用） | [system_and_errors.md](system_and_errors.md) |
| 系统信息 | 获取 Open API 所有的错误码 | `GET /errors` | 仅 AppID（扫码即用） | [system_and_errors.md](system_and_errors.md) |
