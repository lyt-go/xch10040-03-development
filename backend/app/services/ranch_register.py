"""牧场档案领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class RanchRegisterService(BaseModuleService):
    MODULE = "ranch_register"
    ENTITY = "牧场档案"
    OPERATION_TERM = "确认建档"
    ACTION_HOLD = None
    LIST_FIELDS = ["牧场编号", "牧场名称", "海域面积", "养殖品种", "投苗日期", "经纬度范围", "负责人", "备注说明"]
    REQUIRED_FIELDS = ["牧场编号", "牧场名称", "海域面积"]
    STATUS_ORDER = ["待建档", "养殖中", "休养期", "已退养"]
    ACTION_RULES = {"确认建档": "养殖中", "进入休养": "休养期", "退养归档": "已退养"}
    NEGATIVE_ACTIONS = []
