# 定时任务与通用定时任务

## 获取定时任务

- **Method & Path**: `GET /app/devices/{did}/scheduler?limit=20&skip=0`
- **鉴权要求**: AppID + UserToken（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-User-token | string | 是 | header | 用户token |
| did | string | 是 | path | 需要设置定时任务的设备id |
| limit | integer | 否 | query | 返回的结果条数 |
| skip | integer | 否 | query | 表示跳过的条数，间接表示页数。 |

### 响应字段

| 参数 | 类型 | 描述 |
| :--- | :--- | :--- |
| id | string | 定时任务id |
| created_at | string | 任务创建时间 UTC 时间 |
| product_key | string | 产品PK |
| did | string | 需要设置定时任务的设备id |
| raw | string | 原始控制指令 |
| attrs | object |  |
| date | string | 一次性定时任务的执行时间 |
| time | string | 定时任务执行的时间，精确到分钟，格式xx:xx，如：02:30 |
| repeat | string | 是否重复，”none”,”mon”, “tue”, “wed”, “thu”, “fri”, “sat”, “sun” |
| days | Array | 重复的日期列表，如[1, 15]表示每月1日和15日重复 |
| start_date | string | 定时任务执行的开始日期，该天0点开始，格式xxxx-xx-xx，如2016-09-01 |
| end_date | string | 定时任务执行的结束日期，该天24点结束，格式xxxx-xx-xx，如2016-10-01 |
| enabled | boolean | 是否启用，若不启用则时间到也不触发，默认启用 |
| remark | string | 任务备注 |

### 示例 JSON

```json
[
  {
    "remark": "备注",
    "repeat": "none",
    "end_date": "2017-09-26",
    "did": "LWHWrRAnzRbxtv9cyuNFSY",
    "created_at": "2017-09-26T06:36:47",
    "enabled": true,
    "days": [],
    "product_key": "b6777e0a343b422b8c474254e016b4dc",
    "id": "59c9f57f8c7d50001963992c",
    "raw": "",
    "attrs": {
      "bool": true
    },
    "time": "15:00",
    "date": "2017-09-26",
    "start_date": "2017-09-20"
  }
]
```

## 创建定时任务

- **Method & Path**: `POST /app/devices/{did}/scheduler`
- **鉴权要求**: AppID + UserToken（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-User-token | string | 是 | header | 用户token |
| did | string | 是 | path | 需要设置定时任务的设备id |
| raw | string | 否 | body | 原始控制指令 |
| attrs | object | 否 | body |  |
| date | string | 是 | body | 一次性定时任务的执行时间 |
| time | string | 是 | body | 定时任务执行的时间，精确到分钟，格式xx:xx，如：02:30 |
| repeat | string | 是 | body | 是否重复，”none”,”mon”, “tue”, “wed”, “thu”, “fri”, “sat”, “sun” |
| days | Array | 否 | body | 重复的日期列表，如[1, 15]表示每月1日和15日重复 |
| start_date | string | 否 | body | 定时任务执行的开始日期，该天0点开始，格式xxxx-xx-xx，如2016-09-01 |
| end_date | string | 否 | body | 定时任务执行的结束日期，该天24点结束，格式xxxx-xx-xx，如2016-10-01 |
| enabled | boolean | 否 | body | 是否启用，若不启用则时间到也不触发，默认启用 |
| remark | string | 否 | body | 任务备注 |

### 响应字段

| 参数 | 类型 | 描述 |
| :--- | :--- | :--- |
| id | string | 定时任务id |

### 示例 JSON (1)

```json
{
  "raw": 616263
}
```

### 示例 JSON (2)

```json
{
  "attrs": {
    "boolean":true,
    "binary": "1234567000"
  }
}
```

## 修改定时任务

- **Method & Path**: `PUT /app/devices/{did}/scheduler/{id}`
- **鉴权要求**: AppID + UserToken（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-User-token | string | 是 | header | 用户token |
| did | string | 是 | path | 需要设置定时任务的设备id |
| id | string | 是 | path | 需要修改的定时任务id |
| raw | string | 否 | body | 原始控制指令 |
| attrs | object | 否 | body |  |
| date | string | 是 | body | 一次性定时任务的执行时间 |
| time | string | 是 | body | 定时任务执行的时间，精确到分钟，格式xx:xx，如：02:30 |
| repeat | string | 是 | body | 是否重复，”none”,”mon”, “tue”, “wed”, “thu”, “fri”, “sat”, “sun” |
| days | Array | 否 | body | 重复的日期列表，如[1, 15]表示每月1日和15日重复 |
| start_date | string | 否 | body | 定时任务执行的开始日期，该天0点开始，格式xxxx-xx-xx，如2016-09-01 |
| end_date | string | 否 | body | 定时任务执行的结束日期，该天24点结束，格式xxxx-xx-xx，如2016-10-01 |
| enabled | boolean | 否 | body | 是否启用，若不启用则时间到也不触发，默认启用 |
| remark | string | 否 | body | 任务备注 |

### 响应字段

| 参数 | 类型 | 描述 |
| :--- | :--- | :--- |
| id | string | 定时任务id |

### 示例 JSON

```json
{
  "id": "59c9f57f8c7d50001963992c"
}
```

## 删除定时任务

- **Method & Path**: `DELETE /app/devices/{did}/scheduler/{id}`
- **鉴权要求**: AppID + UserToken（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-User-token | string | 是 | header | 用户token |
| id | string | 是 | path | 定时任务id |

## 获取定时任务

- **Method & Path**: `GET /app/common_scheduler?did={did}&group_id={group_id}&scene_id={scene_id}&limit={limit}&skip={skip}`
- **鉴权要求**: AppID + UserToken（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-User-token | string | 是 | header | 用户token |
| did | string | 否 | path | 需要设置定时任务的设备id |
| group_id | string | 否 | path | 分组id |
| scene_id | string | 否 | path | 场景id |
| limit | integer | 否 | query | 返回的结果条数 |
| skip | integer | 否 | query | 表示跳过的条数，间接表示页数。 |

### 响应字段

| 参数 | 类型 | 描述 |
| :--- | :--- | :--- |
| id | string | 定时任务id |
| created_at | string | 任务创建时间 UTC 时间 |
| product_key | string | 产品PK |
| scene_id | string |  |
| group_id | string |  |
| did | string | 需要设置定时任务的设备id |
| raw | string | 原始控制指令 |
| attrs | object |  |
| date | string | 一次性定时任务的执行时间 |
| time | string | 定时任务执行的时间，精确到分钟，格式xx:xx，如：02:30 |
| repeat | string | 是否重复，”none”,”mon”, “tue”, “wed”, “thu”, “fri”, “sat”, “sun” |
| days | Array | 重复的日期列表，如[1, 15]表示每月1日和15日重复 |
| start_date | string | 定时任务执行的开始日期，该天0点开始，格式xxxx-xx-xx，如2016-09-01 |
| end_date | string | 定时任务执行的结束日期，该天24点结束，格式xxxx-xx-xx，如2016-10-01 |
| enabled | boolean | 是否启用，若不启用则时间到也不触发，默认启用 |
| remark | string | 任务备注 |

### 示例 JSON

```json
[
  {
    "remark": "备注",
    "repeat": "none",
    "end_date": "2017-09-26",
    "did": "LWHWrRAnzRbxtv9cyuNFSY",
    "created_at": "2017-09-26T06:36:47",
    "enabled": true,
    "days": [],
    "product_key": "b6777e0a343b422b8c474254e016b4dc",
    "id": "59c9f57f8c7d50001963992c",
    "raw": "",
    "attrs": {
      "bool": true
    },
    "time": "15:00",
    "date": "2017-09-26",
    "scene_id": "",
    "group_id": "",
    "start_date": "2017-09-20"
  }
]
```

## 创建定时任务

- **Method & Path**: `POST /app/common_scheduler`
- **鉴权要求**: AppID + UserToken（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-User-token | string | 是 | header | 用户token |
| did | string | 否 | body | 需要设置定时任务的设备id |
| group_id | string | 否 | body | 需要设置定时任务的设备分组id |
| scene_id | string | 否 | body | 需要设置定时任务的场景id |
| raw | string | 否 | body | 原始控制指令 |
| attrs | object | 否 | body |  |
| date | string | 是 | body | 一次性定时任务的执行时间 |
| time | string | 是 | body | 定时任务执行的时间，精确到分钟，格式xx:xx，如：02:30 |
| repeat | string | 是 | body | 是否重复，”none”,”mon”, “tue”, “wed”, “thu”, “fri”, “sat”, “sun” |
| days | Array | 否 | body | 重复的日期列表，如[1, 15]表示每月1日和15日重复 |
| start_date | string | 否 | body | 定时任务执行的开始日期，该天0点开始，格式xxxx-xx-xx，如2016-09-01 |
| end_date | string | 否 | body | 定时任务执行的结束日期，该天24点结束，格式xxxx-xx-xx，如2016-10-01 |
| enabled | boolean | 否 | body | 是否启用，若不启用则时间到也不触发，默认启用 |
| remark | string | 否 | body | 任务备注 |

### 响应字段

| 参数 | 类型 | 描述 |
| :--- | :--- | :--- |
| id | string | 通用定时任务id |

### 示例 JSON (1)

```json
{
  "raw": 616263
}
```

### 示例 JSON (2)

```json
{
  "attrs": {
    "boolean":true,
    "binary": "1234567000"
  }
}
```

## 修改定时任务

- **Method & Path**: `PUT /app/common_scheduler/{id}`
- **鉴权要求**: AppID + UserToken（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-User-token | string | 是 | header | 用户token |
| id | string | 是 | path | 通用定时任务id |
| did | string | 否 | body | 需要设置定时任务的设备id |
| group_id | string | 否 | body | 需要设置定时任务的设备分组id |
| scene_id | string | 否 | body | 需要设置定时任务的场景id |
| raw | string | 否 | body | 原始控制指令 |
| attrs | object | 否 | body |  |
| date | string | 是 | body | 一次性定时任务的执行时间 |
| time | string | 是 | body | 定时任务执行的时间，精确到分钟，格式xx:xx，如：02:30 |
| repeat | string | 是 | body | 是否重复，”none”,”mon”, “tue”, “wed”, “thu”, “fri”, “sat”, “sun” |
| days | Array | 否 | body | 重复的日期列表，如[1, 15]表示每月1日和15日重复 |
| start_date | string | 否 | body | 定时任务执行的开始日期，该天0点开始，格式xxxx-xx-xx，如2016-09-01 |
| end_date | string | 否 | body | 定时任务执行的结束日期，该天24点结束，格式xxxx-xx-xx，如2016-10-01 |
| enabled | boolean | 否 | body | 是否启用，若不启用则时间到也不触发，默认启用 |
| remark | string | 否 | body | 任务备注 |

### 响应字段

| 参数 | 类型 | 描述 |
| :--- | :--- | :--- |
| id | string | 通用定时任务id |

### 示例 JSON

```json
{
  "id": "59c9f57f8c7d50001963992c"
}
```

## 删除定时任务

- **Method & Path**: `DELETE /app/common_scheduler/{id}`
- **鉴权要求**: AppID + UserToken（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-User-token | string | 是 | header | 用户token |
| did | string | 是 | path | 需要设置定时任务的设备id |
| id | string | 是 | path | 通用定时任务id |
