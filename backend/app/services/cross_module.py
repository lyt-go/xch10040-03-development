"""跨模块业务链路：实现多个领域之间的联动操作、数据校验与状态协同。

每条链路对应一个真实的业务场景：从上游模块读取数据，经过业务规则校验，
再联动更新下游模块。下面实现10组跨模块链路。
"""
from __future__ import annotations

from typing import Any

def _store():
    """惰性获取 store 实例，避免模块导入时缓存旧引用。"""
    from app.store import store
    return store


def _rows(module: str) -> list[dict[str, Any]]:
    return _store().rows(module)


def _find(module: str, entry_id: int) -> dict[str, Any] | None:
    return _store().find(module, entry_id)


def _find_by_field(module: str, field: str, value: str) -> dict[str, Any] | None:
    for row in _store().rows(module):
        if str(row.get(field, "")) == value:
            return row
    return None


def _stats(module: str) -> dict[str, Any]:
    rows = _store().rows(module)
    return {"total": len(rows), "pending": sum(1 for r in rows if r.get("pending")), "abnormal": sum(1 for r in rows if r.get("abnormal"))}


# ========== 链路1: 水质数据 → 牧场 → 赤潮监测 ==========

def chain_water_to_redtide(ranch_id: int | None = None) -> dict[str, Any]:
    """综合水质数据、牧场状态与赤潮监测记录，返回跨模块风险联动报告。"""
    ranch_rows = _rows("ranch_register")
    wan_rows = _rows("water_quality")
    rt_rows = _rows("red_tide_monitor")

    target_ranch = None
    if ranch_id:
        target_ranch = _find("ranch_register", ranch_id)
        if target_ranch is None:
            return {"ok": False, "message": f"牧场 {ranch_id} 不存在"}
        ranch_rows = [target_ranch]

    result = {
        "ok": True,
        "chain": "水质数据→牧场→赤潮监测",
        "ranches": [],
    }

    for ranch in ranch_rows:
        ranch_no = ranch.get("牧场编号", "")
        wan_for_ranch = [w for w in wan_rows if w.get("牧场编号") == ranch_no]
        rt_for_ranch = [r for r in rt_rows if r.get("牧场编号") == ranch_no]

        wan_abnormal = [w for w in wan_for_ranch if w.get("status") in ("指标异常", "已预警")]
        rt_warning = [r for r in rt_for_ranch if r.get("status") in ("赤潮预警",)]

        ranch_entry = {
            "ranch_id": ranch["id"],
            "ranch_name": ranch.get("牧场名称", ""),
            "ranch_status": ranch.get("status", ""),
            "water_quality": {
                "total": len(wan_for_ranch),
                "abnormal_count": len(wan_abnormal),
                "latest": wan_for_ranch[-1] if wan_for_ranch else None,
            },
            "red_tide": {
                "total": len(rt_for_ranch),
                "warning_count": len(rt_warning),
                "latest": rt_for_ranch[-1] if rt_for_ranch else None,
            },
            "risk_level": "高危" if (wan_abnormal and rt_warning) else ("关注" if (wan_abnormal or rt_warning) else "正常"),
        }
        result["ranches"].append(ranch_entry)

    if ranch_id and len(result["ranches"]) == 1:
        result["ranch"] = result["ranches"][0]
        result["recommendation"] = _risk_recommendation(result["ranch"])

    result["summary"] = {
        "total_ranches": len(ranch_rows),
        "high_risk_count": sum(1 for r in result["ranches"] if r["risk_level"] == "高危"),
        "attention_count": sum(1 for r in result["ranches"] if r["risk_level"] == "关注"),
        "normal_count": sum(1 for r in result["ranches"] if r["risk_level"] == "正常"),
    }
    return result


def _risk_recommendation(ranch: dict) -> str:
    level = ranch.get("risk_level", "")
    if level == "高危":
        return "建议立即启动赤潮应急预案，暂停投喂，通知水质监测组加密采样频次"
    elif level == "关注":
        return "建议关注水质变化趋势，通知赤潮监测员做好预警准备"
    return "当前指标正常，按常规规程执行"


# ========== 链路2: 投喂计划 → 投喂记录 → 生长数据 ==========

def chain_feed_to_growth(plan_id: int | None = None) -> dict[str, Any]:
    """关联投喂计划与执行记录，结合生长数据评估投喂效果。"""
    plans = _rows("feed_plan")
    records = _rows("feed_record")
    growth = _rows("growth_data")

    if plan_id:
        plan = _find("feed_plan", plan_id)
        if plan is None:
            return {"ok": False, "message": f"投喂计划 {plan_id} 不存在"}
        plans = [plan]

    result = {
        "ok": True,
        "chain": "投喂计划→投喂记录→生长数据",
        "plans": [],
    }

    for plan in plans:
        plan_no = plan.get("计划编号", "")
        related_records = [r for r in records if r.get("计划编号") == plan_no]
        ranch_no = plan.get("牧场编号", "")
        related_growth = [g for g in growth if g.get("牧场编号") == ranch_no]

        poor_feeds = [r for r in related_records if r.get("status") in ("摄食不佳",)]
        slow_growth = [g for g in related_growth if g.get("status") in ("生长缓慢", "已分析")]

        total_used = sum(
            float(r.get("实际用量", 0)) if str(r.get("实际用量", "0")).replace(".", "").isdigit() else 0
            for r in related_records
        )

        plan_entry = {
            "plan_id": plan["id"],
            "plan_no": plan_no,
            "feed_type": plan.get("饲料类型", ""),
            "planned_amount": plan.get("计划用量", ""),
            "plan_status": plan.get("status", ""),
            "feed_records": {
                "total": len(related_records),
                "poor_count": len(poor_feeds),
                "total_used": total_used,
                "latest": related_records[-1] if related_records else None,
            },
            "growth_data": {
                "total": len(related_growth),
                "slow_count": len(slow_growth),
                "latest": related_growth[-1] if related_growth else None,
            },
        }
        plan_entry["feed_efficiency"] = (
            "待观察" if not related_records
            else "优秀" if (not poor_feeds and not slow_growth)
            else "不佳" if (poor_feeds and slow_growth)
            else "需关注"
        )
        result["plans"].append(plan_entry)

    result["summary"] = {
        "total_plans": len(plans),
        "efficient_count": sum(1 for p in result["plans"] if p["feed_efficiency"] == "优秀"),
        "poor_count": sum(1 for p in result["plans"] if p["feed_efficiency"] == "不佳"),
    }
    return result


# ========== 链路3: 病害记录 → 用药管理 ==========

def chain_disease_to_medicine(disease_id: int | None = None) -> dict[str, Any]:
    """关联病害记录与用药管理，检查病害处置闭环。"""
    diseases = _rows("disease_record")
    medicines = _rows("medicine_use")

    if disease_id:
        disease = _find("disease_record", disease_id)
        if disease is None:
            return {"ok": False, "message": f"病害记录 {disease_id} 不存在"}
        diseases = [disease]

    result = {
        "ok": True,
        "chain": "病害记录→用药管理",
        "diseases": [],
    }

    for disease in diseases:
        disease_no = disease.get("记录编号", "")
        disease_id_val = disease["id"]
        related_meds = [m for m in medicines if m.get("病害编号") == str(disease_id_val)]

        has_medication = len(related_meds) > 0
        meds_withheld = [m for m in related_meds if m.get("status") in ("休药期中",)]
        harvestable = [m for m in related_meds if m.get("status") == "可上市"]

        disease_entry = {
            "disease_id": disease_id_val,
            "disease_type": disease.get("病害类型", ""),
            "infection_rate": disease.get("感染率", ""),
            "disease_status": disease.get("status", ""),
            "medicines": {
                "total": len(related_meds),
                "withholding_count": len(meds_withheld),
                "harvestable_count": len(harvestable),
                "latest": related_meds[-1] if related_meds else None,
            },
        }
        disease_entry["treatment_closure"] = (
            "未用药" if not has_medication
            else "已闭环" if harvestable
            else "用药中" if meds_withheld
            else "待跟进"
        )
        result["diseases"].append(disease_entry)

    result["summary"] = {
        "total_diseases": len(diseases),
        "untreated_count": sum(1 for d in result["diseases"] if d["treatment_closure"] == "未用药"),
        "closed_count": sum(1 for d in result["diseases"] if d["treatment_closure"] == "已闭环"),
        "in_progress_count": sum(1 for d in result["diseases"] if d["treatment_closure"] in ("用药中", "待跟进")),
    }
    return result


# ========== 链路4: 海流数据 → 网箱设备 → 网箱巡检 ==========

def chain_current_to_inspect(ranch_id: int | None = None) -> dict[str, Any]:
    """综合海流数据评估网箱风险，关联巡检记录生成安全建议。"""
    currents = _rows("current_data")
    cages = _rows("cage_device")
    inspects = _rows("cage_inspect")

    if ranch_id:
        ranch = _find("ranch_register", ranch_id)
        if ranch is None:
            return {"ok": False, "message": f"牧场 {ranch_id} 不存在"}
        ranch_no = ranch.get("牧场编号", "")
        currents = [c for c in currents if c.get("牧场编号") == ranch_no]
        cages = [c for c in cages if c.get("牧场编号") == ranch_no]
    else:
        ranch_no = None

    result = {
        "ok": True,
        "chain": "海流数据→网箱设备→网箱巡检",
        "cages": [],
    }

    for cage in cages:
        cage_no = cage.get("设备编号", "")
        cage_currents = [c for c in currents if c.get("牧场编号") == cage.get("牧场编号", "")]
        related_inspects = [i for i in inspects if i.get("网箱编号") == cage_no]

        harsh_currents = [c for c in cage_currents if c.get("status") in ("海况恶劣", "已预警")]
        need_repair = [i for i in related_inspects if i.get("status") == "需维修"]

        cage_entry = {
            "cage_id": cage["id"],
            "cage_no": cage_no,
            "spec": cage.get("网箱规格", ""),
            "material": cage.get("网衣材质", ""),
            "cage_status": cage.get("status", ""),
            "current_data": {
                "total": len(cage_currents),
                "harsh_count": len(harsh_currents),
                "latest": cage_currents[-1] if cage_currents else None,
            },
            "inspections": {
                "total": len(related_inspects),
                "repair_count": len(need_repair),
                "latest": related_inspects[-1] if related_inspects else None,
            },
        }
        cage_entry["safety_assessment"] = (
            "高危" if harsh_currents and need_repair
            else "关注" if harsh_currents or need_repair
            else "正常"
        )
        result["cages"].append(cage_entry)

    result["summary"] = {
        "total_cages": len(cages),
        "high_risk_count": sum(1 for c in result["cages"] if c["safety_assessment"] == "高危"),
        "attention_count": sum(1 for c in result["cages"] if c["safety_assessment"] == "关注"),
        "normal_count": sum(1 for c in result["cages"] if c["safety_assessment"] == "正常"),
    }
    return result


# ========== 链路5: AI风险预测 → 水质+赤潮 ==========

def chain_ai_to_environment(predict_id: int | None = None) -> dict[str, Any]:
    """AI风险预测联动水质和赤潮数据，验证预测准确性。"""
    predicts = _rows("ai_risk_predict")
    wan_rows = _rows("water_quality")
    rt_rows = _rows("red_tide_monitor")

    if predict_id:
        predict = _find("ai_risk_predict", predict_id)
        if predict is None:
            return {"ok": False, "message": f"风险预测 {predict_id} 不存在"}
        predicts = [predict]

    result = {
        "ok": True,
        "chain": "AI风险预测→水质+赤潮",
        "predictions": [],
    }

    for predict in predicts:
        ranch_no = predict.get("牧场编号", "")
        wan_for_ranch = [w for w in wan_rows if w.get("牧场编号") == ranch_no]
        rt_for_ranch = [r for r in rt_rows if r.get("牧场编号") == ranch_no]

        predict_type = predict.get("预测类型", "")
        predict_risk = predict.get("风险等级", "")
        predict_status = predict.get("status", "")

        wan_abnormal = [w for w in wan_for_ranch if w.get("status") in ("指标异常", "已预警")]
        rt_warning = [r for r in rt_for_ranch if r.get("status") in ("赤潮预警",)]

        # 验证：如果预测了风险但实际指标正常，则为误报
        actual_risk = "是" if (wan_abnormal or rt_warning) else "否"
        predicted_risk = "是" if predict_risk in ("高", "中", "严重") else "否"

        predict_entry = {
            "predict_id": predict["id"],
            "predict_type": predict_type,
            "predicted_risk": predicted_risk,
            "actual_risk": actual_risk,
            "predict_status": predict_status,
            "water_quality_status": "异常" if wan_abnormal else "正常",
            "red_tide_status": "预警" if rt_warning else "正常",
        }
        predict_entry["accuracy"] = (
            "待验证" if predict_status == "已生成"
            else "准确" if predicted_risk == actual_risk
            else "偏差" if predicted_risk == "是" and actual_risk == "否"
            else "漏报"
        )
        result["predictions"].append(predict_entry)

    result["summary"] = {
        "total_predictions": len(predicts),
        "accurate_count": sum(1 for p in result["predictions"] if p.get("accuracy") == "准确"),
        "deviation_count": sum(1 for p in result["predictions"] if p.get("accuracy") == "偏差"),
        "missing_count": sum(1 for p in result["predictions"] if p.get("accuracy") == "漏报"),
        "unverified_count": sum(1 for p in result["predictions"] if p.get("accuracy") == "待验证"),
    }
    return result


# ========== 链路6: 水下摄像 → 网箱巡检 ==========

def chain_video_to_inspect(video_id: int | None = None) -> dict[str, Any]:
    """水下摄像数据关联网箱巡检记录，对比影像分析与人工巡检结论。"""
    videos = _rows("underwater_video")
    inspects = _rows("cage_inspect")

    if video_id:
        video = _find("underwater_video", video_id)
        if video is None:
            return {"ok": False, "message": f"影像记录 {video_id} 不存在"}
        videos = [video]

    result = {
        "ok": True,
        "chain": "水下摄像→网箱巡检",
        "videos": [],
    }

    for video in videos:
        ranch_no = video.get("牧场编号", "")
        cages = [c for c in _rows("cage_device") if c.get("牧场编号") == ranch_no]
        cage_nos = [c.get("设备编号", "") for c in cages]

        related_inspects = [i for i in inspects if i.get("网箱编号") in cage_nos]
        repair_inspects = [i for i in related_inspects if i.get("status") in ("需维修",)]

        video_entry = {
            "video_id": video["id"],
            "video_no": video.get("影像编号", ""),
            "depth": video.get("拍摄深度", ""),
            "location": video.get("拍摄位置", ""),
            "video_status": video.get("status", ""),
            "related_cages": cage_nos,
            "inspections": {
                "total": len(related_inspects),
                "repair_count": len(repair_inspects),
                "latest": related_inspects[-1] if related_inspects else None,
            },
        }
        video_entry["correlation_result"] = (
            "待巡检" if not related_inspects
            else "需维修" if repair_inspects
            else "巡检正常"
        )
        result["videos"].append(video_entry)

    result["summary"] = {
        "total_videos": len(videos),
        "with_repairs": sum(1 for v in result["videos"] if v["correlation_result"] == "需维修"),
        "normal_count": sum(1 for v in result["videos"] if v["correlation_result"] == "巡检正常"),
        "uninspected_count": sum(1 for v in result["videos"] if v["correlation_result"] == "待巡检"),
    }
    return result


# ========== 链路7: 生长数据 → 收获计划 ==========

def chain_growth_to_harvest(growth_id: int | None = None) -> dict[str, Any]:
    """生长数据关联收获计划，判断是否达到上市规格后生成收获建议。"""
    growth_rows = _rows("growth_data")
    harvests = _rows("harvest_plan")

    if growth_id:
        growth = _find("growth_data", growth_id)
        if growth is None:
            return {"ok": False, "message": f"生长记录 {growth_id} 不存在"}
        growth_rows = [growth]

    result = {
        "ok": True,
        "chain": "生长数据→收获计划",
        "growth_records": [],
    }

    for growth in growth_rows:
        ranch_no = growth.get("牧场编号", "")
        related_harvests = [h for h in harvests if h.get("牧场编号") == ranch_no]

        avg_length = growth.get("平均体长", "")
        avg_weight = growth.get("平均体重", "")
        survival = growth.get("成活率", "")
        growth_status = growth.get("status", "")

        # 简单判断：如果生长正常且有收获计划则准备上市
        has_active_harvest = any(h.get("status") in ("已确认", "收获中") for h in related_harvests)

        growth_entry = {
            "growth_id": growth["id"],
            "avg_length": avg_length,
            "avg_weight": avg_weight,
            "survival_rate": survival,
            "growth_status": growth_status,
            "harvest_plans": {
                "total": len(related_harvests),
                "active_count": sum(1 for h in related_harvests if h.get("status") in ("已确认", "收获中")),
                "completed_count": sum(1 for h in related_harvests if h.get("status") == "已收完"),
                "latest": related_harvests[-1] if related_harvests else None,
            },
        }
        growth_entry["harvest_readiness"] = (
            "已可收获" if (growth_status == "生长正常" and has_active_harvest)
            else "可计划" if growth_status == "生长正常"
            else "等待达标" if growth_status == "生长缓慢"
            else "待采样"
        )
        result["growth_records"].append(growth_entry)

    result["summary"] = {
        "total_growth": len(growth_rows),
        "ready_count": sum(1 for g in result["growth_records"] if g["harvest_readiness"] == "已可收获"),
        "plannable_count": sum(1 for g in result["growth_records"] if g["harvest_readiness"] == "可计划"),
        "waiting_count": sum(1 for g in result["growth_records"] if g["harvest_readiness"] in ("等待达标", "待采样")),
    }
    return result


# ========== 链路8: 饵料供应 → 投喂计划 ==========

def chain_bait_to_feed(supply_id: int | None = None) -> dict[str, Any]:
    """饵料供应情况联动投喂计划，计算备用量是否满足计划用量。"""
    supplies = _rows("bait_supply")
    plans = _rows("feed_plan")

    if supply_id:
        supply = _find("bait_supply", supply_id)
        if supply is None:
            return {"ok": False, "message": f"饵料供应 {supply_id} 不存在"}
        supplies = [supply]

    result = {
        "ok": True,
        "chain": "饵料供应→投喂计划",
        "supplies": [],
    }

    for supply in supplies:
        bait_type = supply.get("饵料类型", "")
        stock = supply.get("现有数量", 0)
        supply_status = supply.get("status", "")

        # 找到使用同类型饵料的投喂计划
        related_plans = [p for p in plans if p.get("饲料类型") == bait_type]

        active_plans = [p for p in related_plans if p.get("status") in ("已发布", "执行中")]

        total_planned = 0
        for p in active_plans:
            amt = str(p.get("计划用量", "0"))
            total_planned += float(amt) if amt.replace(".", "").isdigit() else 0

        supply_entry = {
            "supply_id": supply["id"],
            "bait_type": bait_type,
            "stock": stock,
            "expiry_date": supply.get("保质日期", ""),
            "supply_status": supply_status,
            "feed_plans": {
                "total": len(related_plans),
                "active_count": len(active_plans),
                "total_planned_amount": total_planned,
                "latest": related_plans[-1] if related_plans else None,
            },
        }

        if supply_status == "已过期":
            supply_entry["stock_sufficiency"] = "已过期"
        elif not active_plans:
            supply_entry["stock_sufficiency"] = "无计划"
        elif isinstance(stock, (int, float)) and total_planned > 0:
            supply_entry["stock_sufficiency"] = "充足" if stock >= total_planned else "不足"
        else:
            supply_entry["stock_sufficiency"] = "待评估"

        result["supplies"].append(supply_entry)

    result["summary"] = {
        "total_supplies": len(supplies),
        "sufficient_count": sum(1 for s in result["supplies"] if s["stock_sufficiency"] == "充足"),
        "insufficient_count": sum(1 for s in result["supplies"] if s["stock_sufficiency"] == "不足"),
        "no_plan_count": sum(1 for s in result["supplies"] if s["stock_sufficiency"] == "无计划"),
    }
    return result


# ========== 链路9: 传感器 → 水质+海流 ==========

def chain_sensor_to_environment(sensor_id: int | None = None) -> dict[str, Any]:
    """传感器状态联动水质监测和海流数据，判断数据采集链路是否正常。"""
    sensors = _rows("submarine_sensor")
    wan_rows = _rows("water_quality")
    currents = _rows("current_data")

    if sensor_id:
        sensor = _find("submarine_sensor", sensor_id)
        if sensor is None:
            return {"ok": False, "message": f"传感器 {sensor_id} 不存在"}
        sensors = [sensor]

    result = {
        "ok": True,
        "chain": "传感器→水质+海流",
        "sensors": [],
    }

    for sensor in sensors:
        ranch_no = sensor.get("牧场编号", "")
        sensor_type = sensor.get("传感器类型", "")

        wan_for_ranch = [w for w in wan_rows if w.get("牧场编号") == ranch_no]
        curr_for_ranch = [c for c in currents if c.get("牧场编号") == ranch_no]

        sensor_entry = {
            "sensor_id": sensor["id"],
            "sensor_no": sensor.get("传感器编号", ""),
            "sensor_type": sensor_type,
            "depth": sensor.get("部署深度", ""),
            "battery": sensor.get("电池电量", ""),
            "signal": sensor.get("信号状态", ""),
            "sensor_status": sensor.get("status", ""),
            "water_quality": {
                "total": len(wan_for_ranch),
                "latest": wan_for_ranch[-1] if wan_for_ranch else None,
            },
            "current_data": {
                "total": len(curr_for_ranch),
                "latest": curr_for_ranch[-1] if curr_for_ranch else None,
            },
        }
        sensor_entry["data_collection_status"] = (
            "正常采集" if (wan_for_ranch and curr_for_ranch and sensor.get("status") == "运行中")
            else "部分中断" if (wan_for_ranch or curr_for_ranch)
            else "未采集" if sensor.get("status") == "运行中"
            else "设备离线"
        )
        result["sensors"].append(sensor_entry)

    result["summary"] = {
        "total_sensors": len(sensors),
        "active_count": sum(1 for s in result["sensors"] if s["data_collection_status"] == "正常采集"),
        "partial_count": sum(1 for s in result["sensors"] if s["data_collection_status"] == "部分中断"),
        "offline_count": sum(1 for s in result["sensors"] if s["data_collection_status"] in ("未采集", "设备离线")),
    }
    return result


# ========== 链路10: 环境日志 → 牧场 ==========

def chain_log_to_ranch(log_id: int | None = None) -> dict[str, Any]:
    """环境日志关联牧场档案，按牧场汇总日志及审核状态。"""
    logs = _rows("environmental_log")
    ranches = _rows("ranch_register")

    if log_id:
        log = _find("environmental_log", log_id)
        if log is None:
            return {"ok": False, "message": f"环境日志 {log_id} 不存在"}
        logs = [log]

    result = {
        "ok": True,
        "chain": "环境日志→牧场",
        "ranches": [],
    }

    # 按牧场编号汇总
    from collections import defaultdict

    ranch_logs: dict[str, list[dict]] = defaultdict(list)
    for log in logs:
        ranch_logs[log.get("牧场编号", "")].append(log)

    for ranch in ranches:
        ranch_no = ranch.get("牧场编号", "")
        related_logs = ranch_logs.get(ranch_no, [])

        draft_logs = [l for l in related_logs if l.get("status") == "草稿"]
        pending_review = [l for l in related_logs if l.get("status") == "已记录"]
        reviewed = [l for l in related_logs if l.get("status") == "已审核"]

        ranch_entry = {
            "ranch_id": ranch["id"],
            "ranch_name": ranch.get("牧场名称", ""),
            "ranch_status": ranch.get("status", ""),
            "logs": {
                "total": len(related_logs),
                "draft_count": len(draft_logs),
                "pending_review_count": len(pending_review),
                "reviewed_count": len(reviewed),
                "latest": related_logs[-1] if related_logs else None,
            },
        }
        ranch_entry["log_completeness"] = (
            "完善" if (reviewed and not pending_review and not draft_logs)
            else "待审核" if pending_review
            else "待补充" if draft_logs
            else "无日志"
        )
        result["ranches"].append(ranch_entry)

    result["summary"] = {
        "total_ranches": len(ranches),
        "complete_count": sum(1 for r in result["ranches"] if r["log_completeness"] == "完善"),
        "pending_review_count": sum(1 for r in result["ranches"] if r["log_completeness"] == "待审核"),
        "draft_count": sum(1 for r in result["ranches"] if r["log_completeness"] == "待补充"),
        "no_log_count": sum(1 for r in result["ranches"] if r["log_completeness"] == "无日志"),
    }
    return result


# ========== 全链路概览 ==========

def overview_all_chains() -> dict[str, Any]:
    """汇总全部10条跨模块链路的概览数据。"""
    return {
        "ok": True,
        "chains": [
            {"id": "chain_1", "name": "水质→牧场→赤潮", "endpoint": "/api/cross/water-redtide", **chain_water_to_redtide()["summary"]},
            {"id": "chain_2", "name": "投喂→生长", "endpoint": "/api/cross/feed-growth", **chain_feed_to_growth()["summary"]},
            {"id": "chain_3", "name": "病害→用药", "endpoint": "/api/cross/disease-medicine", **chain_disease_to_medicine()["summary"]},
            {"id": "chain_4", "name": "海流→网箱→巡检", "endpoint": "/api/cross/current-inspect", **chain_current_to_inspect()["summary"]},
            {"id": "chain_5", "name": "AI→环境", "endpoint": "/api/cross/ai-environment", **chain_ai_to_environment()["summary"]},
            {"id": "chain_6", "name": "水下摄像→巡检", "endpoint": "/api/cross/video-inspect", **chain_video_to_inspect()["summary"]},
            {"id": "chain_7", "name": "生长→收获", "endpoint": "/api/cross/growth-harvest", **chain_growth_to_harvest()["summary"]},
            {"id": "chain_8", "name": "饵料→投喂", "endpoint": "/api/cross/bait-feed", **chain_bait_to_feed()["summary"]},
            {"id": "chain_9", "name": "传感器→环境", "endpoint": "/api/cross/sensor-environment", **chain_sensor_to_environment()["summary"]},
            {"id": "chain_10", "name": "日志→牧场", "endpoint": "/api/cross/log-ranch", **chain_log_to_ranch()["summary"]},
        ],
    }