"""海底传感器领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class SubmarineSensorService(BaseModuleService):
    MODULE = "submarine_sensor"
    ENTITY = "传感器档案"
    OPERATION_TERM = "确认部署"
    ACTION_HOLD = None
    LIST_FIELDS = ["传感器编号", "牧场编号", "传感器类型", "部署深度", "电池电量", "信号状态", "部署人", "部署日期"]
    REQUIRED_FIELDS = ["传感器编号", "牧场编号", "传感器类型"]
    STATUS_ORDER = ["待部署", "运行中", "电量低", "已回收"]
    ACTION_RULES = {"确认部署": "运行中", "更换电池": "运行中", "回收设备": "已回收"}
    NEGATIVE_ACTIONS = []
