# 设备分组与用户场景

## 查询用户所有的分组

- **Method & Path**: `GET /app/group`
- **鉴权要求**: AppID + UserToken（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-User-token | string | 是 | header | 用户token |

### 响应字段

| 参数 | 类型 | 描述 |
| :--- | :--- | :--- |
| created_at | string | 设备分组创建时间（UTC 时间） |
| updated_at | string | 设备分组更新时间（UTC 时间） |
| product_key | string | 产品 product_key，单PK的分组才会有值 |
| group_name | string | 设备分组名称 |
| verbose_name | string | 产品名称，单PK的分组才会有值 |
| id | string | 设备分组 id |

### 示例 JSON

```json
[
  {
    "created_at": "2017-09-22T09:57:44Z",
    "updated_at": "2017-09-22T09:57:44Z",
    "product_key": "4214b12d79694a259232431b6f2ef46a",
    "group_name": "分组名称1",
    "verbose_name": "微信宠物屋",
    "id": "59c4de98dc348f001a08feba"
  },
  {
    "created_at": "2017-09-22T09:58:18Z",
    "updated_at": "2017-09-22T09:58:18Z",
    "product_key": "",
    "group_name": "分组名称2",
    "verbose_name": "",
    "id": "59c4deba8c7d50001ba06df3"
  }
]
```

## 创建分组

- **Method & Path**: `POST /app/group`
- **鉴权要求**: AppID + UserToken（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-User-token | string | 是 | header | 用户token |
| product_key | string | 否 | body | 产品PK，对单个pk分组需要输入此参数 |
| group_name | string | 是 | body | 设备分组名称 |

### 响应字段

| 参数 | 类型 | 描述 |
| :--- | :--- | :--- |
| id | string | 设备分组 id |

### 示例 JSON

```json
{
  "id": "59c4deba8c7d50001ba06df3"
}
```

## 删除设备分组

- **Method & Path**: `DELETE /app/group/{id}`
- **鉴权要求**: AppID + UserToken（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-User-token | string | 是 | header | 用户token |
| id | string | 是 | path | 设备分组 id |

## 修改分组信息

- **Method & Path**: `PUT /app/group/{id}`
- **鉴权要求**: AppID + UserToken（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-User-token | string | 是 | header | 用户token |
| id | string | 是 | path | 设备分组 id |
| group_name | string | 是 | body | 设备分组名称 |

## 查询分组的设备信息

- **Method & Path**: `GET /app/group/{id}/devices`
- **鉴权要求**: AppID + UserToken（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-User-token | string | 是 | header | 用户token |
| id | string | 是 | path | 设备分组 ID |

### 响应字段

| 参数 | 类型 | 描述 |
| :--- | :--- | :--- |
| did | string | 该分组下的设备ID |
| type | string | 设备类型：普通设备：noramal；中控设备：center_control；中控子设备：sub_dev |
| verbose_name | string | 产品名称，单PK的分组才会有值 |
| dev_alias | string | 设备别名 |
| product_key | string | 产品 product_key，单PK的分组才会有值 |

### 示例 JSON

```json
[
  {
    "did": "WCWGkbS4Ttynzwx9brzpEa",
    "type": "normal",
    "verbose_name": "微信宠物屋",
    "dev_alias": "设备别名",
    "product_key": "4234bf2d79694a259232431b6f2ef46a"
  }
]
```

## 将设备列表添加到分组

- **Method & Path**: `POST /app/group/{id}/devices?show_detail={show_detail}`
- **鉴权要求**: AppID + UserToken（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-User-token | string | 是 | header | 用户token |
| id | string | 是 | path | 设备分组 ID |
| show_detail | integer | 否 | query | 返回错误信息，1：添加失败的did返回详细错误信息，0(默认值)：添加失败的did，不返回详细错误信息 |
| dids | Array | 是 | body | 需要添加到分组的设备ID数组 |

### 响应字段

| 参数 | 类型 | 描述 |
| :--- | :--- | :--- |
| failed | Array | 添加成功的设备ID 数组 |
| detail | Array | 添加失败原因，show_detail为1时候才会返回此信息 |
| success | Array | 添加失败的设备ID 数组 |
| did | string | 添加的失败的设备ID |
| error_message | string | 失败错误信息 |
| error_code | integer | 失败错误码 |
| detail_msg | string | 详细错误信息 |

### 示例 JSON

```json
{
  "failed": [
      "WCWGkbS4Ttynz123czpEa"
    ],
  "detail": [
      {
        "did": "WCWGkbS123cynzwxrzpEa",
        "error_message": "device not found!",
        "error_code": 9014,
        "detail_msg": null
      }
    ],
  "success": [
    "XD3GkbS21tynzwx9brzpEa"
  ]
}
```

## 将设备列表从分组移除

- **Method & Path**: `DELETE /app/group/{id}/devices`
- **鉴权要求**: AppID + UserToken（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-User-token | string | 是 | header | 用户token |
| id | string | 是 | path | 设备分组 ID |
| dids | Array | 是 | body | 需要移出分组的设备ID数组 |

### 响应字段

| 参数 | 类型 | 描述 |
| :--- | :--- | :--- |
| failed | Array | 添加成功的设备ID 数组 |
| success | Array | 添加失败的设备ID 数组 |
| did | string | 添加的失败的设备ID |

### 示例 JSON

```json
{
  "failed": [],
  "success": [
    "WCWGkb234tynzwx9brzpEa"
  ]
}
```

## 对设备分组内的设备统一控制

- **Method & Path**: `POST /app/group/{id}/control`
- **鉴权要求**: AppID + UserToken（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-User-token | string | 是 | header | 用户token |
| id | string | 是 | path | 设备分组 ID |
| raw | Array[integer] | 否 | body | 原始控制指令 |
| attrs | object | 否 | body |  |

### 响应字段

| 参数 | 类型 | 描述 |
| :--- | :--- | :--- |
| did | string | 分组下的设备ID |
| result | boolean | 是否控制成功，true：成功；false：失败 |

### 示例 JSON (1)

```json
{
  "raw": [97,98,99]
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

## 查询用户所有的场景

- **Method & Path**: `GET /app/scene`
- **鉴权要求**: AppID + UserToken（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-User-token | string | 是 | header | 用户token |

### 响应字段

| 参数 | 类型 | 描述 |
| :--- | :--- | :--- |
| id | string | 场景 id |
| scene_name | string | 场景名称 |
| created_at | string | 场景创建时间（UTC 时间） |
| updated_at | string | 场景更新时间（UTC 时间） |
| remark | string | 场景备注 |
| task_type | string | 场景任务类型：”delay”: 延时任务，”device”: 控制当个设备任务，”group”: 控制设备分组任务（仅可控制单 product_key 分组) |
| did | string | 针对单品控制任务，设备 did |
| product_key | string | 针对非延时任务，产品 product_key |
| group_name | string | 针对设备分组控制任务，设备分组名称 |
| raw | string | 针对非延时任务，原始控制指令，base64 编码 |
| attrs | object | 针对非延时任务，数据点控制命令，枚举型数据点传序号，扩展型数据点传 base64 编码字符串 |
| dev_remark | string | 针对设备控制任务，设备备注 |
| time | integer | 针对延时任务，延时时间，以秒为单位，最大值： 3600 秒 |
| group_id | string | 针对设备分组控制任务，设备分组 id |
| verbose_name | string | 针对非延时任务，产品名称 |
| dev_alias | string | 针对设备控制任务，设备别名 |

### 示例 JSON

```json
[
  {
    "remark": "备注",
    "tasks": [
      {
        "task_type": "device",
        "did": "WCWGkbS4Ttynzw123rzpEa",
        "product_key": "4214bf2d79321259232431b6f2ef46a",
        "group_name": "",
        "raw": "",
        "attrs": {
          "switch": true
        },
        "dev_remark": "",
        "time": 0,
        "group_id": "",
        "verbose_name": "微信宠物屋",
        "dev_alias": ""
      }
    ],
    "created_at": "2017-09-25T10:09:07Z",
    "updated_at": "2017-09-25T10:09:07Z",
    "scene_name": "场景名",
    "id": "59c8d5c3234d50001a21c872"
  }
]
```

## 创建场景

- **Method & Path**: `POST /app/scene`
- **鉴权要求**: AppID + UserToken（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-User-token | string | 是 | header | 用户token |
| scene_name | string | 是 | body | 场景名称 |
| remark | string | 否 | body | 场景备注 |
| task_type | string | 是 | body | 场景任务类型： “delay”: 延时任务，”device”: 控制当个设备任务，”group”: 控制设备分组任务（仅可控制单 product_key 分组) |
| time | integer | 否 | body | 针对延时任务，延时时间，以秒为单位，最大值： 3600 秒 |
| did | string | 否 | body | 针对单品控制任务，设备 did |
| group_id | string | 否 | body | 针对设备分组控制任务，设备分组 id |
| attrs | object | 否 | body | 针对非延时任务，数据点控制命令，枚举型数据点传序号，扩展型数据点传 base64 编码字符串 |
| raw | string | 否 | body | 针对非延时任务，原始控制指令，base64 编码 |

### 响应字段

| 参数 | 类型 | 描述 |
| :--- | :--- | :--- |
| id | string | 场景 id |

### 示例 JSON (1)

```json
{
  "raw": "AQID"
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

## 删除场景

- **Method & Path**: `DELETE /app/scene/{id}`
- **鉴权要求**: AppID + UserToken（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-User-token | string | 是 | header | 用户token |
| id | string | 是 | path | 场景ID |

## 修改场景信息

- **Method & Path**: `PUT /app/scene/{id}`
- **鉴权要求**: AppID + UserToken（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-User-token | string | 是 | header | 用户token |
| id | string | 是 | path | 场景ID |
| scene_name | string | 是 | body | 场景名称 |
| remark | string | 否 | body | 场景备注 |
| task_type | string | 是 | body | 场景任务类型： “delay”: 延时任务，”device”: 控制当个设备任务，”group”: 控制设备分组任务（仅可控制单 product_key 分组) |
| time | integer | 否 | body | 针对延时任务，延时时间，以秒为单位，最大值： 3600 秒 |
| did | string | 否 | body | 针对单品控制任务，设备 did |
| group_id | string | 否 | body | 针对设备分组控制任务，设备分组 id |
| attrs | object | 否 | body | 针对非延时任务，数据点控制命令，枚举型数据点传序号，扩展型数据点传 base64 编码字符串 |
| raw | string | 否 | body | 针对非延时任务，原始控制指令，base64 编码 |

## 查询场景任务执行状态

- **Method & Path**: `GET /app/scene/{id}/task`
- **鉴权要求**: AppID + UserToken（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-User-token | string | 是 | header | 用户token |
| id | string | 是 | path | 场景ID |

### 响应字段

| 参数 | 类型 | 描述 |
| :--- | :--- | :--- |
| status | integer | 场景任务执行状态,0：进行中;1：执行完成;2：执行失败;3：任务未在执行 |

### 示例 JSON

```json
{
  "status": 1
}
```

## 执行场景任务

- **Method & Path**: `POST /app/scene/{id}/task`
- **鉴权要求**: AppID + UserToken（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-User-token | string | 是 | header | 用户token |
| id | string | 是 | path | 场景ID |
