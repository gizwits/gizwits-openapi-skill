# 机智云 OpenAPI 常见错误码

| `error_code` | 含义 | AI 推荐处理动作 |
| :--- | :--- | :--- |
| `9004` | `user token invalid`（Token 失效或过期） | CLI 会返回 `AUTH_EXPIRED`（退出码 `2`），直接引导用户重新运行 `login` 扫码续期 |
| `9005` | `appid invalid`（应用 ID 无效或区域不匹配） | 核对 DemoApp 中选择的区域（中国/美国/欧洲）和 AppID 配置，重新扫码 |
| `9006` | `user token expired`（Token 过期） | 同 `9004`，重新执行 `login` 扫码 |
| `9014` | `device not bound`（设备未绑定到当前账号） | 先执行 `devices` 确认目标 DID 是否在当前账号下 |
| `9017` | `device offline`（设备当前离线） | 如实告知用户设备离线，无法执行云端控制 |
| `9037` | `data point invalid`（数据点字段或值不合法） | 先查 `device-status <DID>` 核对数据点名称和类型 |
| `9042` | `request frequency too high`（请求频率过高） | 停止高频重试，等待几秒后再操作 |
