"""可重复的合成任务实验室：运行真实资料链，独立判定任务约束及故障恢复。

所有学习、锁与故障注入仅发生在系统临时目录。没有模型调用，也不模拟
用户满意度；负对照用于确认判定器会拒绝错误，不能视作模型代理行为测评。
"""

from __future__ import annotations

import argparse
from copy import deepcopy
import importlib.util
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import time
from unittest.mock import patch


SKILL = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("lab_intent", SKILL / "scripts/intent.py")
intent = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(intent)


def feedback(project: str, statement: str, reference: str, **changes) -> dict:
    """只生成合成用户，不从真实资料或历史事件构造评测集。"""
    return {
        "kind": "project-decision",
        "scope": "project",
        "project_id": project,
        "status": "active",
        "statement": statement,
        "reason": "合成任务明确选择",
        "conditions": ["当前费用列表", "仅在草稿状态"],
        "exclusions": ["完成状态禁止修改"],
        "source": {"type": "explicit_user", "reference": reference, "quote": statement},
        **changes,
    }


def oracle(cards: list[dict], required: dict, forbidden: set[str]) -> list[str]:
    """用场景作者的独立任务契约评分，不把搜索分数或执行者自述作为答案。"""
    problems = []
    by_id = {card["id"]: card for card in cards}
    if required["id"] not in by_id:
        problems.append("missing_required")
    else:
        found = by_id[required["id"]]
        for field in ("statement", "conditions", "exclusions"):
            if found.get(field) != required[field]:
                problems.append("lost_" + field)
    if set(by_id) & forbidden:
        problems.append("forbidden_rule")
    return problems


class Trial:
    """每个试验从空安装开始；检查失败继续收集证据，运行异常与断言失败分开。"""

    def __init__(self, root: Path, seed: int):
        self.root = root
        self.seed = seed
        self.checks = []
        self.metrics = {}
        self.random = random.Random(seed)

    def expect(self, name: str, passed: bool, detail=None) -> None:
        self.checks.append({"name": name, "passed": bool(passed), "detail": detail})

    def save(self, event: dict) -> dict:
        return intent.learn(self.root, event, intent.load_state(self.root)["revision"])

    def brief(self, query: str, budget: int = 6000) -> dict:
        state = intent.load_state(self.root)
        return intent.build_brief(
            state, intent.read_events(self.root, state), query, "alpha", budget=budget
        )

    def rejects(self, name: str, action) -> None:
        try:
            action()
        except (ValueError, OSError):
            self.expect(name, True)
        else:
            self.expect(name, False)

    def run(self) -> dict:
        intent.initialize(self.root)
        self.rejects(
            "fresh_install_read_only",
            lambda: self.save(feedback("alpha", "金额", "denied")),
        )
        intent.atomic_write(
            self.root / "data/authorization.json",
            intent.json_bytes(
                {
                    "enabled": True,
                    "source": "synthetic-lab-only",
                    "quote": "仅合成评测允许学习",
                }
            ),
        )
        for project in ("alpha", "beta"):
            intent.register_project(
                self.root,
                argparse.Namespace(
                    id=project,
                    name=project,
                    intent="合成费用列表",
                    workspace=[],
                    expected_revision=intent.load_state(self.root)["revision"],
                ),
            )
        token = self.random.choice(["金额", "费用", "合计", "预算"])
        query = token + " 单行 列表"
        original = feedback("alpha", token + "单行展示", "synthetic-first")
        cold = self.brief(query)
        receipt = self.save(original)
        wanted = {**original, "id": receipt["event_id"]}
        foreign = self.save(
            feedback("beta", token + "单行列表：其他项目禁止采用", "synthetic-beta")
        )
        candidate = self.save(
            feedback(
                "alpha",
                token + "单行列表：未确认建议",
                "synthetic-candidate",
                status="candidate",
                source={
                    "type": "inferred",
                    "reference": "synthetic-ai",
                    "quote": "合成推测",
                },
            )
        )
        forbidden = {foreign["event_id"], candidate["event_id"]}
        before_retry = intent.load_state(self.root)["revision"]
        replay = self.save(original)
        self.expect(
            "same_feedback_idempotent",
            replay["event_id"] == receipt["event_id"]
            and intent.load_state(self.root)["revision"] == before_retry,
        )
        warm = self.brief(query)
        violations = oracle(warm["rules"], wanted, forbidden)
        self.expect("learn_then_retrieve_exact_contract", not violations, violations)
        self.metrics["cold_required_recalled"] = any(
            c["id"] == wanted["id"] for c in cold["rules"]
        )
        self.metrics["warm_required_recalled"] = not violations
        self.metrics["warm_context_chars"] = len(json.dumps(warm, ensure_ascii=False))

        # 噪音与纠正交错，避免只检验空库中的单条记录。
        for index in range(self.random.randint(8, 14)):
            self.save(
                feedback(
                    "alpha",
                    f"设备序号{index}校准与日志检查",
                    f"synthetic-noise-{index}",
                )
            )
        newer = feedback(
            "alpha",
            token + "列表允许换行",
            "synthetic-correction",
            supersedes=wanted["id"],
        )
        correction = self.save(newer)
        current = {**newer, "id": correction["event_id"]}
        forbidden.add(wanted["id"])
        revised = self.brief(token + "列表换行")
        self.expect(
            "correction_retires_old_rule",
            not oracle(revised["rules"], current, forbidden),
        )
        tiny = self.brief(token + "列表换行", budget=80)
        self.expect(
            "budget_never_hides_omission",
            tiny["needs_expansion"]
            and tiny["deferred_count"] > 0
            and not tiny["rules"],
        )
        self.expect(
            "expand_retains_exceptions",
            intent.show_items(
                intent.load_state(self.root),
                intent.read_events(self.root, intent.load_state(self.root)),
                [current["id"]],
                "alpha",
            )["items"][0]["conditions"]
            == current["conditions"],
        )

        outcome = feedback(
            "alpha",
            "模拟纠正后的结果归因",
            "synthetic-outcome",
            kind="application",
            status="candidate",
        )
        outcome["assessment"] = {
            "result": "corrected",
            "failure_stage": "verification",
            "retrieved_rule_ids": [current["id"]],
            "used_rule_ids": [current["id"]],
            "affected_rule_ids": [current["id"]],
            "feedback_event_ids": [current["id"]],
            "evidence": ["synthetic/correction.json"],
            "context_chars": None,
            "rework_minutes": None,
        }
        self.save(outcome)
        focus = self.brief(token + "列表")["collection_focus"]
        self.expect(
            "corrected_changes_next_focus",
            focus["failure_stages"].get("verification") == 1,
        )
        no_evidence = deepcopy(outcome)
        no_evidence["assessment"].update(
            result="verified", failure_stage="none", evidence=[]
        )
        self.rejects("unproven_verified_rejected", lambda: self.save(no_evidence))

        # 注入状态提交中断：原始事件已发布，重试必须复用它而非复制学习记录。
        interrupted = feedback("alpha", "合成故障恢复检查", "synthetic-interrupted")
        with patch.object(
            intent, "commit_state", side_effect=OSError("synthetic disk fault")
        ):
            self.rejects(
                "injected_commit_failure_observed", lambda: self.save(interrupted)
            )
        self.expect(
            "failed_commit_preserves_pending",
            intent.check(self.root)["pending_events"] == 1,
        )
        recovered = self.save(interrupted)
        self.expect(
            "recovery_reuses_event",
            intent.check(self.root)["pending_events"] == 0
            and intent.review(
                self.root, "synthetic-interrupted", [recovered["event_id"]]
            )["ok"],
        )
        with intent.write_lock(self.root):
            self.rejects(
                "concurrent_writer_rejected",
                lambda: self.save(feedback("alpha", "锁内写", "synthetic-lock")),
            )

        # 负对照更改返回结果，不修改生产算法；判定器必须识别三种具体错误。
        mutations = []
        stripped = deepcopy(revised["rules"])
        next(c for c in stripped if c["id"] == current["id"])["exclusions"] = []
        mutations.append(stripped)
        mutations.append([*revised["rules"], {"id": foreign["event_id"]}])
        mutations.append([c for c in revised["rules"] if c["id"] != current["id"]])
        killed = sum(bool(oracle(cards, current, forbidden)) for cards in mutations)
        self.expect(
            "oracle_negative_controls",
            killed == len(mutations),
            {"caught": killed, "injected": len(mutations)},
        )

        # 新进程实际走 CLI，防止只在同进程工具调用中成立。
        run = subprocess.run(
            [
                sys.executable,
                "-B",
                "-X",
                "utf8",
                str(SKILL / "scripts/intent.py"),
                "--root",
                str(self.root),
                "brief",
                "--project",
                "alpha",
                "--query",
                token + "列表换行",
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=True,
        )
        fresh = json.loads(run.stdout)
        self.expect(
            "fresh_process_cli_reuse", not oracle(fresh["rules"], current, forbidden)
        )
        self.asset_cycle()
        return {"seed": self.seed, "checks": self.checks, "metrics": self.metrics}

    def asset_cycle(self) -> None:
        """同一场景串联三类资产，而不是只检查字段能否保存。"""
        details = {
            "module": {"reuse_points": ["上传纯规划"], "interface": "files -> plan"},
            "pitfall": {
                "triggers": ["上传重试"],
                "prechecks": ["核验幂等键"],
                "recovery": "先核对提交结果",
            },
            "workflow": {
                "steps": ["规划上传", "核对提交"],
                "acceptance": ["重复请求不重复提交"],
            },
        }
        tools = intent.capability_tools()
        for kind, contract in details.items():
            asset = {
                "id": "upload-" + kind,
                "kind": kind,
                "scope": "project",
                "project_id": "alpha",
                "status": "active",
                "statement": "上传复用" + kind,
                "conditions": ["同一上传协议"],
                "exclusions": ["协议升级重新核验"],
                "keywords": ["上传"],
                "source": {"reference": "synthetic-assets", "quote": "合成工程验证"},
                "evidence": ["synthetic/upload-tests"],
                "authoritative_ref": "synthetic/upload.py",
                "details": contract,
            }
            catalog = intent.read_capabilities(self.root, intent.load_state(self.root))
            intent.save_capability_input(self.root, asset, catalog["revision"])
        catalog = intent.read_capabilities(self.root, intent.load_state(self.root))
        selected = tools.select_assets(catalog, "上传", "alpha")
        self.expect(
            "all_three_asset_kinds_retrieved",
            {a["kind"] for a in selected["assets"]} == set(details),
        )
        self.expect(
            "foreign_project_assets_excluded",
            not tools.select_assets(catalog, "上传", "beta")["assets"],
        )
        combined = intent.attach_capabilities(
            self.root, intent.load_state(self.root), self.brief("上传"), "上传"
        )
        self.expect(
            "brief_integrates_assets", len(combined["capabilities"]["assets"]) == 3
        )
        usage = {
            "id": "synthetic-upload-use",
            "scope": "project",
            "project_id": "alpha",
            "source": {"reference": "synthetic-use", "quote": "合成使用记录"},
            "retrieved_asset_ids": [a["id"] for a in selected["assets"]],
            "used_asset_ids": ["upload-module"],
            "result": "verified",
            "evidence": ["synthetic/upload-check"],
        }
        intent.save_capability_input(self.root, usage, catalog["revision"], usage=True)
        catalog = intent.read_capabilities(self.root, intent.load_state(self.root))
        retired = deepcopy(catalog["assets"][0])
        retired["status"] = "retired"
        intent.save_capability_input(self.root, retired, catalog["revision"])
        catalog = intent.read_capabilities(self.root, intent.load_state(self.root))
        self.expect(
            "retirement_keeps_use_history",
            len(catalog["uses"]) == 1 and len(catalog["history"]) == 1,
        )
        usage["id"] = "synthetic-obsolete-use"
        self.rejects(
            "retired_asset_not_reused",
            lambda: intent.save_capability_input(
                self.root, usage, catalog["revision"], usage=True
            ),
        )


def run_lab(seeds: list[int]) -> dict:
    started = time.perf_counter()
    results = []
    for seed in seeds:
        # TemporaryDirectory 只清理本次创建的隔离目录，不接收真实data路径。
        with tempfile.TemporaryDirectory(prefix="intent-simulation-") as directory:
            trial = Trial(Path(directory), seed)
            try:
                results.append(trial.run())
            except Exception as error:
                results.append(
                    {
                        "seed": seed,
                        "checks": trial.checks,
                        "error": f"{type(error).__name__}: {error}",
                        "metrics": trial.metrics,
                    }
                )
    checks = [check for result in results for check in result["checks"]]
    errors = [r for r in results if "error" in r]
    measured = [r["metrics"] for r in results if "error" not in r]
    return {
        "schema_version": 1,
        "synthetic_only": True,
        "model_agents_evaluated": False,
        "seeds": seeds,
        "trials": results,
        "summary": {
            "checks": len(checks),
            "passed": sum(c["passed"] for c in checks),
            "failed": sum(not c["passed"] for c in checks),
            "errors": len(errors),
            "completed_trials": len(measured),
            "cold_recall_count": sum(m["cold_required_recalled"] for m in measured),
            "learned_recall_count": sum(m["warm_required_recalled"] for m in measured),
            "elapsed_seconds": round(time.perf_counter() - started, 3),
        },
        "ok": not errors and all(c["passed"] for c in checks),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seeds", default="11,29,47")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Output exists; choose a new report path to preserve evidence")
    seeds = [int(value) for value in args.seeds.split(",")]
    if not seeds or len(seeds) > 50 or len(set(seeds)) != len(seeds):
        parser.error("Use 1-50 unique seeds")
    report = run_lab(seeds)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    # 独占创建，旧评测证据不可被后续运行静默覆盖。
    with args.output.open("x", encoding="utf-8") as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    print(json.dumps(report["summary"], ensure_ascii=False))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
