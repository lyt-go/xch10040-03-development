"""风险预测领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class AiRiskPredictService(BaseModuleService):
    MODULE = "ai_risk_predict"
    ENTITY = "预测结果"
    OPERATION_TERM = "审核预测"
    ACTION_HOLD = None
    LIST_FIELDS = ["预测编号", "牧场编号", "预测类型", "风险等级", "发生概率", "预测模型", "分析人", "预测时间"]
    REQUIRED_FIELDS = ["预测编号", "牧场编号", "预测类型"]
    STATUS_ORDER = ["已生成", "已审核", "预警发布", "已解除"]
    ACTION_RULES = {"审核预测": "已审核", "发布预警": "预警发布", "解除预警": "已解除"}
    NEGATIVE_ACTIONS = []
