"""领域服务注册表：通用资源路由按模块 key 分派到独立业务服务。"""
from __future__ import annotations

from app.services.base import BaseModuleService
from app.services.ranch_register import RanchRegisterService
from app.services.water_quality import WaterQualityService
from app.services.red_tide_monitor import RedTideMonitorService
from app.services.feed_plan import FeedPlanService
from app.services.feed_record import FeedRecordService
from app.services.growth_data import GrowthDataService
from app.services.disease_record import DiseaseRecordService
from app.services.medicine_use import MedicineUseService
from app.services.current_data import CurrentDataService
from app.services.cage_device import CageDeviceService
from app.services.cage_inspect import CageInspectService
from app.services.harvest_plan import HarvestPlanService
from app.services.underwater_video import UnderwaterVideoService
from app.services.ocean_condition import OceanConditionService
from app.services.ai_risk_predict import AiRiskPredictService
from app.services.oxygen_aerator import OxygenAeratorService
from app.services.bait_supply import BaitSupplyService
from app.services.plankton_survey import PlanktonSurveyService
from app.services.submarine_sensor import SubmarineSensorService
from app.services.environmental_log import EnvironmentalLogService

SERVICES: dict[str, BaseModuleService] = {
    "ranch_register": RanchRegisterService(),
    "water_quality": WaterQualityService(),
    "red_tide_monitor": RedTideMonitorService(),
    "feed_plan": FeedPlanService(),
    "feed_record": FeedRecordService(),
    "growth_data": GrowthDataService(),
    "disease_record": DiseaseRecordService(),
    "medicine_use": MedicineUseService(),
    "current_data": CurrentDataService(),
    "cage_device": CageDeviceService(),
    "cage_inspect": CageInspectService(),
    "harvest_plan": HarvestPlanService(),
    "underwater_video": UnderwaterVideoService(),
    "ocean_condition": OceanConditionService(),
    "ai_risk_predict": AiRiskPredictService(),
    "oxygen_aerator": OxygenAeratorService(),
    "bait_supply": BaitSupplyService(),
    "plankton_survey": PlanktonSurveyService(),
    "submarine_sensor": SubmarineSensorService(),
    "environmental_log": EnvironmentalLogService(),
}


def service_for(module: str) -> BaseModuleService | None:
    return SERVICES.get(module)
