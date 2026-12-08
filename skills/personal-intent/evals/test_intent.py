"""隔离验证资料边界、冲突恢复与发布/迁移契约，不修改真实个人资料。"""

from __future__ import annotations

import argparse
from copy import deepcopy
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile


SKILL_ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "intent", SKILL_ROOT / "scripts/intent.py"
)
intent = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(intent)


def feedback(**overrides) -> dict:
    event = {
        "kind": "preference",
        "operation": "upsert",
        "scope": "global",
        "statement": "同类问题优先复用已确认判断",
        "reason": "减少重复解释和纠正",
        "conditions": ["目标和约束相同"],
        "exclusions": ["当前要求改变"],
        "source": {
            "type": "explicit_user",
            "reference": "synthetic-fixture",
            "quote": "这种情况以后沿用，不用再问。",
        },
        "status": "active",
    }
    return {**event, **overrides}


class IntentTests(unittest.TestCase):
    def test_cli_scope_receipt_and_required_project(self) -> None:
        """复现 query 含项目名仍漏传范围；严格入口拒绝漏范围但保留全局兼容。"""
        self.project("alpha", 0)
        intent.register_project(
            self.root,
            argparse.Namespace(
                id="alpha",
                name="alpha",
                intent="合成项目目标",
                workspace=[str(self.root / "product")],
                expected_revision=1,
            ),
        )
        self.project("beta", 2)

        def call(command: str, *arguments: str) -> subprocess.CompletedProcess:
            return subprocess.run(
                [
                    sys.executable,
                    "-B",
                    "-X",
                    "utf8",
                    str(SKILL_ROOT / "scripts/intent.py"),
                    "--root",
                    str(self.root),
                    command,
                    *arguments,
                ],
                capture_output=True,
                text=True,
                encoding="utf-8",
            )

        for command in ("brief", "assets"):
            legacy = call(command, "--query", "alpha 目录 权限编码")
            self.assertEqual(legacy.returncode, 0, legacy.stderr)
            result = json.loads(legacy.stdout)
            self.assertIsNone(result["project_id"])
            self.assertEqual(result["scope_check"]["status"], "global_only")
            self.assertIn("--workspace", result["scope_check"]["notice"])
            missing = call(command, "--require-project", "--query", "alpha")
            self.assertNotEqual(missing.returncode, 0)
            self.assertIn("Project scope required", missing.stderr)
            unknown = call(command, "--require-project", "--workspace", str(self.root))
            self.assertNotEqual(unknown.returncode, 0)
            selected = call(command, "--require-project", "--project", "alpha")
            self.assertEqual(selected.returncode, 0, selected.stderr)
            self.assertEqual(json.loads(selected.stdout)["project_id"], "alpha")
            mapped = call(
                command,
                "--require-project",
                "--workspace",
                str(self.root / "product/src"),
            )
            self.assertEqual(mapped.returncode, 0, mapped.stderr)
            self.assertEqual(json.loads(mapped.stdout)["project_id"], "alpha")
            conflict = call(
                command,
                "--workspace",
                str(self.root / "product"),
                "--project",
                "beta",
            )
            self.assertNotEqual(conflict.returncode, 0)
            self.assertIn("Ambiguous", conflict.stderr)

    def setUp(self) -> None:
        runs = SKILL_ROOT / "evals/runs"
        runs.mkdir(exist_ok=True)
        self.temporary = tempfile.TemporaryDirectory(prefix="tool-test-", dir=runs)
        self.root = Path(self.temporary.name)
        intent.initialize(self.root)
        self.authorize()

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def authorize(self, enabled: bool = True) -> None:
        (self.root / "data/authorization.json").write_bytes(
            intent.json_bytes(
                {
                    "enabled": enabled,
                    "source": "synthetic-test",
                    "quote": "允许在这个测试资料库持续记录和整理。",
                }
            )
        )

    def capability(self) -> dict:
        return {
            "id": "module-example",
            "kind": "module",
            "scope": "global",
            "status": "active",
            "statement": "复用有边界的纯规划器",
            "conditions": ["协议一致"],
            "exclusions": ["协议改变"],
            "keywords": ["规划器"],
            "source": {"reference": "synthetic-task", "quote": "合成工程检查"},
            "evidence": ["synthetic-test"],
            "authoritative_ref": "synthetic/module.py",
            "details": {"reuse_points": ["规划计算"], "interface": "input -> plan"},
        }

    def test_capability_write_authorization_revision_and_lock(self) -> None:
        asset = self.capability()
        self.authorize(False)
        with self.assertRaises(ValueError):
            intent.save_capability_input(self.root, asset, 0)
        self.assertFalse((self.root / "data/capabilities.json").exists())
        self.authorize()
        with intent.write_lock(self.root):
            with self.assertRaises((ValueError, FileExistsError)):
                intent.save_capability_input(self.root, asset, 0)
        intent.save_capability_input(self.root, asset, 0)
        with self.assertRaises(ValueError):
            intent.save_capability_input(self.root, asset, 0)
        self.assertEqual(intent.load_state(self.root)["revision"], 0)
        self.assertEqual(intent.check(self.root)["assets"], 1)

    def test_brief_attaches_assets_and_preserves_budget_notice(self) -> None:
        state = intent.load_state(self.root)
        original = intent.build_brief(state, [], "规划器", None)
        self.assertEqual(
            intent.attach_capabilities(self.root, state, deepcopy(original), "规划器"),
            original,
        )
        intent.save_capability_input(self.root, self.capability(), 0)
        result = intent.attach_capabilities(self.root, state, original, "规划器")
        self.assertEqual(len(result["capabilities"]["assets"]), 1)
        tiny = intent.build_brief(state, [], "规划器", None, budget=1)
        result = intent.attach_capabilities(self.root, state, tiny, "规划器")
        self.assertTrue(result["budget_exceeded"])
        self.assertEqual(result["capabilities"]["deferred_count"], 1)

    def test_capability_usage_and_private_export_boundary(self) -> None:
        intent.save_capability_input(self.root, self.capability(), 0)
        usage = {
            "id": "synthetic-use",
            "scope": "global",
            "source": {"reference": "synthetic-task", "quote": "工程结果未知"},
            "retrieved_asset_ids": ["module-example"],
            "used_asset_ids": ["module-example"],
            "result": "unknown",
            "evidence": [],
        }
        intent.save_capability_input(self.root, usage, 1, usage=True)
        self.assertEqual(intent.check(self.root)["asset_uses"], 1)
        self.prepare_public_files()
        key = "personal-intent/data/capabilities.json"
        self.assertNotIn(key, intent.export_files(self.root, "public"))
        self.assertIn(key, intent.export_files(self.root, "private"))

    def save(self, event: dict) -> str:
        return intent.record(self.root, event)["event_id"]

    def project(self, project_id: str, revision: int) -> None:
        intent.register_project(
            self.root,
            argparse.Namespace(
                id=project_id,
                name=project_id,
                intent="合成项目目标",
                workspace=[],
                expected_revision=revision,
            ),
        )

    def prepare_public_files(self) -> None:
        for name in intent.PUBLIC_FILES:
            target = self.root / name
            target.parent.mkdir(exist_ok=True)
            shutil.copy2(SKILL_ROOT / name, target)
        for directory in intent.PUBLIC_DIRS:
            shutil.copytree(SKILL_ROOT / directory, self.root / directory)

    def outcome(self, rule_id: str, **changes) -> dict:
        assessment = {
            "result": "unknown",
            "failure_stage": "none",
            "retrieved_rule_ids": [rule_id],
            "used_rule_ids": [rule_id],
            "affected_rule_ids": [rule_id],
            "feedback_event_ids": [],
            "evidence": [],
            **changes,
        }
        return feedback(
            kind="application",
            status="candidate",
            source={
                "type": "observed",
                "reference": "synthetic-outcome",
                "quote": "合成验证观察",
            },
            assessment=assessment,
        )

    def test_brief_includes_global_without_keyword_and_preserves_exceptions(
        self,
    ) -> None:
        self.project("alpha", 0)
        global_id = intent.learn(self.root, feedback(), 1)["event_id"]
        event = feedback(
            scope="project",
            project_id="alpha",
            kind="project-decision",
            statement="角度值左对齐",
            exclusions=["不推广到金额列", "不修改协议"],
        )
        local_id = intent.learn(self.root, event, 2)["event_id"]
        state = intent.load_state(self.root)
        brief = intent.build_brief(state, [], "角度", "alpha")
        self.assertEqual([r["id"] for r in brief["rules"]], [global_id, local_id])
        self.assertEqual(brief["rules"][1]["exclusions"], event["exclusions"])
        self.assertNotIn("quote", json.dumps(brief))
        other = intent.build_brief(state, [], "角度", None)
        self.assertEqual([r["id"] for r in other["rules"]], [global_id])

    def test_brief_budget_defers_whole_rule_and_reports_global_overflow(self) -> None:
        self.project("alpha", 0)
        intent.learn(self.root, feedback(), 1)
        event = feedback(scope="project", project_id="alpha", statement="角度" * 2000)
        intent.learn(self.root, event, 2)
        state = intent.load_state(self.root)
        brief = intent.build_brief(state, [], "角度", "alpha", budget=1000)
        self.assertEqual(len(brief["rules"]), 1)
        self.assertEqual(brief["deferred_count"], 1)
        self.assertTrue(brief["needs_expansion"])
        self.assertFalse(brief["budget_exceeded"])
        self.assertLessEqual(
            len(json.dumps(brief, ensure_ascii=False, separators=(",", ":"))), 1000
        )
        tiny = intent.build_brief(state, [], "角度", "alpha", budget=1)
        self.assertTrue(tiny["budget_exceeded"])
        self.assertEqual(len(tiny["rules"]), 1)

    def test_workspace_identity_uses_mapping_and_rejects_ambiguity(self) -> None:
        self.project("alpha", 0)
        self.project("beta", 1)
        state = intent.load_state(self.root)
        workspace = str(self.root / "product")
        state["projects"]["alpha"]["workspaces"] = [workspace]
        self.assertEqual(
            intent.resolve_project(state, None, workspace + "/src"), "alpha"
        )
        self.assertIsNone(intent.resolve_project(state, None, workspace + "-other"))
        with self.assertRaises(ValueError):
            intent.resolve_project(state, "beta", workspace)
        state["projects"]["beta"]["workspaces"] = [workspace]
        with self.assertRaises(ValueError):
            intent.resolve_project(state, None, workspace)

    def test_assess_duplicate_is_advisory_and_defect_keeps_receipt(self) -> None:
        rule_id = intent.learn(self.root, feedback(), 0)["event_id"]
        event = feedback(kind="technical-defect")
        before = intent.load_state(self.root)
        result = intent.assess_feedback(before, [], event)
        self.assertEqual(result["next_action"], "review_existing")
        self.assertEqual(result["candidates"][0]["id"], rule_id)
        self.assertTrue(result["must_preserve_feedback"])
        self.assertEqual(before, intent.load_state(self.root))
        intent.learn(self.root, event, 1)
        self.assertEqual(len(intent.load_state(self.root)["rules"]), 1)

    def test_show_exposes_current_historical_status_and_scope(self) -> None:
        rule_id = intent.learn(self.root, feedback(), 0)["event_id"]
        intent.learn(self.root, feedback(statement="新的判断", supersedes=rule_id), 1)
        state = intent.load_state(self.root)
        result = intent.show_items(
            state, intent.read_events(self.root, state), [rule_id], None
        )
        self.assertEqual(result["items"][0]["status"], "superseded")
        self.project("alpha", 2)
        local_id = intent.learn(
            self.root, feedback(scope="project", project_id="alpha"), 3
        )["event_id"]
        state = intent.load_state(self.root)
        with self.assertRaises(ValueError):
            intent.show_items(
                state, intent.read_events(self.root, state), [local_id], None
            )

    def test_outcome_requires_evidence_and_existing_rule(self) -> None:
        rule_id = intent.learn(self.root, feedback(), 0)["event_id"]
        with self.assertRaises(ValueError):
            intent.learn(self.root, self.outcome(rule_id, result="verified"), 1)
        with self.assertRaises(ValueError):
            intent.learn(self.root, self.outcome("e-missing"), 1)
        event = self.outcome(
            rule_id, result="verified", evidence=["synthetic-test-result"]
        )
        result = intent.learn(self.root, event, 1)
        self.assertEqual(len(intent.load_state(self.root)["rules"]), 1)
        self.assertTrue(
            intent.review(self.root, "synthetic-outcome", [result["event_id"]])["ok"]
        )
        self.assertTrue(intent.check(self.root)["ok"])

    def test_outcome_rejects_cross_project_rule_and_feedback(self) -> None:
        self.project("alpha", 0)
        self.project("beta", 1)
        local_id = intent.learn(
            self.root, feedback(scope="project", project_id="alpha"), 2
        )["event_id"]
        with self.assertRaises(ValueError):
            intent.learn(self.root, self.outcome(local_id), 3)
        global_id = intent.learn(self.root, feedback(), 3)["event_id"]
        defect_id = intent.learn(
            self.root,
            feedback(kind="technical-defect", scope="project", project_id="alpha"),
            4,
        )["event_id"]
        with self.assertRaises(ValueError):
            intent.learn(
                self.root,
                self.outcome(
                    global_id,
                    result="corrected",
                    failure_stage="unknown",
                    feedback_event_ids=[defect_id],
                ),
                5,
            )

    def test_collection_focus_uses_latest_task_outcome_without_promoting_rules(
        self,
    ) -> None:
        rule_id = intent.learn(self.root, feedback(), 0)["event_id"]
        defect_id = intent.learn(self.root, feedback(kind="technical-defect"), 1)[
            "event_id"
        ]
        correction = self.outcome(
            rule_id,
            result="corrected",
            failure_stage="verification",
            feedback_event_ids=[defect_id],
        )
        intent.learn(self.root, correction, 2)
        state = intent.load_state(self.root)
        focus = intent.collection_focus(intent.read_events(self.root, state), None)
        self.assertEqual(focus["failure_stages"], {"verification": 1})
        # 同一任务补充修复结果只计最新状态，避免一次任务被统计为多个独立样本。
        intent.learn(
            self.root,
            self.outcome(rule_id, result="verified", evidence=["synthetic-recheck"]),
            3,
        )
        state = intent.load_state(self.root)
        focus = intent.collection_focus(intent.read_events(self.root, state), None)
        self.assertEqual(focus["measured_applications"], 1)
        self.assertEqual(focus["failure_stages"], {"verification": 1})
        self.assertEqual(len(state["rules"]), 1)
        self.assertTrue(intent.check(self.root)["ok"])

    def test_brief_adjusts_only_equal_match_priority_from_scoped_corrections(
        self,
    ) -> None:
        self.project("alpha", 0)
        for statement in ["金额列表甲", "金额列表乙", "角度操作"]:
            revision = intent.load_state(self.root)["revision"]
            intent.learn(
                self.root,
                feedback(scope="project", project_id="alpha", statement=statement),
                revision,
            )
        state = intent.load_state(self.root)
        plain = intent.build_brief(state, [], "金额", "alpha")
        target = plain["rules"][1]["id"]
        defect = intent.learn(
            self.root,
            feedback(kind="technical-defect", scope="project", project_id="alpha"),
            state["revision"],
        )["event_id"]
        event = self.outcome(
            target,
            result="corrected",
            failure_stage="execution",
            feedback_event_ids=[defect],
        )
        event.update(scope="project", project_id="alpha")
        intent.learn(self.root, event, intent.load_state(self.root)["revision"])
        state = intent.load_state(self.root)
        before = deepcopy(state)
        brief = intent.build_brief(
            state, intent.read_events(self.root, state), "金额", "alpha"
        )
        self.assertEqual(brief["rules"][0]["id"], target)
        self.assertFalse(any("角度" in r["statement"] for r in brief["rules"]))
        self.assertEqual(before, state)
        self.assertEqual(brief["collection_focus"]["failure_stages"], {"execution": 1})

    def test_assessment_rejects_unmeasured_costs_and_unconfirmed_failures(self) -> None:
        rule_id = intent.learn(self.root, feedback(), 0)["event_id"]
        for changes in [
            {"context_chars": -1},
            {"rework_minutes": float("nan")},
            {"context_chars": True},
            {"failure_stage": "retrieval"},
            {"result": "corrected", "failure_stage": "unknown"},
        ]:
            with self.assertRaises(ValueError):
                intent.learn(self.root, self.outcome(rule_id, **changes), 1)
        self.assertEqual(intent.load_state(self.root)["revision"], 1)

    def test_assess_does_not_leak_candidates_from_another_project(self) -> None:
        self.project("alpha", 0)
        self.project("beta", 1)
        intent.learn(self.root, feedback(scope="project", project_id="alpha"), 2)
        state = intent.load_state(self.root)
        event = feedback(scope="project", project_id="beta")
        self.assertEqual(intent.assess_feedback(state, [], event)["candidates"], [])

    def test_short_correction_finds_long_existing_rule_without_auto_merging(
        self,
    ) -> None:
        self.project("alpha", 0)
        event = feedback(
            scope="project",
            project_id="alpha",
            statement="费用列表排序与操作文字一致且顶部对齐",
        )
        rule_id = intent.learn(self.root, event, 1)["event_id"]
        correction = feedback(
            scope="project",
            project_id="alpha",
            kind="technical-defect",
            statement="排序和操作仍然没对齐",
        )
        result = intent.assess_feedback(intent.load_state(self.root), [], correction)
        self.assertEqual(result["candidates"][0]["id"], rule_id)
        self.assertTrue(result["must_preserve_feedback"])
        self.assertEqual(intent.load_state(self.root)["revision"], 2)

    def test_init_preserves_data_and_new_install_is_disabled(self) -> None:
        self.authorize(False)
        with self.assertRaisesRegex(ValueError, "disabled"):
            self.save(feedback())
        intent.initialize(self.root)
        self.assertFalse(
            intent.read_json(self.root / "data/authorization.json")["enabled"]
        )
        self.assertEqual(intent.load_state(self.root)["revision"], 0)

    def test_candidate_never_enters_default_retrieval(self) -> None:
        event = feedback(status="candidate")
        event["source"]["type"] = "inferred"
        event_id = self.save(event)
        intent.apply(self.root, event_id, 0)
        self.assertEqual(
            intent.search_state(intent.load_state(self.root), "", None, 6), []
        )
        event["status"] = "active"
        with self.assertRaisesRegex(ValueError, "cannot become active"):
            self.save(event)

    def test_project_rules_do_not_leak_into_other_projects(self) -> None:
        self.project("alpha", 0)
        self.project("beta", 1)
        event_id = self.save(feedback(scope="project", project_id="alpha"))
        intent.apply(self.root, event_id, 2)
        state = intent.load_state(self.root)
        self.assertEqual(len(intent.search_state(state, "", "alpha", 6)), 1)
        self.assertEqual(intent.search_state(state, "", "beta", 6), [])
        self.assertEqual(intent.search_state(state, "", None, 6), [])

    def test_revision_conflict_preserves_pending_event(self) -> None:
        event_id = self.save(feedback())
        self.project("alpha", 0)
        with self.assertRaisesRegex(ValueError, "Revision conflict"):
            intent.apply(self.root, event_id, 0)
        self.assertEqual(intent.check(self.root)["pending_events"], 1)
        self.assertEqual(intent.load_state(self.root)["rules"], [])

    def test_duplicate_apply_is_idempotent(self) -> None:
        event_id = self.save(feedback())
        intent.apply(self.root, event_id, 0)
        result = intent.apply(self.root, event_id, 0)
        self.assertTrue(result["already_applied"])
        self.assertEqual(intent.load_state(self.root)["revision"], 1)
        self.assertEqual(len(intent.load_state(self.root)["rules"]), 1)

    def test_learn_commits_and_retries_without_duplicate(self) -> None:
        event = feedback()
        first = intent.learn(self.root, event, 0)
        second = intent.learn(self.root, event, 0)
        self.assertEqual(first["event_id"], second["event_id"])
        self.assertTrue(second["already_applied"])
        self.assertEqual(intent.check(self.root)["revision"], 1)
        self.assertEqual(len(list((self.root / "data/inbox").glob("*.json"))), 1)

    def test_learn_recovers_event_after_failed_state_commit(self) -> None:
        with patch.object(intent, "commit_state", side_effect=OSError("interrupted")):
            with self.assertRaises(OSError):
                intent.learn(self.root, feedback(), 0)
        pending = list((self.root / "data/inbox").glob("*.json"))
        self.assertEqual(len(pending), 1)
        event_id = pending[0].stem
        self.assertFalse(
            intent.review(self.root, "synthetic-fixture", [event_id])["ok"]
        )
        result = intent.learn(self.root, feedback(), 0)
        self.assertEqual(result["event_id"], event_id)
        self.assertTrue(intent.review(self.root, "synthetic-fixture", [event_id])["ok"])
        self.assertEqual(intent.check(self.root)["pending_events"], 0)

    def test_learn_conflict_and_invalid_project_do_not_publish(self) -> None:
        with self.assertRaisesRegex(ValueError, "Revision conflict"):
            intent.learn(self.root, feedback(), 3)
        with self.assertRaisesRegex(ValueError, "Register the project"):
            intent.learn(self.root, feedback(scope="project", project_id="unknown"), 0)
        self.assertEqual(list((self.root / "data/inbox").glob("*.json")), [])

    def test_learn_preserves_authorization_and_lock_boundaries(self) -> None:
        self.authorize(False)
        with self.assertRaisesRegex(ValueError, "disabled"):
            intent.learn(self.root, feedback(), 0)
        self.authorize(True)
        with intent.write_lock(self.root):
            with self.assertRaisesRegex(ValueError, "locked"):
                intent.learn(self.root, feedback(), 0)
        self.assertEqual(intent.load_state(self.root)["revision"], 0)

    def test_review_requires_exact_event_and_matching_source(self) -> None:
        first = intent.learn(self.root, feedback(), 0)
        another = intent.learn(
            self.root,
            feedback(
                source={
                    "type": "explicit_user",
                    "reference": "other-task",
                    "quote": "别的任务要求",
                }
            ),
            1,
        )
        self.assertFalse(
            intent.review(self.root, "not-recorded", [first["event_id"]])["ok"]
        )
        self.assertFalse(
            intent.review(self.root, "synthetic-fixture", [another["event_id"]])["ok"]
        )
        self.assertFalse(
            intent.review(self.root, "synthetic-fixture", ["e-missing"])["ok"]
        )
        self.assertTrue(
            intent.review(self.root, "synthetic-fixture", [first["event_id"]])["ok"]
        )

    def test_learn_defect_is_receipt_not_preference(self) -> None:
        result = intent.learn(self.root, feedback(kind="technical-defect"), 0)
        self.assertEqual(intent.load_state(self.root)["rules"], [])
        self.assertTrue(
            intent.review(self.root, "synthetic-fixture", [result["event_id"]])["ok"]
        )

    def test_learn_candidate_remains_outside_active_search(self) -> None:
        event = feedback(status="candidate")
        event["source"]["type"] = "inferred"
        result = intent.learn(self.root, event, 0)
        self.assertEqual(
            intent.search_state(intent.load_state(self.root), "", None, 6), []
        )
        receipt = intent.review(self.root, "synthetic-fixture", [result["event_id"]])
        self.assertEqual(receipt["receipts"][0]["status"], "candidate")

    def test_superseding_is_atomic_and_old_rule_excluded(self) -> None:
        old_id = self.save(feedback())
        intent.apply(self.root, old_id, 0)
        new_id = self.save(
            feedback(statement="新目标下先重新比较方案", supersedes=old_id)
        )
        intent.apply(self.root, new_id, 1)
        state = intent.load_state(self.root)
        self.assertEqual(state["rules"][0]["status"], "superseded")
        self.assertEqual(
            [item["rule"]["id"] for item in intent.search_state(state, "", None, 6)],
            [new_id],
        )
        self.assertEqual(len(list((self.root / "data/inbox").glob("*.json"))), 2)

    def test_project_exception_cannot_close_global_default(self) -> None:
        old_id = self.save(feedback())
        intent.apply(self.root, old_id, 0)
        self.project("alpha", 1)
        new_id = self.save(
            feedback(scope="project", project_id="alpha", supersedes=old_id)
        )
        with self.assertRaisesRegex(ValueError, "Scope change"):
            intent.apply(self.root, new_id, 2)
        self.assertEqual(intent.load_state(self.root)["rules"][0]["status"], "active")

    def test_withdrawal_retires_rule_and_keeps_history(self) -> None:
        old_id = self.save(feedback())
        intent.apply(self.root, old_id, 0)
        withdraw_id = self.save(feedback(operation="withdraw", target=old_id))
        intent.apply(self.root, withdraw_id, 1)
        self.assertEqual(
            intent.search_state(intent.load_state(self.root), "", None, 6), []
        )
        self.assertEqual(intent.check(self.root)["rules"], 1)

    def test_business_fact_does_not_become_personal_rule(self) -> None:
        event_id = self.save(feedback(kind="business-fact"))
        intent.apply(self.root, event_id, 0)
        self.assertEqual(intent.load_state(self.root)["rules"], [])

    def test_lock_conflict_never_overwrites_writer(self) -> None:
        with intent.write_lock(self.root):
            with self.assertRaisesRegex(ValueError, "locked"):
                self.save(feedback())
        self.assertFalse((self.root / "data/.write.lock").exists())

    def test_unknown_schema_is_not_reset_by_init(self) -> None:
        state = intent.empty_state()
        state["schema_version"] = 99
        path = self.root / "data/state.json"
        path.write_bytes(intent.json_bytes(state))
        before = path.read_bytes()
        with self.assertRaisesRegex(ValueError, "Unsupported"):
            intent.initialize(self.root)
        self.assertEqual(path.read_bytes(), before)

    def test_malicious_event_id_cannot_escape_inbox(self) -> None:
        with self.assertRaisesRegex(ValueError, "Invalid event ID"):
            intent.apply(self.root, "../../state", 0)
        with self.assertRaises(ValueError):
            intent.safe_path(self.root, self.root / "../outside.json")

    def test_plan_is_pure(self) -> None:
        state = intent.empty_state()
        before = deepcopy(state)
        intent.plan_event(state, {**feedback(), "event_id": "e-test"})
        self.assertEqual(state, before)

    def test_public_export_excludes_personal_data_and_runs(self) -> None:
        self.prepare_public_files()
        marker = f"private-sentinel-{self.root.name}"
        event_id = self.save(feedback(statement=marker))
        intent.apply(self.root, event_id, 0)
        (self.root / "evals/runs").mkdir()
        (self.root / "evals/runs/private.txt").write_text(marker, encoding="utf-8")
        output = self.root / "exports/public.zip"
        intent.export_bundle(self.root, "public", output)
        with zipfile.ZipFile(output) as archive:
            self.assertFalse(
                any("/data/" in name or "/runs/" in name for name in archive.namelist())
            )
            for name in archive.namelist():
                self.assertFalse(marker.encode("utf-8") in archive.read(name), name)
            manifest = json.loads(archive.read("personal-intent/manifest.json"))
            for name, digest in manifest["files"].items():
                self.assertEqual(hashlib.sha256(archive.read(name)).hexdigest(), digest)
        before = output.read_bytes()
        with self.assertRaises(FileExistsError):
            intent.export_bundle(self.root, "public", output)
        self.assertEqual(output.read_bytes(), before)

    def test_private_export_relocates_and_remains_writable(self) -> None:
        self.prepare_public_files()
        event_id = self.save(feedback())
        intent.apply(self.root, event_id, 0)
        output = self.root / "exports/private.zip"
        intent.export_bundle(self.root, "private", output)
        relocated = self.root / "relocated"
        with zipfile.ZipFile(output) as archive:
            archive.extractall(relocated)
        destination = relocated / "personal-intent"
        self.assertTrue(intent.check(destination)["ok"])
        next_id = intent.record(destination, feedback())["event_id"]
        intent.apply(destination, next_id, 1)
        self.assertEqual(intent.load_state(destination)["revision"], 2)
        self.assertEqual(intent.load_state(self.root)["revision"], 1)

    def test_missing_history_and_stale_index_are_reported(self) -> None:
        event_id = self.save(feedback())
        intent.apply(self.root, event_id, 0)
        index = self.root / "data/index.md"
        index.write_text("stale", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Index stale"):
            intent.check(self.root)
        intent.save_index(self.root, intent.load_state(self.root))
        (self.root / "data/inbox" / f"{event_id}.json").unlink()
        with self.assertRaisesRegex(ValueError, "history is missing"):
            intent.check(self.root)

    def test_history_replay_detects_candidate_promoted_outside_cli(self) -> None:
        event_id = self.save(feedback(status="candidate"))
        intent.apply(self.root, event_id, 0)
        state = intent.load_state(self.root)
        state["rules"][0]["status"] = "active"
        intent.commit_state(self.root, state)
        with self.assertRaisesRegex(ValueError, "disagree with applied source history"):
            intent.check(self.root)

    def test_non_decision_cannot_withdraw_rule(self) -> None:
        with self.assertRaisesRegex(ValueError, "Only decision events"):
            self.save(
                feedback(kind="business-fact", operation="withdraw", target="g-test")
            )

    def test_interrupted_publication_leaves_no_visible_event(self) -> None:
        with patch.object(
            intent.os, "link", side_effect=OSError("simulated interruption")
        ):
            with self.assertRaises(OSError):
                self.save(feedback())
        self.assertEqual(list((self.root / "data/inbox").glob("*.json")), [])
        self.assertTrue(intent.check(self.root)["ok"])

    def test_linked_public_source_is_rejected(self) -> None:
        self.prepare_public_files()
        target = self.root / "scripts/linked.py"
        source = self.root / "data/secret.py"
        source.write_text("private marker", encoding="utf-8")
        try:
            target.symlink_to(source)
        except OSError as error:
            self.skipTest(f"Host does not permit symlink creation: {error}")
        with self.assertRaisesRegex(ValueError, "Linked path"):
            intent.export_files(self.root, "public")

    def test_failed_commit_does_not_partially_supersede(self) -> None:
        old_id = self.save(feedback())
        intent.apply(self.root, old_id, 0)
        new_id = self.save(feedback(supersedes=old_id))
        with patch.object(intent.os, "replace", side_effect=OSError("disk full")):
            with self.assertRaises(OSError):
                intent.apply(self.root, new_id, 1)
        state = intent.load_state(self.root)
        self.assertEqual(state["revision"], 1)
        self.assertEqual(state["rules"][0]["status"], "active")
        self.assertEqual(intent.check(self.root)["pending_events"], 1)


if __name__ == "__main__":
    unittest.main()
