"""赤潮监测领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class RedTideMonitorService(BaseModuleService):
    MODULE = "red_tide_monitor"
    ENTITY = "赤潮记录"
    OPERATION_TERM = "确认安全"
    ACTION_HOLD = None
    LIST_FIELDS = ["记录编号", "牧场编号", "叶绿素浓度", "藻类密度", "赤潮等级", "影响范围", "监测人", "监测时间"]
    REQUIRED_FIELDS = ["记录编号", "牧场编号", "叶绿素浓度"]
    STATUS_ORDER = ["已监测", "无异常", "赤潮预警", "已消退"]
    ACTION_RULES = {"确认安全": "无异常", "发布预警": "赤潮预警", "确认消退": "已消退"}
    NEGATIVE_ACTIONS = []
