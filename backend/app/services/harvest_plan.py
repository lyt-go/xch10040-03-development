"""收获计划领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class HarvestPlanService(BaseModuleService):
    MODULE = "harvest_plan"
    ENTITY = "收获计划"
    OPERATION_TERM = "确认计划"
    ACTION_HOLD = None
    LIST_FIELDS = ["计划编号", "牧场编号", "计划产量", "规格要求", "上市时间", "销售渠道", "编制人", "编制日期"]
    REQUIRED_FIELDS = ["计划编号", "牧场编号", "计划产量"]
    STATUS_ORDER = ["编制中", "已确认", "收获中", "已收完"]
    ACTION_RULES = {"确认计划": "已确认", "开始收获": "收获中", "收获完成": "已收完"}
    NEGATIVE_ACTIONS = []
