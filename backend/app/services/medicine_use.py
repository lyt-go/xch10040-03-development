"""用药管理领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class MedicineUseService(BaseModuleService):
    MODULE = "medicine_use"
    ENTITY = "用药记录"
    OPERATION_TERM = "确认用药"
    ACTION_HOLD = None
    LIST_FIELDS = ["记录编号", "病害编号", "药品名称", "用药剂量", "用药方式", "休药期", "用药人", "用药日期"]
    REQUIRED_FIELDS = ["记录编号", "病害编号", "药品名称"]
    STATUS_ORDER = ["已用药", "休药期中", "休药期满", "可上市"]
    ACTION_RULES = {"确认用药": "休药期中", "标记休药": "休药期满", "期满确认": "可上市"}
    NEGATIVE_ACTIONS = []
