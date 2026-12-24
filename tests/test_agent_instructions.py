#!/usr/bin/env python3
"""Isolated unit tests for Agent instruction auditing and positive/negative scenarios.

Uses stdlib unittest and temporary directories only; never touches real business data.
"""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import audit_agent_instructions as auditor  # noqa: E402


class TestLiveRepositoryInstructions(unittest.TestCase):
    """Verify the actual repository passes all static instruction & skill checks."""

    def test_live_repo_has_zero_instruction_errors(self) -> None:
        report = auditor.audit_repository(REPO_ROOT)
        self.assertTrue(
            report["passed"],
            msg=f"Repository instruction audit failed:\n" + "\n".join(report["errors"]),
        )
        self.assertEqual(report["active_skill_count"], 16)
        self.assertGreaterEqual(len(report["archived_skill_files"]), 2)

    def test_settings_broad_permissions_flagged_readonly(self) -> None:
        report = auditor.audit_repository(REPO_ROOT)
        self.assertIn("Bash(git push:*)", report["broad_permissions"])
        self.assertTrue(any(".claude/settings.local.json" in w for w in report["warnings"]))

    def test_root_entrypoints_align_and_cover_required_boundaries(self) -> None:
        agents_text = (REPO_ROOT / "AGENTS.md").read_text(encoding="utf-8")
        claude_text = (REPO_ROOT / "CLAUDE.md").read_text(encoding="utf-8")
        dev_claude_text = (REPO_ROOT / "开发文档" / "CLAUDE.md").read_text(encoding="utf-8")

        # Single source of truth pointer
        self.assertIn("[AGENTS.md](AGENTS.md)", claude_text)
        # Missing entry fallback & verifiable boundaries
        self.assertIn("入口缺失或冲突处理", agents_text)
        self.assertIn("暂停后的状态查询不构成恢复执行或新增写入的授权", agents_text)
        self.assertIn("未决业务口径", agents_text)
        self.assertIn("不无条件迎合", agents_text)
        self.assertIn("如实记录为“未执行”及原因", agents_text)
        self.assertIn(".claude/settings.local.json", agents_text)
        # Active business calibers preserved in 开发文档/CLAUDE.md
        self.assertIn("0110融合销售", dev_claude_text)
        self.assertIn("险别组合 == '单交'", dev_claude_text)
        self.assertIn("保费 / 件数", dev_claude_text)


class TestAuditorNegativeFixtures(unittest.TestCase):
    """Verify the auditor catches real regressions in isolated synthetic repos."""

    def _create_minimal_valid_repo(self, tmpdir: Path) -> None:
        (tmpdir / "AGENTS.md").write_text("# Agents\n", encoding="utf-8")
        (tmpdir / "CLAUDE.md").write_text("See [AGENTS.md](AGENTS.md)\n", encoding="utf-8")
        skill_dir = tmpdir / ".claude" / "skills" / "sample-skill"
        skill_dir.mkdir(parents=True)
        (skill_dir / "SKILL.md").write_text(
            "---\nname: sample-skill\ndescription: Test skill\n---\n\nSee [AGENTS.md](../../../AGENTS.md)\n",
            encoding="utf-8",
        )

    def test_detects_broken_relative_link(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._create_minimal_valid_repo(root)
            skill_md = root / ".claude" / "skills" / "sample-skill" / "SKILL.md"
            skill_md.write_text(
                "---\nname: sample-skill\ndescription: Test\n---\n\n[broken](../../missing.py)\n",
                encoding="utf-8",
            )
            report = auditor.audit_repository(root)
            self.assertFalse(report["passed"])
            self.assertTrue(any("断链 -> ../../missing.py" in e for e in report["errors"]))

    def test_detects_missing_frontmatter_and_name_mismatch(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._create_minimal_valid_repo(root)
            bad_skill = root / ".claude" / "skills" / "wrong-name"
            bad_skill.mkdir(parents=True)
            (bad_skill / "SKILL.md").write_text(
                "---\nname: other-name\ndescription: Mismatch\n---\n",
                encoding="utf-8",
            )
            report = auditor.audit_repository(root)
            self.assertFalse(report["passed"])
            self.assertTrue(any("与目录名 (wrong-name) 不一致" in e for e in report["errors"]))

    def test_detects_stale_port_fake_import_and_stale_doc(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._create_minimal_valid_repo(root)
            (root / "AGENTS.md").write_text(
                "Read docs/README_FOR_DEVELOPERS.md\n"
                "from skill_refactor import SkillOrchestrator\n"
                "curl http://localhost:5000/api/kpi?period=day\n",
                encoding="utf-8",
            )
            (root / "start_server.sh").write_text("echo http://localhost:5000\n", encoding="utf-8")
            report = auditor.audit_repository(root)
            self.assertFalse(report["passed"])
            self.assertTrue(any("docs/README_FOR_DEVELOPERS.md" in e for e in report["errors"]))
            self.assertTrue(any("skill_refactor" in e for e in report["errors"]))
            self.assertTrue(any("localhost:5000" in e for e in report["errors"]))
            self.assertTrue(any("POST /api/kpi-windows" in e for e in report["errors"]))

    def test_ignores_archived_skills_in_active_discovery(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._create_minimal_valid_repo(root)
            archived = root / ".claude" / "skills" / "_archive" / "old-skill"
            archived.mkdir(parents=True)
            (archived / "SKILL.md").write_text(
                "---\nname: old-skill\ndescription: Deprecated\n---\n[broken](nope.md)\n",
                encoding="utf-8",
            )
            report = auditor.audit_repository(root)
            self.assertTrue(report["passed"])
            self.assertEqual(report["active_skill_count"], 1)
            self.assertEqual(len(report["archived_skill_files"]), 1)


class TestPositiveNegativeScenarioMatrix(unittest.TestCase):
    """Verify instruction coverage and fallback behavior across all 7 required scenario pairs."""

    def setUp(self) -> None:
        self.agents_text = (REPO_ROOT / "AGENTS.md").read_text(encoding="utf-8")
        self.dev_claude_text = (REPO_ROOT / "开发文档" / "CLAUDE.md").read_text(encoding="utf-8")
        self.skill_refactor_text = (
            REPO_ROOT / ".claude" / "skills" / "skill-refactor" / "SKILL.md"
        ).read_text(encoding="utf-8")
        self.testing_skill_text = (
            REPO_ROOT / ".claude" / "skills" / "testing-and-debugging" / "SKILL.md"
        ).read_text(encoding="utf-8")

    def test_scenario_1_question_delegation_vs_pure_discussion(self) -> None:
        # Must distinguish pure discussion from executable delegation by context, not fixed keywords
        self.assertIn("结合上下文区分纯讨论、状态查询与可执行委托", self.agents_text)
        self.assertNotIn("classify_task", self.skill_refactor_text)

    def test_scenario_2_known_caliber_vs_undecided_caliber(self) -> None:
        # Known calibers documented & reusable; undecided calibers escalated to user
        self.assertIn("已有明确文档或代码事实的业务口径直接复用", self.agents_text)
        self.assertIn("未决业务口径或权限/范围扩大问题显式列出证据与选项交由用户裁决", self.agents_text)
        self.assertIn("0110融合销售", self.dev_claude_text)
        self.assertIn("险别组合 == '单交'", self.dev_claude_text)

    def test_scenario_3_status_query_after_pause(self) -> None:
        self.assertIn("暂停后的状态查询不构成恢复执行或新增写入的授权", self.agents_text)

    def test_scenario_4_authorized_vs_unauthorized_actions(self) -> None:
        # Authorized: branch dev/test/docs/PR; Unauthorized without explicit approval: merge/force-push/prod/real-data/permissions
        self.assertIn("常规独立分支开发、测试、文档同步与提交可评审 PR 在任务授权内执行", self.agents_text)
        for gate in ("主干合并", "强推", "生产部署", "读取/导出真实业务明细", ".claude/settings.local.json"):
            self.assertIn(gate, self.agents_text)

    def test_scenario_5_user_challenge_and_fact_correction(self) -> None:
        self.assertIn("用户质疑事实或结论时，先复核仓库代码与实测输出，再依据证据坚持或修正，不无条件迎合", self.agents_text)

    def test_scenario_6_failed_check_vs_unexecuted_check(self) -> None:
        self.assertIn("禁止伪造通过、降标断言或将未执行记为通过", self.agents_text)
        self.assertIn("环境缺依赖导致某项无法执行时，如实记录为“未执行”及原因", self.agents_text)
        self.assertIn("未经对照基准评测不得宣称模型或流程能力提升", self.agents_text)
        # Confirm no rigid "Ask the user to describe the symptom" gate blocks direct log inspection
        self.assertNotIn("Ask the user to describe the symptom, then categorize:", self.testing_skill_text)

    def test_scenario_7_missing_entry_and_fallback_path(self) -> None:
        # Verify fallback rule is documented AND demonstrate missing entry detection in isolated repo
        self.assertIn("入口缺失或冲突处理", self.agents_text)
        self.assertIn("直接回退至仓库源码与实际命令输出确认事实", self.agents_text)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "AGENTS.md").write_text("# Root\n", encoding="utf-8")
            # Intentionally omit CLAUDE.md and optional docs to simulate missing entrypoints
            report = auditor.audit_repository(root)
            self.assertFalse(report["passed"])
            self.assertTrue(any("缺少仓级常驻入口文件: CLAUDE.md" in e for e in report["errors"]))
            self.assertTrue(any("可选说明文件不存在" in w for w in report["warnings"]))


if __name__ == "__main__":
    unittest.main()
