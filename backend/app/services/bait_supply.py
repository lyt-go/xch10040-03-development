"""饵料供应领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class BaitSupplyService(BaseModuleService):
    MODULE = "bait_supply"
    ENTITY = "供应记录"
    OPERATION_TERM = "补充采购"
    ACTION_HOLD = None
    LIST_FIELDS = ["记录编号", "饵料类型", "现有数量", "保质日期", "储存条件", "进货批次", "管理员", "更新时间"]
    REQUIRED_FIELDS = ["记录编号", "饵料类型", "现有数量"]
    STATUS_ORDER = ["供应充足", "低于安全线", "已补货", "已过期"]
    ACTION_RULES = {"补充采购": "供应充足", "进货记录": "已补货", "标记过期": "已过期"}
    NEGATIVE_ACTIONS = []
