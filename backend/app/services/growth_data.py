"""生长数据领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class GrowthDataService(BaseModuleService):
    MODULE = "growth_data"
    ENTITY = "生长记录"
    OPERATION_TERM = "确认正常"
    ACTION_HOLD = None
    LIST_FIELDS = ["记录编号", "牧场编号", "平均体长", "平均体重", "成活率", "取样数量", "记录人", "记录日期"]
    REQUIRED_FIELDS = ["记录编号", "牧场编号", "平均体长"]
    STATUS_ORDER = ["已采样", "生长正常", "生长缓慢", "已分析"]
    ACTION_RULES = {"确认正常": "生长正常", "标记缓慢": "生长缓慢", "分析原因": "已分析"}
    NEGATIVE_ACTIONS = []
