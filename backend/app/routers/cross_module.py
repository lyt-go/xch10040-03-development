"""跨模块业务链API路由：暴露10条跨模块联动查询接口，每条链路输出联动评估结果。"""
from __future__ import annotations

from fastapi import APIRouter

from app.services.cross_module import (
    chain_water_to_redtide,
    chain_feed_to_growth,
    chain_disease_to_medicine,
    chain_current_to_inspect,
    chain_ai_to_environment,
    chain_video_to_inspect,
    chain_growth_to_harvest,
    chain_bait_to_feed,
    chain_sensor_to_environment,
    chain_log_to_ranch,
    overview_all_chains,
)

router = APIRouter(prefix="/api/cross", tags=["跨模块业务链路"])


@router.get("/overview")
def get_cross_overview() -> dict:
    """获取全部10条跨模块链路概览。"""
    return overview_all_chains()


@router.get("/water-redtide")
def water_to_redtide(ranch_id: int | None = None) -> dict:
    """链路1: 水质数据→牧场→赤潮监测联动评估。"""
    return chain_water_to_redtide(ranch_id)


@router.get("/feed-growth")
def feed_to_growth(plan_id: int | None = None) -> dict:
    """链路2: 投喂计划→投喂记录→生长数据联动评估。"""
    return chain_feed_to_growth(plan_id)


@router.get("/disease-medicine")
def disease_to_medicine(disease_id: int | None = None) -> dict:
    """链路3: 病害记录→用药管理联动评估。"""
    return chain_disease_to_medicine(disease_id)


@router.get("/current-inspect")
def current_to_inspect(ranch_id: int | None = None) -> dict:
    """链路4: 海流数据→网箱设备→网箱巡检联动评估。"""
    return chain_current_to_inspect(ranch_id)


@router.get("/ai-environment")
def ai_to_environment(predict_id: int | None = None) -> dict:
    """链路5: AI风险预测→水质+赤潮联动评估。"""
    return chain_ai_to_environment(predict_id)


@router.get("/video-inspect")
def video_to_inspect(video_id: int | None = None) -> dict:
    """链路6: 水下摄像→网箱巡检联动评估。"""
    return chain_video_to_inspect(video_id)


@router.get("/growth-harvest")
def growth_to_harvest(growth_id: int | None = None) -> dict:
    """链路7: 生长数据→收获计划联动评估。"""
    return chain_growth_to_harvest(growth_id)


@router.get("/bait-feed")
def bait_to_feed(supply_id: int | None = None) -> dict:
    """链路8: 饵料供应→投喂计划联动评估。"""
    return chain_bait_to_feed(supply_id)


@router.get("/sensor-environment")
def sensor_to_environment(sensor_id: int | None = None) -> dict:
    """链路9: 海底传感器→水质+海流联动评估。"""
    return chain_sensor_to_environment(sensor_id)


@router.get("/log-ranch")
def log_to_ranch(log_id: int | None = None) -> dict:
    """链路10: 环境日志→牧场联动评估。"""
    return chain_log_to_ranch(log_id)