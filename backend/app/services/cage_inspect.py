"""网箱巡检领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class CageInspectService(BaseModuleService):
    MODULE = "cage_inspect"
    ENTITY = "巡检记录"
    OPERATION_TERM = "提交巡检"
    ACTION_HOLD = None
    LIST_FIELDS = ["巡检编号", "网箱编号", "网衣破损", "浮架状态", "锚固检查", "附着物", "巡检人", "巡检日期"]
    REQUIRED_FIELDS = ["巡检编号", "网箱编号", "网衣破损"]
    STATUS_ORDER = ["待巡检", "巡检正常", "需维修", "已维修"]
    ACTION_RULES = {"提交巡检": "巡检正常", "安排维修": "需维修", "维修完成": "已维修"}
    NEGATIVE_ACTIONS = []
