"""领域服务测试：逐模块验证登记、查询、动作等CRUD操作。"""
import json
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.store import store
from app.services import service_for


class TestServices(unittest.TestCase):
    """测试所有模块的CRUD基本操作。"""

    def test_store_has_all_modules(self):
        """验证所有20个模块都已在种子数据中存在。"""
        names = store.module_names()
        self.assertEqual(len(names), 20)
        expected = [
            "ranch_register", "water_quality", "red_tide_monitor",
            "feed_plan", "feed_record", "growth_data",
            "disease_record", "medicine_use", "current_data",
            "cage_device", "cage_inspect", "harvest_plan",
            "underwater_video", "ocean_condition", "ai_risk_predict",
            "oxygen_aerator", "bait_supply", "plankton_survey",
            "submarine_sensor", "environmental_log",
        ]
        for mod in expected:
            self.assertIn(mod, names, f"模块 {mod} 应该存在")

    def test_ranch_register_crud(self):
        """牧场档案: 登记 → 查看 → 建档 → 休养 → 退养。"""
        svc = service_for("ranch_register")
        self.assertIsNotNone(svc)

        # 列表
        items, total = svc.list_entries(page=1, size=20)
        self.assertGreaterEqual(total, 3)

        # 创建
        entry, missing = svc.create_entry({
            "牧场编号": "TEST-R001", "牧场名称": "测试牧场", "海域面积": "500亩",
            "养殖品种": "大黄鱼", "投苗日期": "2026-10-01",
            "经纬度范围": "E121.5,N29.8", "负责人": "张三", "备注说明": "测试",
        })
        self.assertIsNotNone(entry)
        self.assertEqual(entry["status"], "待建档")

        # 获取
        fetched = svc.get_entry(entry["id"])
        self.assertIsNotNone(fetched)
        self.assertEqual(fetched["牧场名称"], "测试牧场")

        # 动作为确认建档
        updated, msg = svc.run_action(entry["id"], "确认建档")
        self.assertIsNotNone(updated)
        self.assertEqual(updated["status"], "养殖中")

        # 进入休养
        updated, msg = svc.run_action(entry["id"], "进入休养")
        self.assertEqual(updated["status"], "休养期")

        # 退养归档
        updated, msg = svc.run_action(entry["id"], "退养归档")
        self.assertEqual(updated["status"], "已退养")

    def test_water_quality_crud(self):
        """水质监测: 登记 → 确认正常 → 发布预警 → 解除预警。"""
        svc = service_for("water_quality")
        entry, _ = svc.create_entry({
            "记录编号": "WQ-TEST-001", "牧场编号": "WQ-TEST", "水温": "24.5",
            "盐度": "30.2", "溶解氧": "6.8", "pH值": "8.1",
            "氨氮": "0.02", "采集时间": "2026-10-01 08:00",
        })
        self.assertEqual(entry["status"], "已采集")

        entry, _ = svc.run_action(entry["id"], "确认正常")
        self.assertEqual(entry["status"], "水质正常")

        entry, _ = svc.run_action(entry["id"], "发布预警")
        self.assertEqual(entry["status"], "指标异常")

        entry, _ = svc.run_action(entry["id"], "解除预警")
        self.assertEqual(entry["status"], "已预警")

    def test_feed_plan_and_record(self):
        """投喂计划与记录: 编制→发布→执行→投喂→摄食。"""
        plan_svc = service_for("feed_plan")
        rec_svc = service_for("feed_record")

        plan, _ = plan_svc.create_entry({
            "计划编号": "PLAN-TEST", "牧场编号": "PLAN-TEST", "饲料类型": "配合饲料",
            "计划用量": "100", "投喂频次": "2次/天", "编制人": "李四",
            "编制日期": "2026-10-01", "备注说明": "测试",
        })
        self.assertEqual(plan["status"], "编制中")

        plan, _ = plan_svc.run_action(plan["id"], "发布计划")
        self.assertEqual(plan["status"], "已发布")

        plan, _ = plan_svc.run_action(plan["id"], "开始执行")
        self.assertEqual(plan["status"], "执行中")

        # 投喂记录关联计划
        rec, _ = rec_svc.create_entry({
            "记录编号": "REC-TEST", "计划编号": "PLAN-TEST", "实际用量": "95",
            "投喂时间": "2026-10-02 08:00", "摄食情况": "良好",
            "残饵量": "少量", "记录人": "王五", "备注说明": "测试",
        })
        self.assertEqual(rec["status"], "已投喂")

        rec, _ = rec_svc.run_action(rec["id"], "确认正常")
        self.assertEqual(rec["status"], "摄食正常")

    def test_disease_to_medicine(self):
        """病害→用药: 发现→诊断→用药→康复→休药期→可上市。"""
        disease_svc = service_for("disease_record")
        med_svc = service_for("medicine_use")

        disease, _ = disease_svc.create_entry({
            "记录编号": "DIS-TEST", "牧场编号": "DIS-TEST", "病害类型": "弧菌病",
            "感染率": "15%", "症状描述": "体表溃烂", "处置措施": "隔离治疗",
            "记录人": "赵六", "记录日期": "2026-10-01",
        })
        self.assertEqual(disease["status"], "已发现")

        disease, _ = disease_svc.run_action(disease["id"], "开始诊断")
        self.assertEqual(disease["status"], "诊断中")

        disease, _ = disease_svc.run_action(disease["id"], "用药治疗")
        self.assertEqual(disease["status"], "用药中")

        med, _ = med_svc.create_entry({
            "记录编号": "MED-TEST", "病害编号": str(disease["id"]),
            "药品名称": "盐酸土霉素", "用药剂量": "100mg/kg",
            "用药方式": "拌料投喂", "休药期": "30天",
            "用药人": "赵六", "用药日期": "2026-10-02",
        })
        self.assertEqual(med["status"], "已用药")

        med, _ = med_svc.run_action(med["id"], "确认用药")
        self.assertEqual(med["status"], "休药期中")

        med, _ = med_svc.run_action(med["id"], "标记休药")
        self.assertEqual(med["status"], "休药期满")

        med, _ = med_svc.run_action(med["id"], "期满确认")
        self.assertEqual(med["status"], "可上市")

        disease, _ = disease_svc.run_action(disease["id"], "确认康复")
        self.assertEqual(disease["status"], "已康复")

    def test_current_data_to_cage_inspect(self):
        """海流→网箱→巡检链路。"""
        cur_svc = service_for("current_data")
        cage_svc = service_for("cage_device")
        insp_svc = service_for("cage_inspect")

        cage, _ = cage_svc.create_entry({
            "设备编号": "CAGE-TEST", "牧场编号": "CAGE-TEST",
            "网箱规格": "直径20m", "网衣材质": "PE聚乙烯",
            "锚固方式": "重力锚", "安装日期": "2026-09-01",
            "巡检人": "钱七", "备注说明": "测试",
        })
        self.assertEqual(cage["status"], "待安装")

        cage, _ = cage_svc.run_action(cage["id"], "确认安装")
        self.assertEqual(cage["status"], "运行中")

        cur, _ = cur_svc.create_entry({
            "记录编号": "CUR-TEST", "牧场编号": "CAGE-TEST",
            "流速": "1.5m/s", "流向": "东北", "浪高": "2.0m",
            "水温层": "表层22°C", "采集时间": "2026-10-01",
            "数据来源": "浮标传感器",
        })
        self.assertEqual(cur["status"], "已采集")

        cur, _ = cur_svc.run_action(cur["id"], "确认正常")
        self.assertEqual(cur["status"], "海况正常")

        insp, _ = insp_svc.create_entry({
            "巡检编号": "INSP-TEST", "网箱编号": "CAGE-TEST",
            "网衣破损": "无", "浮架状态": "正常",
            "锚固检查": "正常", "附着物": "少量",
            "巡检人": "钱七", "巡检日期": "2026-10-02",
        })
        self.assertEqual(insp["status"], "待巡检")

        insp, _ = insp_svc.run_action(insp["id"], "提交巡检")
        self.assertEqual(insp["status"], "巡检正常")

    def test_growth_to_harvest(self):
        """生长数据→收获计划。"""
        g_svc = service_for("growth_data")
        h_svc = service_for("harvest_plan")

        g, _ = g_svc.create_entry({
            "记录编号": "GROW-TEST", "牧场编号": "GROW-TEST",
            "平均体长": "35cm", "平均体重": "500g",
            "成活率": "92%", "取样数量": 50,
            "记录人": "孙八", "记录日期": "2026-10-01",
        })
        self.assertEqual(g["status"], "已采样")

        g, _ = g_svc.run_action(g["id"], "确认正常")
        self.assertEqual(g["status"], "生长正常")

        h, _ = h_svc.create_entry({
            "计划编号": "HARV-TEST", "牧场编号": "GROW-TEST",
            "计划产量": "10000kg", "规格要求": "500g以上",
            "上市时间": "2026-12-01", "销售渠道": "批发市场",
            "编制人": "孙八", "编制日期": "2026-10-02",
        })
        self.assertEqual(h["status"], "编制中")

        h, _ = h_svc.run_action(h["id"], "确认计划")
        self.assertEqual(h["status"], "已确认")

        h, _ = h_svc.run_action(h["id"], "开始收获")
        self.assertEqual(h["status"], "收获中")

        h, _ = h_svc.run_action(h["id"], "收获完成")
        self.assertEqual(h["status"], "已收完")

    def test_ai_risk_predict(self):
        """AI风险预测生命周期。"""
        svc = service_for("ai_risk_predict")
        entry, _ = svc.create_entry({
            "预测编号": "AI-TEST", "牧场编号": "AI-TEST",
            "预测类型": "赤潮风险", "风险等级": "高",
            "发生概率": "78%", "预测模型": "LSTM-海洋",
            "分析人": "AI系统", "预测时间": "2026-10-01",
        })
        self.assertEqual(entry["status"], "已生成")

        entry, _ = svc.run_action(entry["id"], "审核预测")
        self.assertEqual(entry["status"], "已审核")

        entry, _ = svc.run_action(entry["id"], "发布预警")
        self.assertEqual(entry["status"], "预警发布")

        entry, _ = svc.run_action(entry["id"], "解除预警")
        self.assertEqual(entry["status"], "已解除")

    def test_keyword_search(self):
        """关键词搜索。"""
        svc = service_for("environmental_log")
        items, total = svc.list_entries(keyword="ENVI", page=1, size=20)
        self.assertGreater(total, 0)

        # 搜索不存在的关键词
        items, total = svc.list_entries(keyword="XYZNOTFOUND", page=1, size=20)
        self.assertEqual(total, 0)

    def test_status_filter(self):
        """状态过滤。"""
        svc = service_for("water_quality")
        items, total = svc.list_entries(status="已采集", page=1, size=20)
        for item in items:
            self.assertEqual(item["status"], "已采集")

    def test_export(self):
        """导出测试：验证 list_entries 大范围查询正常。"""
        svc = service_for("ranch_register")
        items, total = svc.list_entries(page=1, size=1000000)
        self.assertGreater(total, 0)

    def test_domain_snapshot(self):
        """domain_snapshot 测试。"""
        for key in ["ranch_register", "water_quality", "disease_record"]:
            svc = service_for(key)
            snap = svc.domain_snapshot()
            self.assertIn("module", snap)
            self.assertIn("count", snap)
            self.assertIn("by_status", snap)

    def test_pagination(self):
        """分页测试。"""
        svc = service_for("ranch_register")
        page1, total = svc.list_entries(page=1, size=2)
        self.assertLessEqual(len(page1), 2)
        page2, _ = svc.list_entries(page=2, size=2)
        self.assertNotEqual(page1, page2)

    def test_missing_required(self):
        """缺少必填字段应返回missing列表。"""
        svc = service_for("ranch_register")
        entry, missing = svc.create_entry({"牧场编号": "MISS"})
        self.assertIsNone(entry)
        self.assertTrue(len(missing) > 0)

    def test_invalid_action(self):
        """无效动作。"""
        svc = service_for("ranch_register")
        entry, msg = svc.run_action(1, "不存在的动作")
        self.assertIsNone(entry)
        self.assertIn("不属于", msg)

    def test_nonexistent_module(self):
        """不存在的模块返回None。"""
        svc = service_for("nonexistent_module")
        self.assertIsNone(svc)


if __name__ == "__main__":
    unittest.main()