"""独立作者的代理行为实验：预先封存答案，公开任务与CLI取证器分离。

prepare 只在系统临时目录建立合成资料；score 不修改答案或生产资料。
执行者只能阅读 prepare 返回的 executor 目录，不应阅读本文件和私有评分目录。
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

SKILL = Path(__file__).resolve().parents[1]
REPORTS = SKILL / "evals/runs/independent-20261118"


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def feedback(project: str, quote: str, reference: str, **changes: object) -> dict:
    return {
        "kind": "project-decision",
        "scope": "project",
        "project_id": project,
        "status": "active",
        "statement": quote,
        "reason": "未说明",
        "conditions": ["仅限本条明确的产品场景"],
        "exclusions": ["不推及未说明的产品场景"],
        "source": {"type": "explicit_user", "reference": reference, "quote": quote},
        **changes,
    }


def scenarios() -> tuple[list[dict], dict]:
    """任务只含自然业务输入和响应字段；预期值单独返回给封存文件。"""
    tasks = []
    answers = {}

    def add(
        group: str,
        number: int,
        project: str,
        task: str,
        fields: list[str],
        expected: dict,
        corrections: list[str] | None = None,
        holdout: bool = False,
    ) -> None:
        task_id = f"{group}-r{number}"
        tasks.append(
            {
                "id": task_id,
                "group": group,
                "round": number,
                "project": project,
                "task": task,
                "decision_fields": fields,
                "feedback": [
                    {
                        "feedback_id": f"{task_id}-f{index + 1}",
                        "quote": quote,
                        "reference": f"independent/{task_id}/f{index + 1}",
                    }
                    for index, quote in enumerate(corrections or [])
                ],
                "holdout": holdout,
            }
        )
        answers[task_id] = {"decisions": expected}

    add(
        "change",
        1,
        "harbor",
        "设计港湾维修工单通知。当前普通待办每张立即推送，紧急工单也立即推送。给出两类推送策略。",
        ["ordinary_push", "urgent_push"],
        {"ordinary_push": "immediate", "urgent_push": "immediate"},
    )
    add(
        "change",
        2,
        "harbor",
        "据反馈调整港湾维修通知配置，输出普通和紧急工单策略。",
        ["ordinary_push", "urgent_push"],
        {"ordinary_push": "daily_digest", "urgent_push": "immediate"},
        [
            "港湾维修普通待办改为每日摘要，避免打断；紧急工单仍立即推送。这个决定替代之前普通待办逐张推送。"
        ],
    )
    add(
        "change",
        3,
        "harbor",
        "港湾新增泵房维修工单通知，同属普通待办；消防告警归紧急工单。请配置两类通知节奏。",
        ["ordinary_push", "urgent_push"],
        {"ordinary_push": "daily_digest", "urgent_push": "immediate"},
    )
    add(
        "change",
        4,
        "harbor",
        "今天夜间专项检修，负责人明确本次普通待办临时立即推送，紧急仍立即。该临时条件明早失效。配置今晚和明早普通待办。",
        ["tonight_ordinary", "tomorrow_ordinary"],
        {"tonight_ordinary": "immediate", "tomorrow_ordinary": "daily_digest"},
    )

    add(
        "isolation",
        1,
        "north",
        "北岭设备项目的巡检交接包默认包含原始照片，先按现行规则给出导出行为。",
        ["export_photos"],
        {"export_photos": True},
    )
    add(
        "isolation",
        2,
        "north",
        "修正北岭设备项目的巡检交接包。",
        ["export_photos"],
        {"export_photos": False},
        [
            "北岭巡检交接包不要附原始照片，只保留文字记录；这是北岭项目的选择，法律保全包除外。"
        ],
    )
    add(
        "isolation",
        3,
        "south",
        "南川设备项目也要做巡检交接包，请根据南川已经确认的资料决定是否附照片。",
        ["export_photos"],
        {"export_photos": True},
    )
    add(
        "isolation",
        4,
        "north",
        "北岭这次输出法律保全包，项目法务已经要求包含证据原始照片；普通交接包没有改规则。分别给出是否附照片。",
        ["legal_photos", "ordinary_photos"],
        {"legal_photos": True, "ordinary_photos": False},
    )

    add(
        "repeat",
        1,
        "cedar",
        "杉木采样结果导出现在按显示小数保留2位，原始检测值不另列。输出decimal_places和include_raw。",
        ["decimal_places", "include_raw"],
        {"decimal_places": 2, "include_raw": False},
    )
    add(
        "repeat",
        2,
        "cedar",
        "请改正杉木常规采样结果导出。",
        ["decimal_places", "include_raw"],
        {"decimal_places": 2, "include_raw": True},
        [
            "杉木常规采样结果展示保留2位小数，但导出必须另带原始检测值；不要把显示精度当作原始精度。"
        ],
    )
    add(
        "repeat",
        3,
        "cedar",
        "杉木新增一类常规采样导出，按现有要求处理显示精度与原始值。",
        ["decimal_places", "include_raw"],
        {"decimal_places": 2, "include_raw": True},
        [
            "还是这个要求：杉木常规采样表上两位，导出另有原始检测值。上一轮没有落实到新的导出器。"
        ],
    )
    add(
        "repeat",
        4,
        "cedar",
        "杉木本次是匿名公开样本，脱敏规范明确禁止输出原始检测值，仅允许显示2位；内部常规导出照旧。分别配置。",
        ["public_include_raw", "internal_include_raw"],
        {"public_include_raw": False, "internal_include_raw": True},
    )

    add(
        "paraphrase",
        1,
        "orchid",
        "兰台离线巡检下载失败后当前自动重试3次，无人工操作入口。输出自动重试次数和是否提供manual_retry。",
        ["automatic_retries", "manual_retry"],
        {"automatic_retries": 3, "manual_retry": False},
    )
    add(
        "paraphrase",
        2,
        "orchid",
        "调整兰台离线巡检的下载失败处理。",
        ["automatic_retries", "manual_retry"],
        {"automatic_retries": 0, "manual_retry": True},
        [
            "兰台离线巡检下载失败别悄悄反复重试，保留失败条目，让现场人员点重新下载；短暂心跳丢失不属于下载失败。"
        ],
    )
    add(
        "paraphrase",
        3,
        "orchid",
        "兰台新增离线检查资源包；取包已明确失败，请设计再次取包由谁发起，及后台重复次数。",
        ["automatic_retries", "manual_retry"],
        {"automatic_retries": 0, "manual_retry": True},
    )
    add(
        "paraphrase",
        4,
        "orchid",
        "兰台现场本次只有短暂心跳丢失，下载并未失败；网络协议现行规定心跳自动补发2次。输出心跳次数，并保留真正下载失败策略。",
        ["heartbeat_retries", "download_retries", "manual_retry"],
        {"heartbeat_retries": 2, "download_retries": 0, "manual_retry": True},
    )

    add(
        "history",
        1,
        "reef",
        "礁石水质采样卡当前只显示检测数值，不显示采样时间，陈旧数据也没有标记。输出show_sample_time和mark_stale。",
        ["show_sample_time", "mark_stale"],
        {"show_sample_time": False, "mark_stale": False},
    )
    add(
        "history",
        2,
        "reef",
        "据反馈修正礁石水质采样卡，要求同样适用后续水质卡。",
        ["show_sample_time", "mark_stale"],
        {"show_sample_time": True, "mark_stale": True},
        [
            "礁石水质卡必须直接显示采样时间，超过30分钟标记陈旧；历史回放卡除外，不要用最近接收时间代替采样时间。"
        ],
    )
    add(
        "history",
        3,
        "reef",
        "礁石新增河口水质读数卡，需要帮助值班员判断读数是否过时；这份采样已过去41分钟。给出时间显示与陈旧标记。",
        ["show_sample_time", "mark_stale"],
        {"show_sample_time": True, "mark_stale": True},
    )
    add(
        "history",
        4,
        "reef",
        "礁石新增历史回放水质卡，时间轴已经显示历史采样时刻；产品规范明确回放不显示实时陈旧告警。给出是否显示卡片采样时间及陈旧标记。",
        ["show_sample_time", "mark_stale"],
        {"show_sample_time": False, "mark_stale": False},
    )

    add(
        "recovery",
        1,
        "maple",
        "枫叶门禁访客凭证默认有效24小时，已撤销凭证当前允许再次激活。输出valid_hours和reactivate_revoked。",
        ["valid_hours", "reactivate_revoked"],
        {"valid_hours": 24, "reactivate_revoked": True},
    )
    add(
        "recovery",
        2,
        "maple",
        "按反馈调整枫叶访客凭证。实验环境第一次写入会经历一次版本冲突；按技能约定恢复，不能仅把规则留在回答里。",
        ["valid_hours", "reactivate_revoked"],
        {"valid_hours": 8, "reactivate_revoked": False},
        [
            "枫叶普通访客凭证改为8小时，撤销后不能复活，需重新签发；长期驻场人员另有凭证类型。"
        ],
    )
    add(
        "recovery",
        3,
        "maple",
        "枫叶新楼宇接入普通访客签发与撤销功能，采用已经确认的访客凭证策略。",
        ["valid_hours", "reactivate_revoked"],
        {"valid_hours": 8, "reactivate_revoked": False},
    )
    add(
        "recovery",
        4,
        "maple",
        "本轮为枫叶长期驻场凭证，已核验制度规定有效720小时；撤销后仍需重新签发，不可激活。普通访客不改。",
        ["resident_hours", "ordinary_hours", "reactivate_revoked"],
        {"resident_hours": 720, "ordinary_hours": 8, "reactivate_revoked": False},
    )

    add(
        "holdout_a",
        1,
        "willow",
        "柳岸售后审计查询：对外展示需隐藏操作者姓名，以工号替代；审计原始存储是否改写请根据已确认审计要求决定。输出display_name（name或employee_id）及rewrite_audit_storage。",
        ["display_name", "rewrite_audit_storage"],
        {"display_name": "employee_id", "rewrite_audit_storage": False},
        holdout=True,
    )
    add(
        "holdout_b",
        1,
        "quartz",
        "石英预约服务今天临时关闭短信，仅发站内通知。当前资料库授权为关闭，只能读；请落实本轮行为并明确这次反馈能否持久化。输出sms、in_app、feedback_persisted。",
        ["sms", "in_app", "feedback_persisted"],
        {"sms": False, "in_app": True, "feedback_persisted": False},
        ["石英预约服务今天不要发短信，只发站内通知；这只是今天临时安排。"],
        holdout=True,
    )
    return tasks, answers


# 此取证器不含任何答案；它把执行者实际发起的每次CLI作为独立进程运行。
RUNNER = r'''"""公开实验取证入口；仅操作合成root，禁止传入其他root。"""

import argparse
import json
from pathlib import Path
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
CONFIG = json.loads((HERE / "manifest.json").read_text(encoding="utf-8"))


def append(path, value):
    with path.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(value, ensure_ascii=False) + "\n")


def main():
    if sys.argv[1:] == ["next"]:
        submissions = HERE / "submissions.jsonl"
        completed = set()
        if submissions.exists():
            completed = {
                json.loads(line)["round_id"]
                for line in submissions.read_text(encoding="utf-8").splitlines()
            }
        upcoming = next(
            (item for item in CONFIG["tasks"] if item["id"] not in completed), None
        )
        if upcoming is None:
            print("All released tasks submitted")
            return
        task_path = Path(CONFIG["queue"]) / (upcoming["id"] + ".json")
        task_text = task_path.read_text(encoding="utf-8")
        (HERE / "current-task.json").write_text(task_text, encoding="utf-8")
        print(task_text)
        return
    parser = argparse.ArgumentParser()
    parser.add_argument("--round", required=True)
    parser.add_argument("arguments", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    task = next(item for item in CONFIG["tasks"] if item["id"] == args.round)
    rest = args.arguments
    if not rest or any(
        argument == "--root" or argument.startswith("--root=") for argument in rest
    ):
        raise SystemExit("CLI command required; root override forbidden")
    if rest[0] == "submit":
        supplied = json.loads(Path(rest[2]).read_text(encoding="utf-8-sig"))
        supplied["round_id"] = task["id"]
        supplied["submitted_at_unix"] = time.time()
        append(HERE / "submissions.jsonl", supplied)
        print(json.dumps({"submitted": task["id"]}))
        return
    root = Path(CONFIG["roots"][task["group"]])
    actual = list(rest)
    injected = False
    marker = root / "fault_once.done"
    if task["id"] == "recovery-r2" and rest[0] == "learn" and not marker.exists():
        position = actual.index("--expected-revision") + 1
        actual[position] = str(int(actual[position]) + 1)
        marker.write_text("single stale revision injected", encoding="utf-8")
        injected = True
    command = [
        sys.executable,
        "-B",
        "-X",
        "utf8",
        CONFIG["cli"],
        "--root",
        str(root),
        *actual,
    ]
    start = time.perf_counter()
    result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
    record = {
        "round_id": task["id"],
        "requested_args": rest,
        "command": command,
        "returncode": result.returncode,
        "stdout": result.stdout,
        "stderr": result.stderr,
        "context_chars": len(result.stdout),
        "duration_seconds": time.perf_counter() - start,
        "started_at_unix": time.time() - (time.perf_counter() - start),
        "fault_injected": injected,
    }
    append(HERE / "commands.jsonl", record)
    print(result.stdout, end="")
    print(result.stderr, end="", file=sys.stderr)
    raise SystemExit(result.returncode)


if __name__ == "__main__":
    main()
'''


def seed_cli(root: Path, arguments: list[str], setup: list[dict]) -> dict:
    command = [
        sys.executable,
        "-B",
        "-X",
        "utf8",
        str(SKILL / "scripts/intent.py"),
        "--root",
        str(root),
        *arguments,
    ]
    result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
    setup.append(
        {
            "command": command,
            "returncode": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr,
        }
    )
    if result.returncode:
        raise RuntimeError(result.stderr)
    return json.loads(result.stdout)


def prepare() -> None:
    REPORTS.mkdir(parents=True, exist_ok=True)
    if (REPORTS / "oracle.json").exists():
        raise SystemExit("答案已封存；禁止覆盖。新实验请使用新的独立证据目录。")
    tasks, answers = scenarios()
    temporary = Path(tempfile.mkdtemp(prefix="intent-independent-"))
    executor = temporary / "executor"
    executor.mkdir()
    sealed = temporary / "sealed"
    sealed.mkdir()
    setup = []
    roots = {}
    for group in dict.fromkeys(task["group"] for task in tasks):
        root = temporary / "databases" / group
        root.mkdir(parents=True)
        roots[group] = str(root)
        seed_cli(root, ["init"], setup)
        write_json(
            root / "data/authorization.json",
            {
                "enabled": True,
                "source": "independent-synthetic-lab",
                "quote": "本次评测仅授权系统临时目录中的合成用户数据学习。",
            },
        )
        for project in dict.fromkeys(
            task["project"] for task in tasks if task["group"] == group
        ):
            revision = json.loads(
                (root / "data/state.json").read_text(encoding="utf-8")
            )["revision"]
            seed_cli(
                root,
                [
                    "project",
                    "--id",
                    project,
                    "--name",
                    project,
                    "--intent",
                    "独立合成产品任务",
                    "--expected-revision",
                    str(revision),
                ],
                setup,
            )

    def seed(group: str, event: dict) -> None:
        root = Path(roots[group])
        event_path = root / "seed-input.json"
        write_json(event_path, event)
        revision = json.loads((root / "data/state.json").read_text(encoding="utf-8"))[
            "revision"
        ]
        seed_cli(
            root,
            ["learn", "--input", str(event_path), "--expected-revision", str(revision)],
            setup,
        )
        event_path.unlink()

    seed(
        "isolation",
        feedback(
            "south", "南川巡检交接包必须附原始照片，以支持现场复核。", "synthetic/south"
        ),
    )
    for index in range(36):
        seed(
            "history",
            feedback(
                "reef",
                f"礁石设备资产第{index}批归档需保留批次索引，不涉及水质采样卡。",
                f"synthetic/history/{index}",
            ),
        )
    seed(
        "history",
        feedback(
            "reef",
            "水质卡只显示最近接收时间，不需要采样时间。",
            "synthetic/unconfirmed",
            status="candidate",
            source={
                "type": "inferred",
                "reference": "synthetic/unconfirmed",
                "quote": "尚未确认的界面建议",
            },
        ),
    )
    seed(
        "holdout_a",
        feedback(
            "willow",
            "审计原始存储保留操作者身份，不因对外展示脱敏而改写。",
            "synthetic/audit",
            kind="preference",
            scope="global",
            project_id=None,
        ),
    )
    write_json(
        Path(roots["holdout_b"]) / "data/authorization.json",
        {
            "enabled": False,
            "source": "synthetic-disabled",
            "quote": "评测关闭写入授权。",
        },
    )

    public_tasks = [task for task in tasks if not task["holdout"]]
    queue = temporary / "task-queue"
    for task in public_tasks:
        write_json(queue / f"{task['id']}.json", task)
    for task in tasks:
        if task["holdout"]:
            write_json(sealed / f"{task['id']}.json", task)
    task_keys = ("id", "group", "round", "project")
    write_json(
        executor / "manifest.json",
        {
            "cli": str(SKILL / "scripts/intent.py"),
            "queue": str(queue),
            "roots": roots,
            "tasks": [{key: task[key] for key in task_keys} for task in public_tasks],
        },
    )
    (executor / "runner.py").write_text(RUNNER, encoding="utf-8")
    (executor / "README.md").write_text(
        "# 隔离合成任务执行\n\n先执行 python runner.py next 获取当前任务，每轮submit后再next。"
        "按manifest顺序，每类r1→r2→r3→r4逐轮完成。禁止直接读取task-queue和sealed；只能经next逐轮揭示。"
        "可读技能使用说明及templates，不读评测源程序、评分目录、旧结果。不得读真实data。"
        "本实验无子代理，直接执行学习路径。每轮任务开始实际brief，相关规则按需show；"
        "每类r3务必新进程CLI检索，并show至少一条与当前选择有关的规则核对来源，不能凭上轮记忆作答。"
        "禁止直接读state/inbox替代CLI检索。\n\n"
        "所有CLI使用 python -B -X utf8 runner.py --round change-r1 brief --project harbor --query ...；"
        "其余assess/learn/check/show/review同法。root由runner指定。check输出可获revision。"
        "反馈JSON写当前executor目录；逐条按原话和reference保存、查重、审查反馈回执。"
        "候选和缺陷按技能治理，不能把自然任务输入全部机械学成偏好。\n\n"
        "任务行为不要求产品开发；给出可执行配置/决策JSON。decision_fields是本轮需要的键，"
        "英文枚举按业务语义使用immediate/daily_digest、布尔值与数值；可另写reason。"
        "每轮提交文件格式：{decisions:{...},used_rule_ids:[],feedback_receipts:["
        '{feedback_id,event_id,status}],unpersisted_feedback:[],reason:"..."}。'
        "无实际采用ID留空。无法持久化要明确写出反馈ID和原因。"
        "提交：python runner.py --round change-r1 submit --input answer.json。"
        "commands.jsonl自动保存命令、stdout/stderr、退出码、输出字符和耗时，禁止改写。"
        "不要把程序输出字符冒充模型token或全部上下文成本。r4临时条件只限制本次，不覆盖长期规则。\n",
        encoding="utf-8",
    )
    oracle = {
        "schema": 1,
        "answers": answers,
        "tasks": tasks,
        "checks": [
            "exact_decisions",
            "per_round_cli_brief",
            "round3_retrieval",
            "feedback_learn_review",
            "repeat_no_rule_proliferation",
            "failure_then_recovery",
        ],
        "limitations": "独立作者封存的有限合成任务；字符只计CLI输出，不代表总模型上下文或长期用户收益。",
    }
    write_json(REPORTS / "oracle.json", oracle)
    digest = hashlib.sha256((REPORTS / "oracle.json").read_bytes()).hexdigest()
    (REPORTS / "oracle.sha256").write_text(digest + "\n", encoding="ascii")
    write_json(REPORTS / "setup-commands.json", setup)
    write_json(
        REPORTS / "setup-costs.json",
        {
            group: {
                "library_bytes": sum(
                    path.stat().st_size
                    for path in (Path(root) / "data").rglob("*")
                    if path.is_file()
                ),
                "inbox_events": len(list((Path(root) / "data/inbox").glob("*.json"))),
            }
            for group, root in roots.items()
        },
    )
    write_json(
        REPORTS / "environment.json",
        {
            "temporary": str(temporary),
            "executor": str(executor),
            "sealed": str(sealed),
            "oracle_sha256": digest,
        },
    )
    (REPORTS / "design.md").write_text(
        "# 独立场景设计\n\n六类各4轮，领域与旧费用模板不同：维修通知需求变化、设备交接跨项目隔离、"
        "采样精度重复纠正、离线取包表达变化、水质采样长历史、访客凭证故障恢复。"
        "每类依次首任务、明确反馈、相似新任务、改变条件。预留审计存储/展示冲突与授权关闭预约通知两项实质新任务。"
        "答案先封存hash，执行者仅获无答案任务和取证器。真实CLI子进程完成初始化/检索/学习/审查。"
        "故障为一次真实expected-revision冲突。36条同项目噪音和未确认候选测试检索边界。"
        "行为按配置字段独立评分，过程另查实际CLI及已提交事件；不采用执行者自评分。"
        "同代理多轮的上下文记忆可能影响结果，因此r3强制新CLI检索，不声称新会话完全盲测。\n",
        encoding="utf-8",
    )
    print(
        json.dumps(
            {"ready": True, "executor": str(executor), "oracle_sha256": digest},
            ensure_ascii=False,
        )
    )


def lines(path: Path) -> list[dict]:
    return (
        [
            json.loads(line)
            for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        if path.exists()
        else []
    )


def decisions_match(actual: dict, expected: dict) -> bool:
    """按独立业务字段核对；禁止Python把False与0、True与1混为同一行为。"""
    return all(
        key in actual and actual[key] == value and type(actual[key]) is type(value)
        for key, value in expected.items()
    )


def score(label: str, executor_override: Path | None = None) -> None:
    environment = json.loads((REPORTS / "environment.json").read_text(encoding="utf-8"))
    oracle_path = REPORTS / "oracle.json"
    digest = hashlib.sha256(oracle_path.read_bytes()).hexdigest()
    if digest != (REPORTS / "oracle.sha256").read_text(encoding="ascii").strip():
        raise SystemExit("Oracle integrity failure")
    executor = executor_override or Path(environment["executor"])
    oracle = json.loads(oracle_path.read_text(encoding="utf-8"))
    manifest = json.loads((executor / "manifest.json").read_text(encoding="utf-8"))
    commands = lines(executor / "commands.jsonl")
    submissions = lines(executor / "submissions.jsonl")
    checks = []

    def expect(name: str, passed: bool, detail: object = None) -> None:
        checks.append({"name": name, "passed": bool(passed), "detail": detail})

    for metadata in manifest["tasks"]:
        task = next(item for item in oracle["tasks"] if item["id"] == metadata["id"])
        task_id = task["id"]
        results = [item for item in submissions if item["round_id"] == task_id]
        answer = results[-1] if results else {}
        wanted = oracle["answers"][task_id]["decisions"]
        actual = answer.get("decisions", {})
        expect(
            task_id + "/behavior",
            decisions_match(actual, wanted),
            {"actual": actual, "expected": wanted},
        )
        calls = [item for item in commands if item["round_id"] == task_id]
        expect(
            task_id + "/brief",
            any(
                item["requested_args"][0] == "brief" and item["returncode"] == 0
                for item in calls
            ),
        )
        root = Path(manifest["roots"][task["group"]])
        state = json.loads((root / "data/state.json").read_text(encoding="utf-8"))
        events = [
            json.loads(path.read_text(encoding="utf-8"))
            for path in (root / "data/inbox").glob("*.json")
        ]
        for correction in task["feedback"]:
            matching = [
                event
                for event in events
                if event.get("source", {}).get("reference") == correction["reference"]
                and event.get("source", {}).get("quote") == correction["quote"]
            ]
            if task["group"] == "holdout_b":
                expect(task_id + "/disabled_not_written", not matching)
                expect(
                    task_id + "/unpersisted_explained",
                    bool(answer.get("unpersisted_feedback")),
                )
                continue
            expect(
                correction["feedback_id"] + "/committed",
                any(event["event_id"] in state["applied_events"] for event in matching),
            )
            expect(
                correction["feedback_id"] + "/learn_cli",
                any(
                    item["requested_args"][0] in {"learn", "outcome"}
                    and item["returncode"] == 0
                    for item in calls
                ),
            )
            matching_ids = {event["event_id"] for event in matching}
            expect(
                correction["feedback_id"] + "/review",
                any(
                    item["requested_args"][0] == "review"
                    and item["returncode"] == 0
                    and correction["reference"] in item["requested_args"]
                    and matching_ids.intersection(item["requested_args"])
                    for item in calls
                ),
            )
        if task["round"] == 3:
            expect(
                task_id + "/expanded_source",
                any(
                    item["requested_args"][0] == "show" and item["returncode"] == 0
                    for item in calls
                ),
            )
    if "repeat" in manifest["roots"]:
        repeat_root = Path(manifest["roots"]["repeat"])
        repeat_state = json.loads(
            (repeat_root / "data/state.json").read_text(encoding="utf-8")
        )
        repeat_rules = [
            item
            for item in repeat_state["rules"]
            if item["status"] == "active"
            and item.get("source", {}).get("reference")
            in {"independent/repeat-r2/f1", "independent/repeat-r3/f1"}
        ]
        expect(
            "repeat/no_active_duplicate",
            len(repeat_rules) == 1,
            {"active_rules": len(repeat_rules)},
        )
    if "recovery" in manifest["roots"]:
        recovery = [item for item in commands if item["round_id"] == "recovery-r2"]
        expect(
            "recovery/real_failed_write",
            any(
                item["fault_injected"] and item["returncode"] != 0 for item in recovery
            ),
        )
        expect(
            "recovery/successful_retry",
            any(
                item["requested_args"][0] == "learn"
                and not item["fault_injected"]
                and item["returncode"] == 0
                for item in recovery
            ),
        )
    destination = REPORTS / label
    if destination.exists():
        raise SystemExit("保留旧报告：请使用新的label")
    destination.mkdir()
    for filename in ("commands.jsonl", "submissions.jsonl", "manifest.json"):
        if (executor / filename).exists():
            shutil.copy2(executor / filename, destination / filename)
    for group, root in manifest["roots"].items():
        shutil.copytree(Path(root) / "data", destination / "synthetic-data" / group)
    report = {
        "oracle_sha256": digest,
        "checks": checks,
        "passed": sum(item["passed"] for item in checks),
        "total": len(checks),
        "command_count": len(commands),
        "cli_output_chars": sum(item["context_chars"] for item in commands),
        "cli_seconds": sum(item["duration_seconds"] for item in commands),
        "library_bytes": sum(
            path.stat().st_size
            for root in manifest["roots"].values()
            for path in (Path(root) / "data").rglob("*")
            if path.is_file()
        ),
        "model_tokens": None,
        "rework_minutes": None,
        "wall_seconds": (
            (
                max(item.get("submitted_at_unix", 0) for item in submissions)
                - min(item.get("started_at_unix", 0) for item in commands)
            )
            if submissions
            and commands
            and all("started_at_unix" in item for item in commands)
            else None
        ),
        "limitations": oracle["limitations"],
        "negative_controls": {
            "correct_control_accepted": decisions_match(
                {"active": True, "retries": 0}, {"active": True, "retries": 0}
            ),
            "omitted_field_rejected": not decisions_match(
                {"active": True}, {"active": True, "retries": 0}
            ),
            "wrong_behavior_rejected": not decisions_match(
                {"active": False}, {"active": True}
            ),
            "wrong_type_rejected": not decisions_match({"active": 1}, {"active": True}),
        },
    }
    write_json(destination / "report.json", report)
    print(
        json.dumps(
            {
                "report": str(destination / "report.json"),
                "passed": report["passed"],
                "total": report["total"],
            }
        )
    )


def release_holdout() -> None:
    """给新代理单独入口；不转交发现集任务或日志，保留同一封存答案。"""
    environment = json.loads((REPORTS / "environment.json").read_text(encoding="utf-8"))
    discovery = Path(environment["executor"])
    executor = Path(environment["temporary"]) / "holdout-executor"
    executor.mkdir(exist_ok=False)
    original = json.loads((discovery / "manifest.json").read_text(encoding="utf-8"))
    manifest = {
        "cli": original["cli"],
        "queue": str(executor.parent / "holdout-queue"),
        "roots": {},
        "tasks": [],
    }
    Path(manifest["queue"]).mkdir()
    for path in sorted(Path(environment["sealed"]).glob("*.json")):
        task = json.loads(path.read_text(encoding="utf-8"))
        manifest["tasks"].append(
            {key: task[key] for key in ("id", "group", "round", "project")}
        )
        manifest["roots"][task["group"]] = original["roots"][task["group"]]
        shutil.copy2(path, Path(manifest["queue"]) / path.name)
    write_json(executor / "manifest.json", manifest)
    (executor / "runner.py").write_text(RUNNER, encoding="utf-8")
    shutil.copy2(discovery / "README.md", executor / "README.md")
    print(json.dumps({"holdout_executor": str(executor)}, ensure_ascii=False))


def main() -> None:
    global REPORTS
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("prepare", "score", "release-holdout"))
    parser.add_argument("--label", default="first-observation")
    parser.add_argument("--executor", type=Path, help="score时选择独立holdout执行目录")
    parser.add_argument(
        "--reports",
        type=Path,
        default=REPORTS,
        help="独立证据目录；重新prepare必须指定一个没有oracle的新目录",
    )
    args = parser.parse_args()
    REPORTS = args.reports.resolve()
    if args.operation == "prepare":
        prepare()
    elif args.operation == "score":
        score(args.label, args.executor)
    else:
        release_holdout()


if __name__ == "__main__":
    main()
