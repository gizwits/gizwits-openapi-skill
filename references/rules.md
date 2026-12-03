# 设备联动规则

## 查询规则可用变量

- **Method & Path**: `GET /app/rules/params?product_key={product_key}`
- **鉴权要求**: AppID + UserToken（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-User-token | string | 是 | header | 用户token |
| product_key | string | 是 | query | 多个pk用“,”隔开，参数为空时默认选中与appid绑定的所有pk，填入与appid无绑定的pk时该pk无效 |

### 响应字段

| 参数 | 类型 | 描述 |
| :--- | :--- | :--- |
| display_name | string | 数据点显示名称 |
| enum | Array | 枚举值 |
| type | string | 数据类型，数值型:int；布尔型:bool；枚举型:enum;扩展型：binary |
| name | string | 数据点名称 |

### 示例 JSON

```json
{
  "4214b435f9694a259232431b6f2ef46a": [
    {
      "display_name": "开关",
      "enum": [],
      "type": "bool",
      "name": "switch"
    },
    {
      "display_name": "倒计时开机",
      "enum": [],
      "type": "int",
      "name": "on_timing"
    },
    {
      "display_name": "倒计时关机",
      "enum": [],
      "type": "int",
      "name": "off_timing"
    }
  ]
}
```

## 查询联动规则列表

- **Method & Path**: `GET /app/rules?limit=20&skip=0`
- **鉴权要求**: AppID + UserToken（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-User-token | string | 是 | header | 用户token |
| limit | integer | 否 | query | 返回的结果条数 |
| skip | integer | 否 | query | 表示跳过的条数，间接表示页数 |

### 响应字段

| 参数 | 类型 | 描述 |
| :--- | :--- | :--- |
| remark | string | 联动规则备注 |
| name | string | 联动规则名称 |
| did | string | 设备ID |
| interval | integer | 最小触发间隔(单位:秒) |
| product_key | string | 产品PK |
| rule_id | integer | 联动规则ID |
| event | string | 触发方式 |
| event_attr | object | 当触发方式为alert(报警)/fault(故障)，[RulesEventAttr] |
| input | Array | 规则中需要用到的设备数据 [RulesInput] |
| condition | Array | 条件判断 [RulesCondition] |
| output | Array | 触发动作 [RulesOutput] |
| RulesEventAttr | —————— | —————— |
| attr_name | string | 发生这个报警/故障的数据点 |
| value | string | 报警/故障的发生/取消, 1表示发生, 0表示取消 |
| RulesOutput | —————— | —————— |
| did | string | 被控制的设备id |
| type | string | 触发类型，devctrl:控制设备；delay：延时 |
| attrs | object | 数据点方式控制设备 |
| raw | Array | 原始控制指令 |
| delay | integer | 延时时长, 单位:秒 |
| RulesInput | —————— | —————— |
| did | string | 规则数据的来源的设备id |
| prefix | string | 用于在条件及输出中引用这个设备的数据点值的前缀 |
| product_key | string | 规则数据的来源的设备对应的产品PK |
| RulesCondition | —————— | —————— |
| opt | string | 比较运算符, 可选值有: >, >=, <, <=, ==, != (注:只有数值类型才能比较大小) |
| right | string | 右比较参数 |
| left | string | 左比较参数 |

### 示例 JSON

```json
{
    "rules": [
        {
            "remark": "",
            "name": "打开开关，三灯100值",
            "did": "WCWGkbS4Ttynzwx9brzpEa",
            "interval": 0,
            "product_key": "4214bf2d123194a259232431b6f2ef46a",
            "event": "data",
            "output": [
                [
                    {
                        "did": "WCWGk43ftynzwx9brzpEa",
                        "type": "devctrl",
                        "attrs": {
                            "LED_R": 100,
                            "LED_G": 100,
                            "LED_B": 100
                        }
                    }
                ],
                [
                    {
                        "did": "WCWGk43ftynzwx9brzpEa",
                        "type": "devctrl",
                        "attrs": {
                            "fan_swing": 1
                        }
                    }
                ]
            ],
            "input": [
                {
                    "did": "WCWGk43ftynzwx9brzpEa",
                    "prefix": "device1",
                    "product_key": "4214bf2d123194a259232431b6f2ef46a"
                },
                {
                 
... (truncated)
```

## 创建联动规则

- **Method & Path**: `POST /app/rules`
- **鉴权要求**: AppID + UserToken（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-User-token | string | 是 | header | 用户token |
| remark | string | 否 | body | 联动规则备注 |
| name | string | 是 | body | 联动规则名称 |
| did | string | 是 | body | 设备ID |
| interval | integer | 否 | body | 最小触发间隔(单位:秒) |
| product_key | string | 是 | body | 产品PK |
| event | string | 是 | body | 触发方式 |
| event_attr | object | 否 | body | 当触发方式为alert(报警)/fault(故障)，[RulesEventAttr] |
| input | Array | 是 | body | 规则中需要用到的设备数据 [RulesInput] |
| condition | Array | 是 | body | 条件判断 [RulesCondition] |
| output | Array | 是 | body | 触发动作 [RulesOutput] |
| RulesEventAttr | —————— | 否 | body | —————— |
| attr_name | string | 否 | body | 发生这个报警/故障的数据点 |
| value | string | 否 | body | 报警/故障的发生/取消, 1表示发生, 0表示取消 |
| RulesOutput | —————— | 是 | body | —————— |
| did | string | 是 | body | 被控制的设备id |
| type | string | 是 | body | 触发类型，devctrl:控制设备；delay：延时 |
| attrs | object | 否 | body | 数据点方式控制设备 |
| raw | Array | 否 | body | 原始控制指令 |
| delay | integer | 否 | body | 延时时长, 单位:秒 |
| RulesInput | —————— | 是 | body | —————— |
| did | string | 是 | body | 规则数据的来源的设备id |
| prefix | string | 是 | body | 用于在条件及输出中引用这个设备的数据点值的前缀 |
| product_key | string | 是 | body | 规则数据的来源的设备对应的产品PK |
| RulesCondition | —————— | 是 | body | —————— |
| opt | string | 是 | body | 比较运算符, 可选值有: >, >=, <, <=, ==, != (注:只有数值类型才能比较大小) |
| right | string | 是 | body | 右比较参数 |
| left | string | 是 | body | 左比较参数 |

### 响应字段

| 参数 | 类型 | 描述 |
| :--- | :--- | :--- |
| rule_id | integer | 联动规则ID |

### 示例 JSON (1)

```json
[{
    "product_key": "pk1", //设备所属Product key
    "did": "did1",        //设备did
    "prefix": "device1"   //用于在条件及输出中引用这个设备的数据点值的前缀, 如设置了这个参数为device1时,则device1.datapoint1表示引用这个设备的标识名为datapoint1的数据点
}]
```

### 示例 JSON (2)

```json
[
    [{
        "left": "device1.datapoint1",//左比较参数, 参数的值类型需要和右比较参数一致
        "opt": "==", //比较运算符, 可选值有: >, >=, <, <=, ==, != (注:只有数值类型才能比较大小)
        "right": "1" //右比较参数, 参数的值类型需要和左比较参数一致,使用常数时注意,"1"代表数字1,"'1'"或"\"1\""才是字符串"1"
    }],
    [{// 每个数组表示一组条件，当这个组里的所有条件都满足时，这一组条件满足
        "left": "device1.datapoint1",
        "opt": "==",
        "right": "1"
    },{
        "left": "device2.datapoint2",
        "opt": ">",
        "right": "25"
    }]
]
```

## 删除联动规则

- **Method & Path**: `DELETE /app/rules/{rule_id}`
- **鉴权要求**: AppID + UserToken（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-User-token | string | 是 | header | 用户token |
| rule_id | integer | 是 | path | 需要删除的联动规则ID |

### 响应字段

| 参数 | 类型 | 描述 |
| :--- | :--- | :--- |
| rule_id | integer | 联动规则ID |

### 示例 JSON

```json
{
  "rule_id": 1234
}
```

## 修改联动规则

- **Method & Path**: `PUT /app/rules/{rule_id}`
- **鉴权要求**: AppID + UserToken（扫码即用）

### 请求参数

| 参数 | 类型 | 必填 | 参数类型 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| X-Gizwits-Application-Id | string | 是 | header | appid |
| X-Gizwits-User-token | string | 是 | header | 用户token |
| remark | string | 否 | body | 联动规则备注 |
| name | string | 是 | body | 联动规则名称 |
| did | string | 是 | body | 设备ID |
| interval | integer | 否 | body | 最小触发间隔(单位:秒) |
| product_key | string | 是 | body | 产品PK |
| rule_id | integer | 是 | body | 联动规则ID |
| event | string | 是 | body | 触发方式 |
| event_attr | object | 否 | body | 当触发方式为alert(报警)/fault(故障)，[RulesEventAttr] |
| input | Array | 是 | body | 规则中需要用到的设备数据 [RulesInput] |
| condition | Array | 是 | body | 条件判断 [RulesCondition] |
| output | Array | 是 | body | 触发动作 [RulesOutput] |
| RulesEventAttr | —————— | 否 | body | —————— |
| attr_name | string | 否 | body | 发生这个报警/故障的数据点 |
| value | string | 否 | body | 报警/故障的发生/取消, 1表示发生, 0表示取消 |
| RulesOutput | —————— | 是 | body | —————— |
| did | string | 是 | body | 被控制的设备id |
| type | string | 是 | body | 触发类型，devctrl:控制设备；delay：延时 |
| attrs | object | 否 | body | 数据点方式控制设备 |
| raw | Array | 否 | body | 原始控制指令 |
| delay | integer | 否 | body | 延时时长, 单位:秒 |
| RulesInput | —————— | 是 | body | —————— |
| did | string | 是 | body | 规则数据的来源的设备id |
| prefix | string | 是 | body | 用于在条件及输出中引用这个设备的数据点值的前缀 |
| product_key | string | 是 | body | 规则数据的来源的设备对应的产品PK |
| RulesCondition | —————— | 是 | body | —————— |
| opt | string | 是 | body | 比较运算符, 可选值有: >, >=, <, <=, ==, != (注:只有数值类型才能比较大小) |
| right | string | 是 | body | 右比较参数 |
| left | string | 是 | body | 左比较参数 |

### 响应字段

| 参数 | 类型 | 描述 |
| :--- | :--- | :--- |
| rule_id | integer | 联动规则ID |

### 示例 JSON

```json
{
  "rule_id": 1234
}
```
