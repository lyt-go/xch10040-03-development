"""增氧设备领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class OxygenAeratorService(BaseModuleService):
    MODULE = "oxygen_aerator"
    ENTITY = "增氧记录"
    OPERATION_TERM = "启动增氧"
    ACTION_HOLD = None
    LIST_FIELDS = ["设备编号", "牧场编号", "设备类型", "运行功率", "运行时长", "启动原因", "操作人", "操作时间"]
    REQUIRED_FIELDS = ["设备编号", "牧场编号", "设备类型"]
    STATUS_ORDER = ["待机", "运行中", "过载保护", "已维护"]
    ACTION_RULES = {"启动增氧": "运行中", "停止增氧": "待机", "维护设备": "已维护"}
    NEGATIVE_ACTIONS = []
