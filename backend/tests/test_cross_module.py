"""跨模块业务链路测试：验证10条跨模块联动查询链路是否正确。"""
import json
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.store import store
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


class TestCrossModule(unittest.TestCase):
    """跨模块业务链路单元测试。"""

    def test_chain_1_water_to_redtide(self):
        """链路1: 水质数据→牧场→赤潮监测。"""
        result = chain_water_to_redtide()
        self.assertTrue(result["ok"])
        self.assertEqual(result["chain"], "水质数据→牧场→赤潮监测")
        self.assertIn("ranches", result)
        self.assertIn("summary", result)
        summary = result["summary"]
        self.assertIn("total_ranches", summary)
        # 用存在的牧场id试试单牧场
        if result["ranches"]:
            ranch_id = result["ranches"][0]["ranch_id"]
            single = chain_water_to_redtide(ranch_id=ranch_id)
            self.assertTrue(single["ok"])
            self.assertIn("ranch", single)

        # 不存在的牧场
        bad = chain_water_to_redtide(ranch_id=99999)
        self.assertFalse(bad["ok"])

    def test_chain_2_feed_to_growth(self):
        """链路2: 投喂计划→投喂记录→生长数据。"""
        result = chain_feed_to_growth()
        self.assertTrue(result["ok"])
        self.assertIn("plans", result)
        self.assertIn("summary", result)

        # 不存在的计划
        bad = chain_feed_to_growth(plan_id=99999)
        self.assertFalse(bad["ok"])

    def test_chain_3_disease_to_medicine(self):
        """链路3: 病害记录→用药管理。"""
        result = chain_disease_to_medicine()
        self.assertTrue(result["ok"])
        self.assertIn("diseases", result)
        for d in result["diseases"]:
            self.assertIn("treatment_closure", d)

    def test_chain_4_current_to_inspect(self):
        """链路4: 海流数据→网箱设备→网箱巡检。"""
        result = chain_current_to_inspect()
        self.assertTrue(result["ok"])
        self.assertIn("cages", result)

    def test_chain_5_ai_to_environment(self):
        """链路5: AI风险预测→水质+赤潮。"""
        result = chain_ai_to_environment()
        self.assertTrue(result["ok"])
        self.assertIn("predictions", result)
        for p in result["predictions"]:
            self.assertIn("accuracy", p)

    def test_chain_6_video_to_inspect(self):
        """链路6: 水下摄像→网箱巡检。"""
        result = chain_video_to_inspect()
        self.assertTrue(result["ok"])
        self.assertIn("videos", result)
        for v in result["videos"]:
            self.assertIn("correlation_result", v)

    def test_chain_7_growth_to_harvest(self):
        """链路7: 生长数据→收获计划。"""
        result = chain_growth_to_harvest()
        self.assertTrue(result["ok"])
        self.assertIn("growth_records", result)
        for g in result["growth_records"]:
            self.assertIn("harvest_readiness", g)

    def test_chain_8_bait_to_feed(self):
        """链路8: 饵料供应→投喂计划。"""
        result = chain_bait_to_feed()
        self.assertTrue(result["ok"])
        self.assertIn("supplies", result)
        for s in result["supplies"]:
            self.assertIn("stock_sufficiency", s)

    def test_chain_9_sensor_to_environment(self):
        """链路9: 传感器→水质+海流。"""
        result = chain_sensor_to_environment()
        self.assertTrue(result["ok"])
        self.assertIn("sensors", result)
        for s in result["sensors"]:
            self.assertIn("data_collection_status", s)

    def test_chain_10_log_to_ranch(self):
        """链路10: 环境日志→牧场。"""
        result = chain_log_to_ranch()
        self.assertTrue(result["ok"])
        self.assertIn("ranches", result)
        for r in result["ranches"]:
            self.assertIn("log_completeness", r)

    def test_overview_all_chains(self):
        """全链路概览。"""
        result = overview_all_chains()
        self.assertTrue(result["ok"])
        self.assertEqual(len(result["chains"]), 10)
        seen_names = [c["name"] for c in result["chains"]]
        self.assertIn("水质→牧场→赤潮", seen_names)
        self.assertIn("投喂→生长", seen_names)
        self.assertIn("病害→用药", seen_names)
        self.assertIn("海流→网箱→巡检", seen_names)
        self.assertIn("AI→环境", seen_names)
        self.assertIn("水下摄像→巡检", seen_names)
        self.assertIn("生长→收获", seen_names)
        self.assertIn("饵料→投喂", seen_names)
        self.assertIn("传感器→环境", seen_names)
        self.assertIn("日志→牧场", seen_names)


class TestCrossModuleWithData(unittest.TestCase):
    """先创建关联数据，再测试跨模块链路。"""

    @classmethod
    def setUpClass(cls):
        cls._seed_linked_data()

    @classmethod
    def _seed_linked_data(cls):
        from app.services import service_for

        # 创建一个完整的业务链路数据
        ranch_svc = service_for("ranch_register")
        ranch_svc.create_entry({
            "牧场编号": "CROSS-001", "牧场名称": "连锁测试牧场",
            "海域面积": "300亩", "养殖品种": "鲈鱼",
            "投苗日期": "2026-09-01", "经纬度范围": "E121,N29",
            "负责人": "链路测试员", "备注说明": "跨模块测试用例",
        })

        # 水质数据
        wq_svc = service_for("water_quality")
        wq, _ = wq_svc.create_entry({
            "记录编号": "CROSS-WQ-001", "牧场编号": "CROSS-001",
            "水温": "26.5", "盐度": "31", "溶解氧": "5.2",
            "pH值": "7.8", "氨氮": "0.08", "采集时间": "2026-11-01",
        })
        wq_svc.run_action(wq["id"], "发布预警")

        # 赤潮
        rt_svc = service_for("red_tide_monitor")
        rt_svc.create_entry({
            "记录编号": "CROSS-RT-001", "牧场编号": "CROSS-001",
            "叶绿素浓度": "25μg/L", "藻类密度": "高",
            "赤潮等级": "三级", "影响范围": "10km²",
            "监测人": "链路测试员", "监测时间": "2026-11-01",
        })

        # 病害
        dis_svc = service_for("disease_record")
        dis_svc.create_entry({
            "记录编号": "CROSS-DIS-001", "牧场编号": "CROSS-001",
            "病害类型": "白点病", "感染率": "10%",
            "症状描述": "体表白点", "处置措施": "消毒",
            "记录人": "链路测试员", "记录日期": "2026-11-01",
        })

        # 生长数据
        g_svc = service_for("growth_data")
        g_svc.create_entry({
            "记录编号": "CROSS-GROW-001", "牧场编号": "CROSS-001",
            "平均体长": "30cm", "平均体重": "400g",
            "成活率": "95%", "取样数量": 30,
            "记录人": "链路测试员", "记录日期": "2026-11-01",
        })

        # 获取牧场ID用于单牧场查询
        rows = store.rows("ranch_register")
        for row in rows:
            if row.get("牧场编号") == "CROSS-001":
                cls.ranch_id = row["id"]
                break

    def test_ranch_specific_chain(self):
        """单牧场链路查询应返回牧场级别的信息。"""
        if not hasattr(self.__class__, 'ranch_id'):
            self.skipTest("没有找到CROSS-001牧场")

        result = chain_water_to_redtide(ranch_id=self.__class__.ranch_id)
        self.assertTrue(result["ok"])
        self.assertIn("recommendation", result)
        self.assertIn("ranch", result)


if __name__ == "__main__":
    unittest.main()