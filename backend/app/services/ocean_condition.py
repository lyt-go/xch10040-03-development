"""海况预警领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class OceanConditionService(BaseModuleService):
    MODULE = "ocean_condition"
    ENTITY = "气象记录"
    OPERATION_TERM = "确认正常"
    ACTION_HOLD = None
    LIST_FIELDS = ["记录编号", "牧场编号", "风力等级", "降水预报", "能见度", "台风预警", "记录人", "记录时间"]
    REQUIRED_FIELDS = ["记录编号", "牧场编号", "风力等级"]
    STATUS_ORDER = ["已接收", "海况正常", "预警发布", "应急解除"]
    ACTION_RULES = {"确认正常": "海况正常", "启动应急": "预警发布", "解除应急": "应急解除"}
    NEGATIVE_ACTIONS = []
