"""海流数据领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class CurrentDataService(BaseModuleService):
    MODULE = "current_data"
    ENTITY = "海流记录"
    OPERATION_TERM = "确认正常"
    ACTION_HOLD = None
    LIST_FIELDS = ["记录编号", "牧场编号", "流速", "流向", "浪高", "水温层", "采集时间", "数据来源"]
    REQUIRED_FIELDS = ["记录编号", "牧场编号", "流速"]
    STATUS_ORDER = ["已采集", "海况正常", "海况恶劣", "已预警"]
    ACTION_RULES = {"确认正常": "海况正常", "发布预警": "海况恶劣", "解除预警": "已预警"}
    NEGATIVE_ACTIONS = []
