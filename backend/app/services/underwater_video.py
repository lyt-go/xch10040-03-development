"""水下摄像领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class UnderwaterVideoService(BaseModuleService):
    MODULE = "underwater_video"
    ENTITY = "影像记录"
    OPERATION_TERM = "上传影像"
    ACTION_HOLD = None
    LIST_FIELDS = ["影像编号", "牧场编号", "拍摄深度", "拍摄位置", "视频时长", "文件大小", "拍摄人", "拍摄日期"]
    REQUIRED_FIELDS = ["影像编号", "牧场编号", "拍摄深度"]
    STATUS_ORDER = ["已拍摄", "已上传", "已分析", "已归档"]
    ACTION_RULES = {"上传影像": "已上传", "影像分析": "已分析", "归档影像": "已归档"}
    NEGATIVE_ACTIONS = []
