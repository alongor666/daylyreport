#!/usr/bin/env python3
"""Isolated synthetic-data smoke tests for backend/data_processor.py.

Uses temporary synthetic CSV/JSON fixtures only; never reads real business data.
"""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "backend"))

from data_processor import DataProcessor  # noqa: E402


class TestDataProcessorSynthetic(unittest.TestCase):
    """Verify core DataProcessor contracts documented in AGENTS.md using synthetic data."""

    def _build_processor_with_synthetic_data(self, tmpdir: Path) -> DataProcessor:
        mapping = {
            "100001测试甲": {"三级机构": "测试一中支", "四级机构": "测试一中支", "团队简称": "测试一部"},
            "100002测试乙": {"三级机构": "测试二中支", "四级机构": "测试二中支", "团队简称": "测试二部"},
            # Deliberate duplicate name conflict across institutions
            "100003测试甲": {"三级机构": "测试二中支", "四级机构": "测试二中支", "团队简称": "测试二部"},
        }
        mapping_path = tmpdir / "synthetic_staff_mapping.json"
        mapping_path.write_text(json.dumps(mapping, ensure_ascii=False), encoding="utf-8")

        rows = [
            {
                "刷新时间": "2025-11-10 10:00:00",
                "投保确认时间": "2025-11-10",
                "保单号": "SYN-001",
                "三级机构": "测试一中支",
                "业务员": "100001测试甲",
                "签单/批改保费": 10000.0,
                "签单数量": 1,
                "手续费含税": 1000.0,
                "批单类型": "",
                "终端来源": "0110融合销售",
                "是否新能源": "是",
                "是否过户车": "否",
                "险种名称": "商业险",
                "险别组合": "主全",
                "是否异地车": "否",
                "是否续保": "新保",
                "车险新业务分类": "清亏业务",
                "客户类别3": "家用车",
                "险种大类": "商业",
                "吨位分段": "",
            },
            {
                "刷新时间": "2025-11-10 10:00:00",
                "投保确认时间": "2025-11-10",
                "保单号": "SYN-002",
                "三级机构": "测试二中支",
                "业务员": "100002测试乙",
                "签单/批改保费": 30000.0,
                "签单数量": 3,
                "手续费含税": 2000.0,
                "批单类型": "",
                "终端来源": "传统渠道",
                "是否新能源": "否",
                "是否过户车": "是",
                "险种名称": "交强险",
                "险别组合": "单交",
                "是否异地车": "是",
                "是否续保": "续保",
                "车险新业务分类": "目标业务",
                "客户类别3": "货车",
                "险种大类": "交强",
                "吨位分段": "2吨以下",
            },
            # Duplicate policy number to test keep='first' mapping dedup
            {
                "刷新时间": "2025-11-03 10:00:00",
                "投保确认时间": "2025-11-03",
                "保单号": "SYN-002",
                "三级机构": "测试二中支",
                "业务员": "100002测试乙",
                "签单/批改保费": 20000.0,
                "签单数量": 2,
                "手续费含税": 1500.0,
                "批单类型": "",
                "终端来源": "传统渠道",
                "是否新能源": "否",
                "是否过户车": "否",
                "险种名称": "交强险",
                "险别组合": "单交",
                "是否异地车": "否",
                "是否续保": "转保",
                "车险新业务分类": "目标业务",
                "客户类别3": "货车",
                "险种大类": "交强",
                "吨位分段": "2吨以下",
            },
        ]
        csv_path = tmpdir / "synthetic_merged.csv"
        pd.DataFrame(rows).to_csv(csv_path, index=False, encoding="utf-8-sig")

        processor = DataProcessor.__new__(DataProcessor)
        processor.data_dir = tmpdir / "data"
        processor.data_dir.mkdir(exist_ok=True)
        processor.staff_mapping_file = mapping_path
        processor.merged_csv = csv_path
        processor.staff_mapping = processor._load_staff_mapping()
        return processor

    def test_kpi_windows_ratios_and_staff_name_filter(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            processor = self._build_processor_with_synthetic_data(Path(tmp))

            # 1. Policy mapping & conflict detection
            pm = processor.get_policy_mapping()
            self.assertEqual(len(pm["policy_to_staff"]), 2)
            self.assertIn("测试甲", pm["conflicts"])

            # 2. KPI windows & dual-metric ratios on anchor date 2025-11-10
            kpi = processor.get_kpi_windows(date="2025-11-10", filters={})
            self.assertIsNotNone(kpi)
            self.assertAlmostEqual(kpi["premium"]["day"], 40000.0)
            self.assertEqual(kpi["policy_count"]["day"], 4)
            # Telesales: 10000 / 40000 = 0.25 (premium), 1 / 4 = 0.25 (count)
            self.assertAlmostEqual(kpi["ratios"]["telesales"]["premium"]["day"], 0.25)
            self.assertAlmostEqual(kpi["ratios"]["telesales"]["count"]["day"], 0.25)
            # Single mandatory: 30000 / 40000 = 0.75 (premium), 3 / 4 = 0.75 (count)
            self.assertAlmostEqual(kpi["ratios"]["single_mandatory"]["premium"]["day"], 0.75)
            self.assertAlmostEqual(kpi["ratios"]["single_mandatory"]["count"]["day"], 0.75)
            # New policy: 10000 / 40000 = 0.25
            self.assertAlmostEqual(kpi["ratios"]["new_policy"]["premium"]["day"], 0.25)
            # Loss business: 10000 / 40000 = 0.25
            self.assertAlmostEqual(kpi["ratios"]["loss_business"]["premium"]["day"], 0.25)

            # 3. Chinese-only staff name filter compatibility
            kpi_staff = processor.get_kpi_windows(date="2025-11-10", filters={"业务员": "测试乙"})
            self.assertAlmostEqual(kpi_staff["premium"]["day"], 30000.0)

            # 4. Zero-denominator filter returns safe 0.0 ratios in [0, 1]
            kpi_empty = processor.get_kpi_windows(date="2025-11-10", filters={"三级机构": "不存在机构"})
            self.assertEqual(kpi_empty["premium"]["day"], 0.0)
            for key, ratio_obj in kpi_empty["ratios"].items():
                self.assertEqual(ratio_obj["premium"]["day"], 0.0, msg=f"ratio {key} premium day")
                self.assertEqual(ratio_obj["count"]["day"], 0.0, msg=f"ratio {key} count day")

            # 5. Week comparison keeps internal D / D-7 / D-14 semantic labels
            wc = processor.get_week_comparison(metric="premium", filters={}, anchor_date="2025-11-10")
            self.assertIsNotNone(wc)
            self.assertEqual(len(wc["series"]), 3)


if __name__ == "__main__":
    unittest.main()
