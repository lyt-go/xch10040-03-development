"""浮游生物领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class PlanktonSurveyService(BaseModuleService):
    MODULE = "plankton_survey"
    ENTITY = "浮游生物记录"
    OPERATION_TERM = "确认稳定"
    ACTION_HOLD = None
    LIST_FIELDS = ["记录编号", "牧场编号", "浮游植物密度", "浮游动物密度", "优势种类", "多样性指数", "调查人", "调查日期"]
    REQUIRED_FIELDS = ["记录编号", "牧场编号", "浮游植物密度"]
    STATUS_ORDER = ["已调查", "群落稳定", "群落异常", "已分析"]
    ACTION_RULES = {"确认稳定": "群落稳定", "标记异常": "群落异常", "分析报告": "已分析"}
    NEGATIVE_ACTIONS = []
