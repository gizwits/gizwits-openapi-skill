# 绑定管理、设备监控与聚合数据

> **控制设备最佳实践**：先用 `devices` 拿 `did` 和 `product_key` → 用 `datapoints <product_key>` 查官方数据点定义（字段名、类型、范围、只读属性）→ 用 `device-status <did>` 查当前值 → 向用户确认后执行 `control`。

## 通过 MAC 地址绑定设备

- **Method & Path**: `POST /app/bind_mac`
- **鉴权要求**: AppID + UserToken + ProductSecret签名

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-User-token | string | 是 | header | 用户token |
| X-Gizwits-Timestamp | string | 是 | header | 请求时间戳，与服务器相差不能超过 5 分钟 |
| X-Gizwits-Signature | string | 是 | header | 签名，计算方法为 lower(md5(product_secret + X-Gizwits-Timestamp )) |
| product_key | string | 是 | body | 产品product_key |
| mac | string | 是 | body | 设备mac地址 |
| remark | string | 否 | body | 备注 |
| dev_alias | string | 否 | body | 设备别名 |
| set_owner | integer | 否 | body | 是否设置成 owner，只对开启了设备分享功能的产品有效；0（默认值）：不设置成owner，1：设置成owner |

### 响应字段

| 参数 | 类型 | 描述 |
| :--- | :--- | :--- |
| product_key | string | 产品product_key |
| did | string | 设备id |
| mac | string | 设备mac地址 |
| is_online | boolean | 是否在线 |
| passcode | string | 设备 passcode |
| host | string | 连接服务器的域名 |
| port | integer | M2M 的 mqtt 端口号 |
| port_s | integer | M2M 的 mqtt SSL 端口号 |
| ws_port | integer | websocket 端口号 |
| wss_port | integer | websocket SSL 端口号 |
| remark | string | 设备备注 |
| is_disabled | boolean | 是否注销 |
| type | string | 设备类型，单品设备:normal,中控设备:center_control,中控子设备:sub_dev |
| dev_alias | string | 设备别名 |
| dev_label | Array[string] | 设备标签列表，目前用于语音 API 批量设备控制 |
| role | string | 绑定角色， 特殊用户:special,拥有者:owner,访客:guest,普通用户:normal |

### 示例 JSON

```json
{
    "product_key": "4214bf2d79694a259232431b6f2ef46b",
    "did": "gKufzxZwYeyd3Skbsb6mza",
    "mac": "accf2350d446",
    "is_online": false,
    "passcode": "JHHOOIWJBA",
    "host": "m2m.gizwits.com",
    "port": 1883,
    "port_s": 8883,
    "ws_port": 8080,
    "wss_port": 8880,
    "remark": "备注信息",
    "is_disabled": false,
    "type": "normal",
    "dev_alias": "设备别名",
    "dev_label": [],
    "role": "special"

}
```

## 解绑设备

- **Method & Path**: `DELETE /app/bindings`
- **鉴权要求**: AppID + UserToken（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-User-token | string | 是 | header | 用户token |
| devices | Array | 是 | body | 需要解绑的设备数组 |
| did | string | 是 | body | 设备ID |

### 响应字段

| 参数 | 类型 | 描述 |
| :--- | :--- | :--- |
| success | Array[string] | 解绑成功的设备 |
| failed | Array[string] | 解绑失败的设备 |

### 示例 JSON

```json
{
    "failed": [],
    "success": [
        "xAAcCYawLFD9JfMysqYf7d",
        "WCWGkbS4Ttynzwx9brzpEa"
    ]
}
```

## 获取绑定列表

- **Method & Path**: `GET /app/bindings`
- **鉴权要求**: AppID + UserToken（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-User-token | string | 是 | header | 用户token |
| limit | integer | 否 | query | 返回的结果条数 |
| skip | integer | 否 | query | 表示跳过的条数，间接表示页数 |
| show_disabled | integer | 否 | query | 是否显示已注销的设备，1:显示，0:不显示 |
| show_proto_ver | integer | 否 | query | 是否显示设备通信协议版本，1:显示，0:不显示 |

### 响应字段

| 参数 | 类型 | 描述 |
| :--- | :--- | :--- |
| devices | Array | 绑定的设备组 |
| product_key | string | 产品product_key |
| did | string | 设备id |
| mac | string | 设备mac地址 |
| is_online | boolean | 是否在线 |
| passcode | string | 设备 passcode |
| host | string | 连接服务器的域名 |
| port | integer | M2M 的 mqtt 端口号 |
| port_s | integer | M2M 的 mqtt SSL 端口号 |
| ws_port | integer | websocket 端口号 |
| wss_port | integer | websocket SSL 端口号 |
| remark | string | 设备备注 |
| is_disabled | boolean | 是否注销 |
| type | string | 设备类型，单品设备:normal,中控设备:center_control,中控子设备:sub_dev |
| dev_alias | string | 设备别名 |
| dev_label | Array[string] | 设备标签列表，目前用于语音 API 批量设备控制 |
| proto_ver | string | 协议版本号，’01’, ‘01_01’, ‘03’, ‘04’ |
| wifi_soft_version | string | wifi版本号 |
| is_sandbox | boolean | 是否连接sandbox环境 |
| role | string | 绑定角色， 首绑用户:special,拥有者:owner,访客:guest,普通用户:normal |

### 示例 JSON

```json
{
    "devices": [
      {
          "product_key": "55af63815cc34788aeeb9451a2454412",
          "did": "7r7u8XPkCRLGVYTYrtjoCB",
          "mac": "virtual:site",
          "is_online": false,
          "passcode": "123456",
          "host": "sandbox.gizwits.com",
          "port": 1883,
          "port_s": 8883,
          "ws_port": 8080,
          "wss_port": 8880,
          "remark": "备注信息",
          "is_disabled": false,
          "type": "normal",
          "dev_alias": "设备别名",
          "dev_label": [],
          "proto_ver": "04",
          "wifi_soft_version": null,
          "is_sandbox": true,
          "role": "special"
      },
      {
          "product_key": "4214bf2d79694a259232431b6f22f46b",
          "did": "gKufzxZwYeyd3Skbsb6mza",
          "mac": "accf2350d447",
          "is_online": false,
          "passcode": "JHHOOIWJBA",
          "host": "m2m.gizwits.com",
          "port": 1883,
          "port_s": 8883,
          "ws_port": 8080,
          "wss_port": 8880,
          "remark": "备注信息",
          "is_disabled": false,
          "type": "normal",
          "dev_alias": "设备别名",
          "dev_label": [],
          "proto_ver": "04",
          "wifi_soft_
... (truncated)
```

## 通过二维码绑定设备

- **Method & Path**: `POST /app/bind_latest`
- **鉴权要求**: AppID + UserToken（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-User-token | string | 是 | header | 用户token |
| qr_content | string | 是 | body | 通过扫描二维码得出的字符串 |
| set_owner | integer | 否 | body | 是否设置成 owner，只对开启了设备分享功能的产品有效；0（默认值）：不设置成owner，1：设置成owner |

## 修改绑定信息

- **Method & Path**: `PUT /app/bindings/{did}`
- **鉴权要求**: AppID + UserToken（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-User-token | string | 是 | header | 用户token |
| did | integer | 是 | path | 设备ID |
| remark | string | 否 | body | 设备备注 |
| dev_alias | string | 否 | body | 设备别名 |
| dev_label | Array[string] | 否 | body | 设备标签列表，目前用于语音 API 批量设备控制 |

### 响应字段

| 参数 | 类型 | 描述 |
| :--- | :--- | :--- |
| remark | string | 设备备注 |
| dev_label | Array[string] | 设备标签列表，目前用于语音 API 批量设备控制 |
| dev_alias | string | 设备别名 |

### 示例 JSON

```json
{
    "remark": "备注",
    "dev_label": [
        "标签1",
        "标签2"
    ],
    "dev_alias": "设备别名"
}
```

## 查询设备绑定的Guest用户

- **Method & Path**: `GET /app/{did}/bindings`
- **鉴权要求**: AppID + UserToken（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-User-token | string | 是 | header | 用户token |
| did | string | 是 | path | 设备ID |

### 响应字段

| 参数 | 类型 | 描述 |
| :--- | :--- | :--- |
| username | string | 账号username,中间4个字母*替代 |
| phone | string | 账号phone,中间4个数字*替代 |
| created_at | string | Guest 用户接受分享的时间（UTC时间） |
| uid | string | Guest用户的UID |
| email | string | 账号email,@前面4个字符*替代 |

### 示例 JSON

```json
[
    {
        "username": "2****2",
        "phone": null,
        "created_at": "2017-09-19T07:12:32Z",
        "uid": "c0a85d0773e24f15a6853f3148c82313",
        "email": null
    }
]
```

## 解绑 Guest 用户

- **Method & Path**: `DELETE /app/{did}/bindings`
- **鉴权要求**: AppID + UserToken（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-User-token | string | 是 | header | 用户token |
| did | string | 是 | path | 设备ID |
| uid | string | 否 | query | guest 的 uid，不能是自己 |

## 获取设备最新状态

- **Method & Path**: `GET /app/devdata/{did}/latest`
- **鉴权要求**: 仅 AppID（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| did | string | 是 | path | 设备ID |

### 响应字段

| 参数 | 类型 | 描述 |
| :--- | :--- | :--- |
| did | string | 设备ID |
| updated_at | string | 最后更新时间 |
| attr | object | 数据点及其值 |

### 示例 JSON

```json
{
  "did": "WCWGkbS42tynzwx9brzpEa",
  "updated_at": 1505809000,
  "attr": {
    "alert_full": 0,
    "alert_shutdown": 0,
    "mode": "制冷",
    "fan_swing": 0,
    "switch": 0,
    "fan_speed": "低风",
    "fault_roomtemp": 0,
    "room_temp": -10,
    "set_temp": 16,
    "off_timing": 0,
    "on_timing": 0
  }
}
```

## 获取产品数据点定义

- **Method & Path**: `GET /app/datapoint?product_key={product_key}`
- **鉴权要求**: 仅 AppID（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| product_key | string | 是 | path | 产品product_key |

### 响应字段

| 参数 | 类型 | 描述 |
| :--- | :--- | :--- |
| name | string | 产品名称 |
| entities | Array | [EntityItem] |
| protocolType | string | 固定值：standard |
| product_key | string | 产品product_key |
| packetVersion | string | 固定值：4 |
| ui | inline_model_7 | 手机客户端 UI 定义 |
| EntityItem | —————— | —————— |
| id | integer | 固定值：0 |
| name | string | 固定值：entity0 |
| display_name | string | 固定值：机智云开发套件 |
| attrs | Array | [AttrItem] |
| inline_model_7 | —————— | —————— |
| object | inline_model_1 |  |
| sections | Array | UI 片段列表:[SectionItem] |
| AttrItem | —————— | —————— |
| id | integer | 数据点顺序 |
| name | string | 数据点标示名 |
| display_name | string | 数据点显示名 |
| desc | string | 固定值：….. |
| type | string | 读写类型，W: 读写,R: 只读,N: 报警,E: 故障 |
| data_type | string | 数据类型，bool：布尔;’uint8’,’uint16’,’uint32’：数值型;enum：枚举;binary:扩展型] |
| uint_spec | inline_model_4 | 当 data_type 为 uint8/uint16/uint32 时，有该字段 |
| enum | Array | 当 data_type 为 enum 时，有该字段 |
| position | inline_model_5 | 字节与比特位描述 |
| inline_model_1 | —————— | —————— |
| version | integer | 固定值：4 |
| showEditButton | boolean | 固定值：false |
| SectionItem | —————— | —————— |
| elements | Array | [ElementItem] |
| inline_model_4 | —————— | —————— |
| min | integer | 最少值 |
| max | integer | 最大值 |
| ratio | number | 分辨率k |
| addition | integer | 增量 |
| inline_model_5 | —————— | —————— |
| bit_offset | integer | 位索引，如果为变长协议，固定为 0 |
| len | integer | 长度 |
| unit | string | 单位，’bit’, ‘byte’ |
| byte_offset | integer | 字节索引，如果为变长协议，固定为 0 |
| ElementItem | —————— | —————— |
| title | string | 数据点显示名 |
| key | string | entity0.{数据点标示名} |
| type | string | ‘QBooleanElement’, ‘QFloatElement’, ‘QRadioElement’, ‘QMultilineElement’, ‘QLabelElement’ |
| keyboardType | string | 键盘类型，固定值，”NumbersAndPunctuation” |
| maxLength | integer | type 为 QMultilineElement 才有该字段，最大长度，为数据点定义长度的 2 倍 |
| items | Array | type 为 QRadioElement 才有该字段，枚举值列表 |
| boolValue | boolean | type 为 QBooleanElement 才有该字段，固定值：false |
| bind | string | type 为 QFloatElement 才有该字段，固定值：floatValue:float |
| maximumValue | number | type 为 QFloatElement 才有该字段，最大值 |
| minimumValue | number | type 为 QFloatElement 才有该字段，最少值 |
| value | integer | type 为 QFloatElement 才有该字段，固定值：0 |
| object | inline_model_6 |  |
| inline_model_6 | —————— | —————— |
| action | string | 固定值:entity0 |
| bind | Array[string] | 固定值:entity0.{数据点标示名} |
| perm | string | 读写类型：W: 读写,R: 只读,N: 报警,E: 故障 |
| unit_spec | inline_model_2 | type 为 QFloatElement 才有该字段 |
| inline_model_2 | —————— | —————— |
| max | integer | 最大值 |
| step | integer | 步进 |
| min | integer | 最小值 |

### 示例 JSON

```json
{
  "name": "宠物屋",
  "entities": [
    {
      "id": 0,
      "display_name": "机智云开发套件",
      "attrs": [
        {
          "display_name": "开启/关闭红色灯",
          "name": "LED_OnOff",
          "data_type": "bool",
          "position": {
            "bit_offset": 0,
            "len": 1,
            "unit": "bit",
            "byte_offset": 0
          },
          "type": "status_writable",
          "id": 0,
          "desc": "....."
        }
      ],
      "name": "entity0"
    }
  ],
  "protocolType": "standard",
  "product_key": "268162799f764b999f834b5a02eb894d",
  "packetVersion": "0x00000004",
  "ui": {
    "object": {
      "version": 4,
      "showEditButton": false
    },
    "sections": [
      {
        "elements": [
          {
            "boolValue": false,
            "object": {
              "action": "entity0",
              "bind": [
                "entity0.LED_OnOff"
              ],
              "perm": "W"
            },
            "type": "QBooleanElement",
            "key": "entity0.LED_OnOff",
            "title": "开启/关闭红色灯"
          }
        ]
      }
    ]
  }
}
```

## 获取设备详情

- **Method & Path**: `GET /app/devices/{did}`
- **鉴权要求**: AppID + UserToken（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-User-token | string | 是 | header | 用户token |
| did | string | 是 | path | 设备ID |

### 响应字段

| 参数 | 类型 | 描述 |
| :--- | :--- | :--- |
| product_key | string | 产品product_key |
| did | string | 设备id |
| mac | string | 设备mac地址 |
| is_online | boolean | 是否在线 |
| passcode | string | 设备 passcode |
| host | string | 连接服务器的域名 |
| port | integer | M2M 的 mqtt 端口号 |
| port_s | integer | M2M 的 mqtt SSL 端口号 |
| ws_port | integer | websocket 端口号 |
| wss_port | integer | websocket SSL 端口号 |
| remark | string | 设备备注 |
| is_disabled | boolean | 是否注销 |
| type | string | 设备类型，单品设备:normal,中控设备:center_control,中控子设备:sub_dev |
| dev_alias | string | 设备别名 |
| dev_label | Array[string] | 设备标签列表，目前用于语音 API 批量设备控制 |
| role | string | 绑定角色， 首绑用户:special,拥有者:owner,访客:guest,普通用户:normal |

### 示例 JSON

```json
{
  "remark": "",
  "ws_port": 8080,
  "did": "gKufzxZwYeyd3Skbsb6mzz",
  "port_s": 8883,
  "is_disabled": false,
  "host": "m2m.gizwits.com",
  "product_key": "4214bf2d79694a259232431b6f2ef46a",
  "port": 1883,
  "mac": "accf2350d446",
  "role": "guest",
  "is_online": false,
  "passcode": "JHHOOIWJBY",
  "wss_port": 8880
}
```

## 获取设备的通信日志和上下线记录

- **Method & Path**: `GET /app/devices/{did}/raw_data?type={type}&start_time={start_time}&end_time={end_time}`
- **鉴权要求**: AppID + UserToken（扫码即用）
- **说明**: 备注： 此接口只在产品未发布的情况下使用，产品发布后如要使用，请联系机智云工作人员。

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-User-token | string | 是 | header | 用户token |
| did | string | 是 | path | 设备ID |
| type | string | 是 | query | 类型，cmd:通信日志；online：上下线记录 |
| start_time | integer | 是 | query | 开始时间戳，单位秒 |
| end_time | integer | 是 | query | 结束时间戳，单位秒 |
| limit | integer | 否 | query | 返回的结果条数，默认为20条记录，最大可填100条 |

### 响应字段

| 参数 | 类型 | 描述 |
| :--- | :--- | :--- |
| limit | integer | 返回的条数 |
| end_time | integer | 结束时间戳 |
| did | string | 设备ID |
| start_time | integer | 开始时间戳 |
| total | integer | 查询结果的条数 |
| type | string | meta的type。查询类型，cmd:通信日志；online：上下线记录 |
| type | string | objects的type。 类型：app2dev：app 到设备的通信；dev2app：设备到 app 的通信；dev_online：上线；dev_re_online：完成离线流程前再次登陆；dev_offline：离线 |
| ip | string | 上报数据端的IP地址 |
| payload_bin | string | 通讯数据 |
| timestamp | integer | 上报数据的时间 |
| source | string | app2dev时，才有此字段触发端的类型，d3：有D3规则引擎触发；client：客户端上报数据 |
| uid | string | app2dev时，才有此字段。用户的User ID |
| appid | string | app2dev时，才有此字段。APP ID |

### 示例 JSON

```json
{
  "meta": {
    "sort": "desc",
    "limit": 20,
    "end_time": 1505871861,
    "did": "WCWGkbS4Ttynzwx9brzpEa",
    "skip": 0,
    "start_time": 1505750399,
    "total": 17,
    "type": "cmd"
  },
  "objects": [
    {
      "ip": "10.104.222.219",
      "payload_bin": "000000030b0000910400000010000000",
      "type": "dev2app",
      "timestamp": 1505871342.875
    },
    {
      "ip": "127.0.0.1",
      "payload_bin": "0000000309000090010200000010",
      "type": "app2dev",
      "timestamp": 1505871743.564,
      "source": "d3"
    },
    {
      "uid": "c0a85d0773e24f15a6853f3148c80a33",
      "timestamp": 1505871743.2,
      "ip": "183.233.131.216",
      "payload_bin": "000000030400009002",
      "source": "client",
      "appid": "17f5eabb5782434da65fffdc87e605bf",
      "type": "app2dev"
    }
  ]
}
```

## 远程控制设备

- **Method & Path**: `POST /app/control/{did}`
- **鉴权要求**: AppID + UserToken（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-User-token | string | 是 | header | 用户token |
| did | string | 是 | path | 设备ID |
| raw | Array[integer] | 否 | body | 原始控制指令 |
| attrs | object | 否 | body |  |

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
    "binary": "1234567000"
  }
}
```

## 获取设备聚合数据

- **Method & Path**: `PUT /app/devdata/{did}/agg_data`
- **鉴权要求**: AppID + UserToken（扫码即用）
- **说明**: 备注： 1.此接口需要申请开通后才可成功调用，若需要开通，请联系机智云工作人员。 2.此接口只在产品未发布的情况下使用，产品发布后如要使用，请联系机智云工作人员。 该接口可以对设备上报的数值型数据点数据进行聚合，可以按小时/天/周/月对数据点数据进行求和/平均值/最大值/最小值进行聚合。

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-User-token | string | 是 | header | 用户token |
| did | string | 是 | path | 设备ID |
| start_ts | integer | 是 | query | 开始时间，单位为毫秒 |
| end_ts | integer | 是 | query | 结束时间，单位为毫秒 |
| attrs | string | 是 | query | 数字类型数据点名称，多个数据点用逗号分隔 |
| aggregator | string | 是 | query | 统计方式，sum：合计；avg：平均值；max：最大值；min：最少值 |
| unit | string | 是 | query | 汇总方式,hours：小时；day：天；weeks：周；months：月 |

### 响应字段

| 参数 | 类型 | 描述 |
| :--- | :--- | :--- |
| aggregator | string | 统计方式，sum：合计；avg：平均值；max：最大值；min：最少值 |
| end_ts | integer | 开始时间，单位为毫秒 |
| start_ts | integer | 结束时间，单位为毫秒 |
| attrs | string | 查询的数据点 |
| unit | string | sum：合计；avg：平均值；max：最大值；min：最少值 |
| datatime | string |  |
| uid | string | 用户id |
| product_key | string | 产品PK |
| attrs | object | 数据点聚合结果 |

### 示例 JSON

```json
{
  "query": {
    "aggregator": "sum",
    "end_ts": 1505318400100,
    "start_ts": 1505318400000,
    "attrs": "set_temp, alert_shutdown, room_temp",
    "unit": "HOURS"
  },
  "data": [
    {
      "datatime":"",
      "uid":"c0a85d0773e24f15a6853f3148c80a33",
      "product_key":"42121342d79694a259232431b6f2ef46a",
      "attrs":{
        "set_temp":"12",
        "alert_shutdown":"12",
        "room_temp":"12"
      }
    }
  ]
}
```
