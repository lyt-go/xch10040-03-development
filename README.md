# 海洋牧场智能养殖决策系统

养殖工程师、水质监测员和渔场管理师共同管理海洋牧场养殖环境，监测水质参数，AI模型预测赤潮与病害风险后按规程生成预警。

界面使用 Vue 3 + Vite + TypeScript，服务使用 FastAPI（Python）。
两边各自独立启动，前端 dev server 已关掉自动打开页面，启动后按终端打印的地址手工打开。

## 目录结构

```text
.
├── frontend/                 Vue 3 + Vite + TypeScript 前端
│   ├── src/views/WorkbenchView.vue|tsx  全部模块共享工作台
│   ├── src/data/modules.ts              18个业务模块配置
│   ├── src/api/              统一请求封装
│   └── vite.config.ts        dev server 配置（open: false）
├── backend/                  FastAPI（Python） 后端
│   ├── app/routers/resource.py  通用查询/导出/登记/动作接口
│   ├── app/services/<key>.py    每个模块独立领域逻辑
│   ├── app/services/base.py     共享服务骨架
│   └── app/store.py          内存数据仓库与示例数据
├── .gitignore
└── docker-compose.yml
```

## 启动

### 后端

```bash
cd backend
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
./run.sh
```

健康检查：`curl http://127.0.0.1:8000/api/health`

### 前端

```bash
cd frontend
npm ci
npm run dev
```

前端默认监听 `http://127.0.0.1:5173/`，dev server 不会自动打开浏览器，
需要自己访问。`/api` 由 vite 代理到后端 `http://127.0.0.1:8000`。

## 业务模块

| 模块 | 目录 | 业务对象 | 主要字段 |
| --- | --- | --- | --- |
| 牧场档案 | `ranch_register` | 牧场档案 | 牧场编号、牧场名称、海域面积 |
| 水质监测 | `water_quality` | 水质记录 | 记录编号、牧场编号、水温 |
| 赤潮监测 | `red_tide_monitor` | 赤潮记录 | 记录编号、牧场编号、叶绿素浓度 |
| 投喂计划 | `feed_plan` | 投喂计划 | 计划编号、牧场编号、饲料类型 |
| 投喂记录 | `feed_record` | 投喂记录 | 记录编号、计划编号、实际用量 |
| 生长数据 | `growth_data` | 生长记录 | 记录编号、牧场编号、平均体长 |
| 病害记录 | `disease_record` | 病害记录 | 记录编号、牧场编号、病害类型 |
| 用药管理 | `medicine_use` | 用药记录 | 记录编号、病害编号、药品名称 |
| 海流数据 | `current_data` | 海流记录 | 记录编号、牧场编号、流速 |
| 网箱设备 | `cage_device` | 网箱档案 | 设备编号、牧场编号、网箱规格 |
| 网箱巡检 | `cage_inspect` | 巡检记录 | 巡检编号、网箱编号、网衣破损 |
| 收获计划 | `harvest_plan` | 收获计划 | 计划编号、牧场编号、计划产量 |
| 水下摄像 | `underwater_video` | 影像记录 | 影像编号、牧场编号、拍摄深度 |
| 海况预警 | `ocean_condition` | 气象记录 | 记录编号、牧场编号、风力等级 |
| 风险预测 | `ai_risk_predict` | 预测结果 | 预测编号、牧场编号、预测类型 |
| 增氧设备 | `oxygen_aerator` | 增氧记录 | 设备编号、牧场编号、设备类型 |
| 饵料供应 | `bait_supply` | 供应记录 | 记录编号、饵料类型、现有数量 |
| 浮游生物 | `plankton_survey` | 浮游生物记录 | 记录编号、牧场编号、浮游植物密度 |
| 海底传感器 | `submarine_sensor` | 传感器档案 | 传感器编号、牧场编号、传感器类型 |
| 环境日志 | `environmental_log` | 日志记录 | 日志编号、牧场编号、日志类型 |

## 约定

- 全部模块共享`frontend/src/views/WorkbenchView.vue|tsx`和一套资源路由。
- 各模块的校验和状态流转位于对应的服务文件中。
- 列表接口统一返回 `{ items, total, page, size }`，动作接口统一返回 `{ ok, message }`。
- 状态流转只允许在 `app/services` 里改，路由层不做业务判断。
