# 设备共享、定时任务与分组

## 1. 设备共享

- **查询共享列表**: `GET /app/sharing`
  - Query: `sharing_type=0`（发起的共享）或 `sharing_type=1`（收到的共享）、`status`、`limit`、`skip`
- **查询二维码共享信息**: `GET /app/sharing/code/{code}`
- **接受二维码共享（写操作，需确认）**: `POST /app/sharing/code/{code}`
- **取消/回收共享（写操作，需确认）**: `DELETE /app/sharing/{id}`

## 2. 定时任务（Common Scheduler）

- **查询定时任务**: `GET /app/common_scheduler`
  - Query: `did=<DID>`、`limit`、`skip`
- **创建定时任务（写操作，需确认）**: `POST /app/common_scheduler`
  - 典型字段: `did`、`attrs`、`time`（UTC `HH:MM`）、`repeat`（`none`/`mon,tue,...`）、`date`（单次日期 `YYYY-MM-DD`）、`enabled`、`remark`
- **修改定时任务（写操作，需确认）**: `PUT /app/common_scheduler/{id}`
- **删除定时任务（写操作，需确认）**: `DELETE /app/common_scheduler/{id}`

## 3. 设备分组

- **查询分组**: `GET /app/group`
- **创建分组（写操作，需确认）**: `POST /app/group` (`{"group_name": "客厅", "product_key": "<PK>"}`)
- **查询分组内设备**: `GET /app/group/{id}/devices`
- **删除分组（写操作，需确认）**: `DELETE /app/group/{id}`
