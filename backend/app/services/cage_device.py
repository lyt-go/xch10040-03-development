"""网箱设备领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class CageDeviceService(BaseModuleService):
    MODULE = "cage_device"
    ENTITY = "网箱档案"
    OPERATION_TERM = "确认安装"
    ACTION_HOLD = None
    LIST_FIELDS = ["设备编号", "牧场编号", "网箱规格", "网衣材质", "锚固方式", "安装日期", "巡检人", "备注说明"]
    REQUIRED_FIELDS = ["设备编号", "牧场编号", "网箱规格"]
    STATUS_ORDER = ["待安装", "运行中", "需维修", "已更换"]
    ACTION_RULES = {"确认安装": "运行中", "安排维修": "需维修", "更换网衣": "已更换"}
    NEGATIVE_ACTIONS = []
