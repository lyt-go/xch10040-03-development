"""病害记录领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class DiseaseRecordService(BaseModuleService):
    MODULE = "disease_record"
    ENTITY = "病害记录"
    OPERATION_TERM = "开始诊断"
    ACTION_HOLD = None
    LIST_FIELDS = ["记录编号", "牧场编号", "病害类型", "感染率", "症状描述", "处置措施", "记录人", "记录日期"]
    REQUIRED_FIELDS = ["记录编号", "牧场编号", "病害类型"]
    STATUS_ORDER = ["已发现", "诊断中", "用药中", "已康复"]
    ACTION_RULES = {"开始诊断": "诊断中", "用药治疗": "用药中", "确认康复": "已康复"}
    NEGATIVE_ACTIONS = []
