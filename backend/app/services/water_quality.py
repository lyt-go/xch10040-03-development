"""水质监测领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class WaterQualityService(BaseModuleService):
    MODULE = "water_quality"
    ENTITY = "水质记录"
    OPERATION_TERM = "确认正常"
    ACTION_HOLD = None
    LIST_FIELDS = ["记录编号", "牧场编号", "水温", "盐度", "溶解氧", "pH值", "氨氮", "采集时间"]
    REQUIRED_FIELDS = ["记录编号", "牧场编号", "水温"]
    STATUS_ORDER = ["已采集", "水质正常", "指标异常", "已预警"]
    ACTION_RULES = {"确认正常": "水质正常", "发布预警": "指标异常", "解除预警": "已预警"}
    NEGATIVE_ACTIONS = []
