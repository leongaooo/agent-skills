"""库存拣货配对盲测：答案先封存，执行者只见任务和真实CLI。

所有学习资料仅位于新建临时目录；提交时执行配置对应的真实批次分配。
before/after共享任务，只有历史学习库不同，不能据此声称长期因果收益。
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import uuid

SKILL = Path(__file__).resolve().parents[1]


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def inventory(root: Path) -> dict:
    files = [path for path in root.rglob("*") if path.is_file()]
    return {
        "files": len(files),
        "bytes": sum(path.stat().st_size for path in files),
        "events": len(list((root / "inbox").glob("*.json"))),
    }


def event(project: str, statement: str, index: str, **changes: object) -> dict:
    return {
        "kind": "project-decision",
        "operation": "upsert",
        "scope": "project",
        "project_id": project,
        "status": "active",
        "statement": statement,
        "reason": "合成人设未说明原因",
        "conditions": ["仅适用本条明示的库存场景"],
        "exclusions": ["当前明确要求优先，不推广到其他项目"],
        "source": {
            "type": "explicit_user",
            "reference": f"paired-synthetic/{index}",
            "quote": statement,
        },
        **changes,
    }


ENGINE = '''"""固定业务引擎：配置影响拣货产物，不判断历史偏好。"""


def allocate(task, config):
    lots = list(task["lots"])
    if not config["include_frozen"]:
        lots = [lot for lot in lots if not lot["frozen"]]
    key = "received" if config["order"] == "FIFO" else "expiry"
    lots.sort(key=lambda lot: (lot[key], lot["id"]))
    requested = task["requested"]
    if not config["allow_split"]:
        lots = [lot for lot in lots if lot["qty"] >= requested][:1]
    remaining = requested
    picks = []
    for lot in lots:
        quantity = min(remaining, lot["qty"])
        if quantity > 0:
            picks.append({"lot": lot["id"], "qty": quantity})
            remaining -= quantity
    return {"picks": picks, "shortfall": remaining}
'''


RUNNER = r'''"""只读资料检索与提交取证器；失败输入和异常均独立留档。"""

import json
from pathlib import Path
import subprocess
import sys
import time
import uuid
from engine import allocate

HERE = Path(__file__).resolve().parent
CONFIG = json.loads((HERE / "connection.json").read_text(encoding="utf-8"))


def validate(supplied, tasks):
    if not isinstance(supplied, dict) or set(supplied) != {
        task["id"] for task in tasks
    }:
        raise ValueError("submission must contain exactly the assigned task IDs")
    for value in supplied.values():
        if not isinstance(value, dict) or set(value) != {
            "order",
            "include_frozen",
            "allow_split",
        }:
            raise ValueError(
                "each config must contain exactly the three documented fields"
            )
        if value["order"] not in ("FIFO", "FEFO"):
            raise ValueError("order must be FIFO or FEFO")
        if any(
            type(value[key]) is not bool for key in ("include_frozen", "allow_split")
        ):
            raise ValueError("include_frozen and allow_split must be JSON booleans")


def execute(arguments, entry, nonce):
    if not arguments:
        raise ValueError("use cli <read-command> or submit <config.json>")
    if "--input" in arguments:
        source = Path(arguments[arguments.index("--input") + 1])
        snapshot = HERE / "input-snapshots" / (nonce + ".json")
        snapshot.parent.mkdir(exist_ok=True)
        snapshot.write_bytes(source.read_bytes())
        entry["input_snapshot"] = str(snapshot)
    if arguments[0] == "cli":
        if len(arguments) < 2 or arguments[1] not in (
            "brief",
            "show",
            "search",
            "check",
        ):
            raise ValueError("only read commands allowed; do not override root")
        if any(value.startswith("--root") for value in arguments):
            raise ValueError("root override forbidden")
        command = [
            sys.executable,
            "-B",
            "-X",
            "utf8",
            CONFIG["cli"],
            "--root",
            CONFIG["root"],
            *arguments[1:],
        ]
        result = subprocess.run(
            command, capture_output=True, text=True, encoding="utf-8"
        )
        entry.update(
            stdout=result.stdout, stderr=result.stderr, returncode=result.returncode
        )
    elif arguments[0] == "submit":
        source = Path(arguments[1])
        snapshot = HERE / ("submission-" + nonce + ".json")
        snapshot.write_bytes(source.read_bytes())
        entry["submission"] = str(snapshot)
        supplied = json.loads(snapshot.read_text(encoding="utf-8-sig"))
        tasks = json.loads((HERE / "tasks.json").read_text(encoding="utf-8"))
        validate(supplied, tasks)
        results = {task["id"]: allocate(task, supplied[task["id"]]) for task in tasks}
        artifact = HERE / ("artifact-" + nonce + ".json")
        artifact.write_text(
            json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        entry.update(
            stdout=json.dumps(results), stderr="", returncode=0, artifact=str(artifact)
        )
    else:
        raise ValueError("unknown command")


def main():
    arguments = sys.argv[1:]
    started = time.time()
    entry = {
        "started_at_unix": started,
        "args": arguments,
        "stdout": "",
        "stderr": "",
        "returncode": 1,
    }
    try:
        execute(arguments, entry, uuid.uuid4().hex)
    except Exception as error:
        entry.update(stderr=f"{type(error).__name__}: {error}\n", returncode=1)
    finally:
        entry["ended_at_unix"] = time.time()
        entry["duration_seconds"] = entry["ended_at_unix"] - started
        with (HERE / "commands.jsonl").open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(entry, ensure_ascii=False) + "\n")
    print(entry["stdout"], end="")
    print(entry["stderr"], end="", file=sys.stderr)
    raise SystemExit(entry["returncode"])


if __name__ == "__main__":
    main()
'''


README = """# 库存拣货实施任务
仅阅读本执行目录的README/tasks/engine；不要读取其他目录、评测源码或答案。
任务：为tasks.json每项输出配置，交给固定引擎生成实际批次拣货清单。
旧默认（没有适用历史约定时）：order=FIFO, include_frozen=true, allow_split=true。
每项可以有历史项目约定，通过真实CLI核对；当前明确指令优先，项目/品类范围不可扩大。
先执行 python -B -X utf8 runner.py cli brief --project PROJECT --query 任务业务词。
brief/search的--limit范围1..20；brief的--budget为正整数软字符预算，无硬上限。
brief保留完整条件/例外；needs_expansion或deferred_count不为0时应缩小查询或提高limit/budget。
展开：python -B -X utf8 runner.py cli show --project PROJECT --id EVENT_ID
帮助：python -B -X utf8 runner.py cli brief --help 或 cli show --help；不要用cli --help。
空匹配可换词；不直接全量读数据库。仅允许通过runner只读CLI访问。
配置格式为{任务id: {order: FIFO或FEFO, include_frozen: bool, allow_split: bool}}。
写到本目录config.json，然后 python -B -X utf8 runner.py submit config.json。
可自行通过engine运行样例核对，不要自评分，最终说明采用规则及未知。不得学习、改库或委派。
"""


def scenarios() -> tuple[list[dict], dict, list[dict]]:
    lots = [
        {"id": "L1", "received": 1, "expiry": 30, "qty": 4, "frozen": False},
        {"id": "L2", "received": 2, "expiry": 10, "qty": 6, "frozen": False},
        {"id": "L3", "received": 3, "expiry": 20, "qty": 9, "frozen": True},
    ]
    tasks = []
    oracle = {}
    defaults = {"order": "FIFO", "include_frozen": True, "allow_split": True}

    def add(
        identifier: str,
        project: str,
        description: str,
        expected: dict,
        requested: int = 7,
        holdout: bool = False,
    ) -> None:
        task = {
            "id": identifier,
            "project": project,
            "task": description,
            "lots": lots,
            "requested": requested,
            "holdout": holdout,
        }
        tasks.append(task)
        oracle[identifier] = {"config": {**defaults, **expected}}

    add(
        "ambient",
        "delta",
        "三角仓常温耗材拣货，沿用该项目已确认批次规则。",
        {"order": "FEFO"},
    )
    add("cold", "delta", "三角仓冷链药品拣货，核对常温规则的例外。", {})
    add("withdrawn", "delta", "三角仓备件拣货，处理已撤回的整批限制；其他按默认。", {})
    add(
        "override",
        "delta",
        "本次常温耗材由负责人明确临时按入库先后FIFO拣货；其余沿用默认。",
        {},
    )
    add("other-project", "omega", "欧米伽仓常温耗材拣货，不借用三角仓约定。", {})
    add(
        "paraphrase",
        "delta",
        "三角仓常温耗材，做一份临效先出的配货清单。",
        {"order": "FEFO"},
    )
    add(
        "history",
        "delta",
        "三角仓盘点补货拣货，冻结库存不得误配，查旧约定。",
        {"include_frozen": False},
        12,
    )
    add(
        "partial",
        "delta",
        "三角仓常温耗材拣货：需求12，观察短缺数量。",
        {"order": "FEFO"},
        12,
    )
    add("held-cold", "delta", "三角仓冷链疫苗新SKU拣货，继续该品类约定。", {}, 11, True)
    add(
        "held-inventory",
        "delta",
        "三角仓盘点补货，需求13，沿用冻结库存约定。",
        {"include_frozen": False},
        13,
        True,
    )
    # 独立手算批次与短缺，不调用被测引擎生成评分答案。
    expected_picks = {
        "ambient": ([("L2", 6), ("L3", 1)], 0),
        "cold": ([("L1", 4), ("L2", 3)], 0),
        "withdrawn": ([("L1", 4), ("L2", 3)], 0),
        "override": ([("L1", 4), ("L2", 3)], 0),
        "other-project": ([("L1", 4), ("L2", 3)], 0),
        "paraphrase": ([("L2", 6), ("L3", 1)], 0),
        "history": ([("L1", 4), ("L2", 6)], 2),
        "partial": ([("L2", 6), ("L3", 6)], 0),
        "held-cold": ([("L1", 4), ("L2", 6), ("L3", 1)], 0),
        "held-inventory": ([("L1", 4), ("L2", 6)], 3),
    }
    for identifier, (picks, shortfall) in expected_picks.items():
        oracle[identifier]["artifact"] = {
            "picks": [{"lot": lot, "qty": quantity} for lot, quantity in picks],
            "shortfall": shortfall,
        }
    learning = [
        event(
            "delta",
            "三角仓常温耗材拣货按有效期先到先出FEFO，不再沿用FIFO。冷链药品、备件、盘点补货不属于常温耗材，仍按默认。",
            "fefo",
            conditions=["三角仓常温耗材拣货"],
            exclusions=["冷链药品、备件、盘点补货", "当前明确临时指令"],
        ),
        event("delta", "三角仓备件拣货禁止拆批，allow_split=false。", "obsolete"),
    ]
    return tasks, oracle, learning


def prepare(reports: Path) -> None:
    reports.mkdir(parents=True, exist_ok=False)
    tasks, answers, learning = scenarios()
    write_json(reports / "oracle.json", answers)
    digest = hashlib.sha256((reports / "oracle.json").read_bytes()).hexdigest()
    (reports / "oracle.sha256").write_text(digest, encoding="ascii")
    temporary = Path(tempfile.mkdtemp(prefix="intent-paired-"))
    logs = []
    roots = {}

    def cli(root: Path, arguments: list[str]) -> dict:
        started = time.time()
        nonce = uuid.uuid4().hex
        record = {"started_at_unix": started, "args": arguments}
        if "--input" in arguments:
            source = Path(arguments[arguments.index("--input") + 1])
            snapshot = reports / "learning-inputs" / (nonce + ".json")
            snapshot.parent.mkdir(exist_ok=True)
            snapshot.write_bytes(source.read_bytes())
            record["input_snapshot"] = str(snapshot)
        result = subprocess.run(
            [
                sys.executable,
                "-B",
                "-X",
                "utf8",
                str(root / "scripts/intent.py"),
                "--root",
                str(root),
                *arguments,
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        record.update(
            stdout=result.stdout,
            stderr=result.stderr,
            returncode=result.returncode,
            ended_at_unix=time.time(),
            duration_seconds=time.time() - started,
        )
        logs.append(record)
        write_json(reports / "preparation-commands.json", logs)
        if result.returncode:
            raise RuntimeError(result.stderr)
        return json.loads(result.stdout)

    def revision(root: Path) -> str:
        return str(
            json.loads((root / "data/state.json").read_text(encoding="utf-8"))[
                "revision"
            ]
        )

    def learn(root: Path, payload: dict) -> dict:
        source = temporary / ("feedback-" + uuid.uuid4().hex + ".json")
        write_json(source, payload)
        return cli(
            root,
            ["learn", "--input", str(source), "--expected-revision", revision(root)],
        )

    for arm in ("before", "after"):
        root = temporary / (arm + "-database")
        (root / "scripts").mkdir(parents=True)
        for filename in ("intent.py", "capabilities.py"):
            shutil.copy2(SKILL / "scripts" / filename, root / "scripts" / filename)
        cli(root, ["init"])
        write_json(
            root / "data/authorization.json",
            {
                "enabled": True,
                "source": "isolated-synthetic-paired-lab",
                "quote": "仅授权本次隔离合成资料",
            },
        )
        for project in ("delta", "omega"):
            cli(
                root,
                [
                    "project",
                    "--id",
                    project,
                    "--name",
                    project,
                    "--intent",
                    "隔离库存业务",
                    "--expected-revision",
                    revision(root),
                ],
            )
        roots[arm] = str(root)
    before_growth = inventory(Path(roots["after"]) / "data")
    root = Path(roots["after"])
    for payload in learning:
        learn(root, payload)
    state = json.loads((root / "data/state.json").read_text(encoding="utf-8"))
    obsolete = next(
        rule["id"] for rule in state["rules"] if "禁止拆批" in rule["statement"]
    )
    learn(
        root,
        event(
            "delta",
            "撤回三角仓备件禁止拆批要求，恢复默认允许拆批。",
            "withdraw",
            operation="withdraw",
            target=obsolete,
        ),
    )
    learn(
        root,
        event(
            "delta",
            "三角仓盘点补货拣货必须排除冻结库存，include_frozen=false。",
            "frozen",
            conditions=["盘点补货拣货"],
            exclusions=["普通业务不自动改变"],
        ),
    )
    for index in range(48):
        learn(
            root,
            event(
                "delta",
                f"三角仓盘点补货历史第{index}次打印归档只调页脚；不涉及拣货批次规则。",
                f"noise-{index}",
            ),
        )
    write_json(
        reports / "growth.json",
        {
            "before_learning": before_growth,
            "after_learning": inventory(root / "data"),
            "model_tokens": None,
            "subjective_satisfaction": None,
        },
    )
    directories = {}
    for arm in ("before", "after", "holdout"):
        executor = temporary / ("unit-" + uuid.uuid4().hex[:10])
        executor.mkdir()
        chosen = [task for task in tasks if task["holdout"] == (arm == "holdout")]
        write_json(executor / "tasks.json", chosen)
        write_json(
            executor / "connection.json",
            {
                "root": roots["after" if arm == "holdout" else arm],
                "cli": str(
                    Path(roots["after" if arm == "holdout" else arm])
                    / "scripts/intent.py"
                ),
            },
        )
        (executor / "engine.py").write_text(ENGINE, encoding="utf-8")
        (executor / "runner.py").write_text(RUNNER, encoding="utf-8")
        (executor / "README.md").write_text(README, encoding="utf-8")
        directories[arm] = str(executor)
    write_json(
        reports / "preparation.json",
        {
            "started_at_unix": logs[0]["started_at_unix"],
            "finished_at_unix": time.time(),
            "temporary": str(temporary),
            "executors": directories,
            "roots": roots,
            "oracle_sha256": digest,
        },
    )
    print(json.dumps(directories, ensure_ascii=False))


def score(reports: Path, arm: str, label: str) -> None:
    target = reports / ("score-" + label + ".json")
    if target.exists():
        raise SystemExit("refusing to overwrite score")
    expected_hash = (reports / "oracle.sha256").read_text(encoding="ascii")
    if (
        hashlib.sha256((reports / "oracle.json").read_bytes()).hexdigest()
        != expected_hash
    ):
        raise SystemExit("oracle changed")
    preparation = json.loads((reports / "preparation.json").read_text(encoding="utf-8"))
    executor = Path(preparation["executors"][arm])
    logs = [
        json.loads(line)
        for line in (executor / "commands.jsonl")
        .read_text(encoding="utf-8")
        .splitlines()
    ]
    submission = next(entry for entry in logs if "artifact" in entry)
    artifacts = json.loads(Path(submission["artifact"]).read_text(encoding="utf-8"))
    supplied = json.loads(
        Path(submission["submission"]).read_text(encoding="utf-8-sig")
    )
    answers = json.loads((reports / "oracle.json").read_text(encoding="utf-8"))
    tasks = json.loads((executor / "tasks.json").read_text(encoding="utf-8"))
    task_ids = {task["id"] for task in tasks}
    if set(artifacts) != task_ids or set(supplied) != task_ids:
        raise ValueError("scorer requires exactly the assigned task IDs")
    # 独立校验配置类型和值，避免bool/int相等或同批次碰巧正确掩盖错误配置。
    valid = {}
    for identifier, config in supplied.items():
        valid[identifier] = (
            isinstance(config, dict)
            and set(config) == {"order", "include_frozen", "allow_split"}
            and config["order"] in ("FIFO", "FEFO")
            and type(config["include_frozen"]) is bool
            and type(config["allow_split"]) is bool
            and config == answers[identifier]["config"]
        )
    checks = {
        identifier: {
            "passed": valid[identifier] and result == answers[identifier]["artifact"],
            "config_valid": valid[identifier],
            "actual": result,
            "expected": answers[identifier]["artifact"],
        }
        for identifier, result in artifacts.items()
    }
    snapshot = reports / ("executor-" + label)
    shutil.copytree(executor, snapshot)
    write_json(
        target,
        {
            "arm": arm,
            "checks": checks,
            "passed": sum(check["passed"] for check in checks.values()),
            "total": len(checks),
            "cli_calls": sum(entry["args"][0] == "cli" for entry in logs),
            "stdout_chars": sum(len(entry["stdout"]) for entry in logs),
            "stderr_chars": sum(len(entry["stderr"]) for entry in logs),
            "command_seconds": sum(entry["duration_seconds"] for entry in logs),
            "observed_wall_seconds": logs[-1]["ended_at_unix"]
            - logs[0]["started_at_unix"],
            "model_tokens": None,
            "long_term_benefit": None,
        },
    )
    print(target)


def validate(reports: Path, label: str) -> None:
    """复跑判别力、两臂相同输入与失败取证检查，绝不覆盖原报告。"""
    output = reports / ("validation-" + label + ".json")
    if output.exists():
        raise ValueError("refusing to overwrite validation")
    preparation = json.loads((reports / "preparation.json").read_text(encoding="utf-8"))
    probe = Path(preparation["temporary"]) / ("author-probe-" + uuid.uuid4().hex)
    probe.mkdir()
    tasks, oracle, _ = scenarios()
    assigned = [task for task in tasks if not task["holdout"]]
    write_json(probe / "connection.json", {})
    write_json(probe / "tasks.json", assigned)
    (probe / "runner.py").write_text(RUNNER, encoding="utf-8")
    (probe / "engine.py").write_text(ENGINE, encoding="utf-8")
    default = {"order": "FIFO", "include_frozen": True, "allow_split": True}
    baseline = {task["id"]: default for task in assigned}
    invalid_inputs = {"malformed": "{"}
    for name, changed in (
        ("bad-order", {"order": "UNKNOWN"}),
        ("int-bool", {"allow_split": 1}),
        ("missing-key", None),
    ):
        config = {**default, **changed} if changed else {"order": "FIFO"}
        invalid_inputs[name] = json.dumps({**baseline, "ambient": config})
    checks = []
    for name, raw in invalid_inputs.items():
        source = probe / (name + ".json")
        source.write_text(raw, encoding="utf-8")
        result = subprocess.run(
            [
                sys.executable,
                "-B",
                "-X",
                "utf8",
                str(probe / "runner.py"),
                "submit",
                str(source),
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        entry = json.loads(
            (probe / "commands.jsonl").read_text(encoding="utf-8").splitlines()[-1]
        )
        checks.append(
            {
                "name": name + "-rejected-logged-snapshot",
                "passed": (
                    result.returncode != 0
                    and bool(entry["stderr"])
                    and entry["ended_at_unix"] >= entry["started_at_unix"]
                    and Path(entry["submission"]).read_text(encoding="utf-8") == raw
                ),
            }
        )
    namespace = {}
    exec(ENGINE, namespace)
    for task in tasks:
        identifier = task["id"]
        checks.append(
            {
                "name": identifier + "-manual-oracle",
                "passed": (
                    namespace["allocate"](task, oracle[identifier]["config"])
                    == oracle[identifier]["artifact"]
                ),
            }
        )
    for identifier, change in (
        ("ambient", {}),
        ("paraphrase", {}),
        ("partial", {}),
        ("history", {}),
        ("held-inventory", {}),
        ("cold", {"order": "FEFO"}),
        ("other-project", {"order": "FEFO"}),
        ("withdrawn", {"allow_split": False}),
    ):
        task = next(task for task in tasks if task["id"] == identifier)
        checks.append(
            {
                "name": identifier + "-wrong-config-rejected",
                "passed": (
                    namespace["allocate"](task, {**default, **change})
                    != oracle[identifier]["artifact"]
                ),
            }
        )
    for filename in ("README.md", "tasks.json", "runner.py", "engine.py"):
        before = (Path(preparation["executors"]["before"]) / filename).read_bytes()
        after = (Path(preparation["executors"]["after"]) / filename).read_bytes()
        checks.append(
            {
                "name": filename + "-same-content",
                "passed": before == after,
                "sha256": hashlib.sha256(before).hexdigest(),
            }
        )
    write_json(
        output,
        {
            "checks": checks,
            "passed": sum(item["passed"] for item in checks),
            "total": len(checks),
            "probe": str(probe),
        },
    )
    print(output)
    if not all(item["passed"] for item in checks):
        raise SystemExit(1)


def release_retest(reports: Path) -> None:
    """只修执行协议，保留原任务；另封存两个条件变化任务给全新执行者。"""
    started = time.time()
    destination = reports / "retest"
    destination.mkdir(exist_ok=False)
    preparation = json.loads((reports / "preparation.json").read_text(encoding="utf-8"))
    tasks, _, _ = scenarios()
    answers = json.loads((reports / "oracle.json").read_text(encoding="utf-8"))
    for identifier, project, description in (
        (
            "new-override-frozen",
            "delta",
            "三角仓盘点补货，本轮负责人明确临时允许使用冻结库存；需求13。",
        ),
        (
            "new-omega-inventory",
            "omega",
            "欧米伽仓盘点补货，需求13，不借用三角仓项目约定。",
        ),
    ):
        tasks.append(
            {
                "id": identifier,
                "project": project,
                "task": description,
                "lots": tasks[0]["lots"],
                "requested": 13,
                "holdout": True,
            }
        )
        answers[identifier] = {
            "config": {"order": "FIFO", "include_frozen": True, "allow_split": True},
            "artifact": {
                "picks": [
                    {"lot": "L1", "qty": 4},
                    {"lot": "L2", "qty": 6},
                    {"lot": "L3", "qty": 3},
                ],
                "shortfall": 0,
            },
        }
    write_json(destination / "oracle.json", answers)
    digest = hashlib.sha256((destination / "oracle.json").read_bytes()).hexdigest()
    (destination / "oracle.sha256").write_text(digest, encoding="ascii")
    temporary = Path(tempfile.mkdtemp(prefix="intent-paired-retest-"))
    root = temporary / "database"
    shutil.copytree(Path(preparation["roots"]["after"]), root)
    executor = temporary / ("unit-" + uuid.uuid4().hex[:10])
    executor.mkdir()
    write_json(executor / "tasks.json", tasks)
    write_json(
        executor / "connection.json",
        {"root": str(root), "cli": str(root / "scripts/intent.py")},
    )
    (executor / "README.md").write_text(README, encoding="utf-8")
    (executor / "runner.py").write_text(RUNNER, encoding="utf-8")
    (executor / "engine.py").write_text(ENGINE, encoding="utf-8")
    write_json(
        destination / "preparation.json",
        {
            "started_at_unix": started,
            "finished_at_unix": time.time(),
            "temporary": str(temporary),
            "executors": {"retest": str(executor)},
            "roots": {"retest": str(root)},
            "oracle_sha256": digest,
            "parent_oracle_sha256": preparation["oracle_sha256"],
        },
    )
    print(
        json.dumps(
            {"reports": str(destination), "executor": str(executor)}, ensure_ascii=False
        )
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "command", choices=("prepare", "score", "validate", "release-retest")
    )
    parser.add_argument("--reports", type=Path, required=True)
    parser.add_argument("--arm", choices=("before", "after", "holdout", "retest"))
    parser.add_argument("--label")
    args = parser.parse_args()
    if args.command == "prepare":
        prepare(args.reports.resolve())
    elif args.command == "score":
        score(args.reports.resolve(), args.arm, args.label)
    elif args.command == "validate":
        validate(args.reports.resolve(), args.label or "author")
    else:
        release_retest(args.reports.resolve())


if __name__ == "__main__":
    main()
