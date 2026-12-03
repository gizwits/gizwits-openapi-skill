# 设备分享与权限转移

## 创建分享邀请

- **Method & Path**: `POST /app/sharing`
- **鉴权要求**: AppID + UserToken（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-User-token | string | 是 | header | 用户token |
| type | integer | 是 | body | 分享类型，0：普通分享，1：二维码分享 |
| did | string | 否 | body | 设备ID |
| uid | string | 否 | body | 普通分享类型，被分享的用户ID |
| username | string | 否 | body | 普通分享类型，被分享的用户名 |
| email | string | 否 | body | 普通分享类型，被分享的用户邮箱地址 |
| phone | string | 否 | body | 普通分享类型，被分享的用户手机号码 |
| duration | integer | 否 | body | 持续分享时间，guest 接受分享之后可使用设备的时长，单位：分钟。最小时长 1 分钟，最大时长 1440 分钟 |

### 响应字段

| 参数 | 类型 | 描述 |
| :--- | :--- | :--- |
| id | string | 分享记录id，针对普通分享才有 |
| qr_content | integer | 二维码图片内容，针对二维码分享才有 |

### 示例 JSON

```json
{
    "qr_content": "type=share&code=60a6cacabe4046f4aa25ac1f79d81a4f",
    "id": null
}
```

## 查询分享邀请

- **Method & Path**: `GET /app/sharing?sharing_type={sharing_type}`
- **鉴权要求**: AppID + UserToken（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-User-token | string | 是 | header | 用户token |
| sharing_type | integer | 是 | query | 分享类型，0：我分享的设备，1：分享给我的设备 |
| status | string | 否 | query | 分享状态，0：未接受分享，1：已接受分享，2：拒绝分享，3：取消分享 |
| did | string | 否 | query | 指定的设备did，只有owner用户可查询指定did的分享信息 |
| limit | integer | 否 | query | 返回的条数，默认20 |
| skip | integer | 否 | query | 跳过的条数，默认0 |

### 响应字段

| 参数 | 类型 | 描述 |
| :--- | :--- | :--- |
| total | integer | 总条数 |
| limit | integer | 返回的条数 |
| skip | integer | 跳过的条数 |
| previous | string | 上一页的请求地址 |
| next | string | 下一页的请求地址 |
| id | integer | 分享记录id |
| type | integer | 分享类型，0：普通分享，1：二维码分享 |
| uid | string | 用户ID |
| username | string | 用户名,中间4个字母*替代 |
| user_alias | string | 用户别名 |
| email | string | 用户邮箱地址,@前面4个字符*替代 |
| phone | string | 用户手机号码,中间4个数字*替代 |
| did | string | 设备id |
| product_name | string | 产品名称 |
| dev_alias | string | 设备别名 |
| status | integer | 当前分享状态 0：未接受分享，1：已接受分享，2：拒绝分享，3：取消分享 |
| created_at | string | 创建分享时间 （UTC时间） |
| updated_at | string | 分享状态更新时间 （UTC时间） |
| expired_at | string | 分享超时时间 （UTC时间） |

### 示例 JSON

```json
{
  "meta": {
    "previous": null,
    "skip": 0,
    "total": 1,
    "limit": 20,
    "next": null
  },
  "objects": [
    {
      "status": 0,
      "username": "G****s",
      "uid": "f082f4e235974cfeb6a1b2346024f47e",
      "did": "gKufzxZwYeyd3Skbsb6mza",
      "created_at": "2017-07-21T09:46:56Z",
      "updated_at": "2017-07-21T09:46:56Z",
      "email": "G****s@gizwits.com",
      "phone": null,
      "dev_alias": "设备别名",
      "id": 10411,
      "user_alias": "gizwits",
      "type": 0,
      "product_name": "微信宠物屋",
      "expired_at": "2017-07-22T09:46:56Z"
    }
  ]
}
```

## 取消/收回分享

- **Method & Path**: `DELETE /app/sharing/{id}`
- **鉴权要求**: AppID + UserToken（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-User-token | string | 是 | header | 用户token |
| id | integer | 是 | path | 分享记录id |

### 响应字段

| 参数 | 类型 | 描述 |
| :--- | :--- | :--- |
| id | integer | 分享记录id |

### 示例 JSON

```json
{
    "id": 10471
}
```

## 接受/拒绝分享

- **Method & Path**: `PUT /app/sharing/{id}`
- **鉴权要求**: AppID + UserToken（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-User-token | string | 是 | header | 用户token |
| id | integer | 是 | path | 分享记录id |
| status | integer | 是 | query | 接受/拒绝分享，1：接受分享，2：拒绝分享 |

### 响应字段

| 参数 | 类型 | 描述 |
| :--- | :--- | :--- |
| id | integer | 分享记录id |

### 示例 JSON

```json
{
    "id": 10471
}
```

## 获取二维码分享信息

- **Method & Path**: `GET /app/sharing/code/{code}`
- **鉴权要求**: AppID + UserToken（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-User-token | string | 是 | header | 用户token |
| code | integer | 是 | path | 二维码分享的qr_content |

### 响应字段

| 参数 | 类型 | 描述 |
| :--- | :--- | :--- |
| owner | string | 设备拥有者信息，手机号/邮箱/用户名/uid |
| product_name | string | 产品名称 |
| dev_alias | string | 设备别名 |
| expired_at | string | 分享超时时间（UTC时间） |

### 示例 JSON

```json
{
  "owner": "G****s",
  "product_name": "微信宠物屋",
  "dev_alias": "设备别名",
  "expired_at": "2017-08-21T12:22:58Z"
}
```

## 接受二维码分享邀请

- **Method & Path**: `POST /app/sharing/code/{code}`
- **鉴权要求**: AppID + UserToken（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-User-token | string | 是 | header | 用户token |
| code | integer | 是 | path | 二维码分享的qr_content |

## 修改用户备注信息

- **Method & Path**: `PUT /app/sharing/{id}/alias?user_alias={user_alias}`
- **鉴权要求**: AppID + UserToken（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-User-token | string | 是 | header | 用户token |
| id | integer | 是 | path | 分享记录id |
| user_alias | string | 是 | query |  |

## owner 权限转移

- **Method & Path**: `POST /app/sharing/{did}/transfer?uid={uid}`
- **鉴权要求**: AppID + UserToken（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-User-token | string | 是 | header | 用户token |
| did | string | 是 |  | 设备ID |
| uid | string | 是 | query | 需要成为owner用户的ID |
