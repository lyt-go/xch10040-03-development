"""环境日志领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class EnvironmentalLogService(BaseModuleService):
    MODULE = "environmental_log"
    ENTITY = "日志记录"
    OPERATION_TERM = "提交日志"
    ACTION_HOLD = None
    LIST_FIELDS = ["日志编号", "牧场编号", "日志类型", "日志内容", "记录人", "记录时间", "审核人", "备注说明"]
    REQUIRED_FIELDS = ["日志编号", "牧场编号", "日志类型"]
    STATUS_ORDER = ["草稿", "已记录", "已审核", "已归档"]
    ACTION_RULES = {"提交日志": "已记录", "审核签章": "已审核", "归档日志": "已归档"}
    NEGATIVE_ACTIONS = []
