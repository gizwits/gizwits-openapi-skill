# 用户管理与消息中心

## 协议与请求头约定

- **通用请求头**（`giz_cli.py` 自动注入）：`X-Gizwits-Application-Id`、`X-Gizwits-User-token`（UserToken 默认有效期 180 天，失效时返回 `9004` / `9006`）。
- **MD5 签名约定**（仅需 `AppSecret` / `ProductSecret` 的少数接口）：32 位小写 `md5(secret + timestamp)`。

## 创建用户

- **Method & Path**: `POST /app/users`
- **鉴权要求**: 仅 AppID（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| phone_id | string | 否 | body | 匿名标识,匿名注册的请求参数 |
| username | string | 否 | body | 用户名,用户名密码注册的请求参数 |
| password | string | 否 | body | 密码,用户名密码注册、手机注册、邮箱注册的请求参数 |
| email | string | 否 | body | 邮件地址,邮箱注册的请求参数 |
| phone | string | 否 | body | 手机号码,手机号码，手机注册的请求参数 |
| code | string | 否 | body | 验证码,短信验证码，手机注册的请求参数 |
| lang | string | 否 | body | 语言:en，zh-cn |
| src | string | 否 | body | 平台类型:qq,sina,baidu,wechat,twitter,facebook,google, amazon |
| uid | string | 否 | body | 第三方登录平台返回的uid |
| token | string | 否 | body | 第三方登录平台返回的token |

### 响应字段

| 参数 | 类型 | 描述 |
| :--- | :--- | :--- |
| uid | string | 用户唯一id |
| token | string | 用户token |
| expire_at | integer | token过期时间（时间戳） |

### 示例 JSON

```json
{
  "token": "f8324047f20144f6914e7be19304f943",
  "uid": "f082f4e235974cfeb6a1b40a6024f47e",
  "expire_at": 1504772734
}
```

## 获取用户信息

- **Method & Path**: `GET /app/users`
- **鉴权要求**: AppID + UserToken（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-User-token | string | 是 | header | 用户token |

### 响应字段

| 参数 | 类型 | 描述 |
| :--- | :--- | :--- |
| username | string | 用户名 |
| phone | string | 手机号码 |
| email | string | 注册邮箱 |
| name | string | 姓名 |
| gender | string | 性别，M：男, F：女, N：未知 |
| birthday | string | 生日，日期格式：YYYY-MM-DD or MM-DD |
| address | string | 地址 |
| lang | string | 语言版本en, zh-cn |
| remark | string | 备注 |
| uid | string | 用户唯一id |
| is_anonymous | boolean | 是否匿名用户 |

### 示例 JSON

```json
{
    "username": "gizwits",
    "uid": "f082f4e235974cfeb6a1b40a6024f47e",
    "phone": "18888888888",
    "birthday": "2017-01-01",
    "address": "guangzhou",
    "lang": "zh-cn",
    "remark": "remark",
    "name": "gizwits",
    "is_anonymous": false,
    "gender": "M",
    "email": "club@gizwits.com"
}
```

## 修改用户信息

- **Method & Path**: `PUT /app/users`
- **鉴权要求**: AppID + UserToken（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-User-token | string | 是 | header | 用户token |
| username | string | 否 | body | 用户名，用于匿名转普通用户 |
| password | string | 否 | body | 密码，用于匿名转普通用户 |
| phone | string | 否 | body | 手机号码，用于匿名转手机注册用户 |
| code | string | 否 | body | 验证码，用于匿名转手机注册用户 |
| old_pwd | string | 否 | body | 旧密码，用于修改密码 |
| new_pwd | string | 否 | body | 新密码，用于修改密码 |
| email | string | 否 | body | 注册邮箱，用于匿名转邮箱注册用户 |
| name | string | 否 | body | 姓名 |
| gender | string | 否 | body | 性别，M：男, F：女, N：未知 |
| birthday | string | 否 | body | 生日，日期格式：YYYY-MM-DD or MM-DD |
| address | string | 否 | body | 地址 |
| lang | string | 否 | body | 语言版本en, zh-cn |
| remark | string | 否 | body | 备注 |

### 响应字段

| 参数 | 类型 | 描述 |
| :--- | :--- | :--- |
| updatedAt | string | 修改时间(UTC时间) |

### 示例 JSON

```json
{
  "updatedAt": "2017-01-01T08:32:56.996638"
}
```

## 用户登录

- **Method & Path**: `POST /app/login`
- **鉴权要求**: 仅 AppID（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| username | string | 是 | body | 用户名，可以是用户的 username/email/phone |
| password | string | 是 | body | 密码 |
| lang | string | 否 | body | 语言版本 |

### 响应字段

| 参数 | 类型 | 描述 |
| :--- | :--- | :--- |
| uid | string | 用户唯一id |
| token | string | 用户token |
| expire_at | integer | token过期时间（时间戳） |

### 示例 JSON

```json
{
  "token": "f8324047f20144f6914e7be19304f943",
  "uid": "f082f4e235974cfeb6a1b40a6024f47e",
  "expire_at": 1504772734
}
```

## 获取APP Token

- **Method & Path**: `POST /app/request_token`
- **鉴权要求**: AppID + AppSecret签名

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-Application-Auth | string | 是 | header | MD5_32位加密(appid + appsecret) |

### 响应字段

| 参数 | 类型 | 描述 |
| :--- | :--- | :--- |
| uid | string | 用户唯一id |
| expired_at | integer | token过期时间（时间戳） |

### 示例 JSON

```json
{
  "token": "f8324047f20144f6914e7be19304f943",
  "expired_at": 1504772734
}
```

## 请求重置密码

- **Method & Path**: `POST /app/reset_password`
- **鉴权要求**: 仅 AppID（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| email | string | 否 | body | 注册邮箱 |
| phone | string | 否 | body | 注册手机号码 |
| new_pwd | string | 否 | body | 新密码 |
| code | string | 否 | body | 验证码 |

## 验证码的获取和校验

- **Method & Path**: `POST /app/sms_code`
- **鉴权要求**: AppID + AppToken

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-Application-Token | string | 是 | header | App token,通过获取APP Token接口取得 |
| phone | string | 是 | body | 手机号码 |
| code | string | 是 | body | 验证码 |

## 获取图片验证码

- **Method & Path**: `GET /app/verify/codes`
- **鉴权要求**: AppID + AppToken

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-Application-Token | string | 是 | header | App token,通过获取APP Token接口取得 |

### 响应字段

| 参数 | 类型 | 描述 |
| :--- | :--- | :--- |
| captcha_url | string | 图片验证码URL地址 |
| captcha_id | string | 图片验证码id |

### 示例 JSON

```json
{
  "captcha_url": "http://api.gizwits.com/captcha/image/22d9cdc8edb13fd19f770afbed45351831403b5d/",
  "captcha_id": "22d9cdc8edb13fd19f770afbed45351831403b5d"
}
```

## 校验图片验证码并发送验证码

- **Method & Path**: `POST /app/verify/codes`
- **鉴权要求**: AppID + AppToken

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-Application-Token | string | 是 | header | App token,通过获取APP Token接口取得 |
| captcha_id | string | 是 | body | 图片验证码id |
| captcha_code | string | 是 | body | 图片验证码的值 |
| phone | string | 是 | body | 手机号码 |

## 校验短信验证码

- **Method & Path**: `PUT /app/verify/codes`
- **鉴权要求**: AppID + AppToken

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-Application-Token | string | 是 | header | App token,通过获取APP Token接口取得 |
| phone | string | 是 | body | 手机号码 |
| sms_code | string | 是 | body | 验证码 |

## 查询消息列表

- **Method & Path**: `GET /app/messages?type=1&limit=20&skip=0`
- **鉴权要求**: AppID + UserToken（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-User-token | string | 是 | header | 用户token |
| type | integer | 是 | query | 消息类型，1：设备分享消息 |
| limit | integer | 否 | query | 返回的结果条数 |
| skip | integer | 否 | query | 表示跳过的条数，间接表示页数。 |

### 响应字段

| 参数 | 类型 | 描述 |
| :--- | :--- | :--- |
| total | integer | 消息总数 |
| limit | integer | 返回的结果条数 |
| skip | integer | 跳过的条数 |
| previous | string | 上一页的请求地址 |
| next | string | 下一页的请求地址 |
| id | string | 消息id编号 |
| created_at | string | 消息创建时间（UTC时间） |
| updated_at | string | 消息更新时间（UTC时间） |
| type | integer | 消息类型，1：设备分享消息 |
| status | integer | 消息状态，0 未读，1 已读，2 删除 |
| content | string | 信息内容 |

### 示例 JSON

```json
{
  "meta": {
    "total": 50,
    "limit": 1,
    "skip": 0,
    "previous": "/app/messages?skip=5&type=1&limit=1",
    "next": "/app/messages?skip=7&type=1&limit=1"
  },
  "objects": [
    {
        "status": 0,
        "created_at": "2017-09-11T11:41:23Z",
        "updated_at": "2017-09-11T11:41:23Z",
        "content": "您给 188****888 共享了设备 微信宠物屋!",
        "type": 1,
        "id": "59b676638c7d500018a9ed98"
     },
  ]
}
```

## 标记已读和删除消息

- **Method & Path**: `PUT /app/messages/{id}?status=1`
- **鉴权要求**: AppID + UserToken（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-User-token | string | 是 | header | 用户token |
| id | integer | 是 | path | 消息id编号 |
| status | integer | 是 | query | 消息状态：1：已读，2：删除 |
