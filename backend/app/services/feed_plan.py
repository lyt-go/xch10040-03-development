"""投喂计划领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class FeedPlanService(BaseModuleService):
    MODULE = "feed_plan"
    ENTITY = "投喂计划"
    OPERATION_TERM = "发布计划"
    ACTION_HOLD = None
    LIST_FIELDS = ["计划编号", "牧场编号", "饲料类型", "计划用量", "投喂频次", "编制人", "编制日期", "备注说明"]
    REQUIRED_FIELDS = ["计划编号", "牧场编号", "饲料类型"]
    STATUS_ORDER = ["编制中", "已发布", "执行中", "已调整"]
    ACTION_RULES = {"发布计划": "已发布", "开始执行": "执行中", "调整计划": "已调整"}
    NEGATIVE_ACTIONS = []
