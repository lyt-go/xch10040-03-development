"""投喂记录领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class FeedRecordService(BaseModuleService):
    MODULE = "feed_record"
    ENTITY = "投喂记录"
    OPERATION_TERM = "确认正常"
    ACTION_HOLD = None
    LIST_FIELDS = ["记录编号", "计划编号", "实际用量", "投喂时间", "摄食情况", "残饵量", "记录人", "备注说明"]
    REQUIRED_FIELDS = ["记录编号", "计划编号", "实际用量"]
    STATUS_ORDER = ["已投喂", "摄食正常", "摄食不佳", "已调整"]
    ACTION_RULES = {"确认正常": "摄食正常", "标记不佳": "摄食不佳", "调整饵料": "已调整"}
    NEGATIVE_ACTIONS = []
