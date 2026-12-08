"""用已有 MySQL 二进制在新建的回环临时实例回放已审查的迁移，默认仅输出计划。"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import socket
import subprocess
import tempfile
import time
from pathlib import Path

from mysql_dump import tokens


def reviewed_sql(path: Path) -> str:
    """拒绝明显的系统库/实例管理操作；这只是防误用检查，不是任意 SQL 的安全沙箱。"""
    text = path.read_text(encoding="utf-8-sig")
    items = tokens(text)
    for index, token in enumerate(items):
        word = token.raw.strip("`").upper()
        if token.kind == "executable-comment":
            # 检查版本化代码中的管理语句，避免普通注释被错误当作运行指令。
            inner = re.sub(r"^/\*!\d*\s*|\*/$", "", token.raw)
            for inner_token in tokens(inner):
                if inner_token.raw.strip("`").upper() in {
                    "MYSQL",
                    "SYS",
                    "PERFORMANCE_SCHEMA",
                    "INFORMATION_SCHEMA",
                }:
                    raise ValueError("版本化 SQL 访问系统库；请使用受审查的业务库种子")
        if token.kind in {"word", "identifier"} and word in {"MYSQL", "SYS", "PERFORMANCE_SCHEMA"}:
            raise ValueError("回放输入不能操作系统库")
        if token.kind == "word" and word in {
            "SHUTDOWN",
            "RESTART",
            "INSTALL",
            "UNINSTALL",
            "SOURCE",
        }:
            raise ValueError("回放输入包含不允许的实例管理/客户端命令")
        if token.kind == "word" and word in {"OUTFILE", "DUMPFILE"}:
            raise ValueError("回放输入不能写 OUTFILE/DUMPFILE")
        if (
            word in {"USER", "ROLE", "PLUGIN", "COMPONENT", "SERVER"}
            and index
            and items[index - 1].raw.upper() in {"CREATE", "ALTER", "DROP"}
        ):
            raise ValueError("回放输入不能管理实例账号/插件")
        if word == "GLOBAL" and index and items[index - 1].raw.upper() == "SET":
            raise ValueError("回放输入不能修改全局参数")
    if re.search(r"(?m)^\s*(?:\\[.!]|system\b|connect\b|tee\b)", text, re.IGNORECASE):
        raise ValueError("回放输入含原生客户端命令")
    return text


def run_process(
    arguments: list[str], *, data: str | None = None, timeout: float = 60
) -> subprocess.CompletedProcess:
    """二进制与 SQL 分别通过 argv/stdin 传递，不使用 shell 拼接。"""
    result = subprocess.run(
        arguments,
        input=data,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
        check=False,
    )
    if result.returncode:
        raise RuntimeError(f"进程退出 {result.returncode}: {result.stderr[-2000:]}")
    return result


def parse_expectations(values: list[str]) -> list[tuple[str, str]]:
    """格式为 expected::SELECT ...；只接受一条只读 SELECT，用于结果而非固定文案验证。"""
    result = []
    for value in values:
        expected, separator, query = value.partition("::")
        parts = tokens(query)
        if not separator or not parts or parts[0].raw.upper() != "SELECT":
            raise ValueError("expect-scalar 格式需为 expected::SELECT ...")
        if any(token.raw == ";" for token in parts):
            raise ValueError("标量断言只能有一条不带分号的 SELECT")
        result.append((expected, query))
    return result


def verify(args: argparse.Namespace) -> dict:
    mysql = args.mysql.resolve(strict=True)
    mysqld = args.mysqld.resolve(strict=True)
    seed = reviewed_sql(args.seed)
    migration = reviewed_sql(args.migration)
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,63}", args.database):
        raise ValueError("database 必须是简单业务库名")
    if args.database.lower() in {"mysql", "sys", "performance_schema", "information_schema"}:
        raise ValueError("不能使用系统库名")
    if not re.fullmatch(r"\d+\.\d+\.\d+", args.expected_version):
        raise ValueError("expected-version 必须是完整的 major.minor.patch")
    expectations = parse_expectations(args.expect_scalar)
    report = {
        "schema_version": 1,
        "mode": "execute" if args.execute else "plan-only",
        "database": args.database,
        "expected_version": args.expected_version,
        "inputs": {
            "seed_sha256": hashlib.sha256(args.seed.read_bytes()).hexdigest(),
            "migration_sha256": hashlib.sha256(args.migration.read_bytes()).hexdigest(),
        },
        "existing_database_connections": False,
        "checks": [],
        "runtime_directory": None,
        "status": "planned",
        "process_stopped": None,
    }
    if not args.execute:
        return report
    version_output = run_process([str(mysqld), "--no-defaults", "--version"]).stdout
    version_match = re.search(r"\bVer\s+(\d+\.\d+\.\d+)\b", version_output)
    if not version_match or version_match[1] != args.expected_version:
        raise ValueError("mysqld 版本与目标版本不一致，未初始化或启动任何实例")

    root = Path(tempfile.mkdtemp(prefix="release-preparer-mysql-"))
    report["runtime_directory"] = str(root)
    marker = root / "owned-by-release-preparer"
    marker.write_text("isolated-local-verification\n", encoding="utf-8")
    process = None
    log_handle = None
    identity = None
    verified_identity = False
    client = None
    try:
        # 先获取空闲回环端口，随后释放给 mysqld；若被其他进程抢占，启动检查会失败而非连接它。
        with socket.socket() as listener:
            listener.bind(("127.0.0.1", 0))
            port = listener.getsockname()[1]
        datadir = root / "data"
        common = [
            str(mysqld),
            "--no-defaults",
            f"--basedir={mysqld.parent.parent}",
            f"--datadir={datadir}",
        ]
        run_process(common + ["--initialize-insecure", "--console"], timeout=args.timeout)
        log_handle = (root / "server.log").open("w", encoding="utf-8")
        process = subprocess.Popen(
            common
            + [
                f"--port={port}",
                "--bind-address=127.0.0.1",
                "--mysqlx=0",
                "--skip-log-bin",
                "--innodb-buffer-pool-size=64M",
                "--console",
            ],
            stdout=log_handle,
            stderr=subprocess.STDOUT,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
        )
        client = [
            str(mysql),
            "--no-defaults",
            "--host=127.0.0.1",
            f"--port={port}",
            "--user=root",
            "--default-character-set=utf8mb4",
            "--batch",
            "--raw",
            "--skip-column-names",
            "--binary-mode",
        ]
        deadline = time.monotonic() + min(args.timeout, 60)
        while time.monotonic() < deadline:
            if process.poll() is not None:
                raise RuntimeError("隔离 mysqld 提前退出；未向可能存在的其他实例发送 SQL")
            try:
                identity = (
                    run_process(client, data="SELECT VERSION(), @@port, @@datadir;", timeout=3)
                    .stdout.strip()
                    .split("\t")
                )
                break
            except RuntimeError:
                time.sleep(0.2)
        if not identity:
            raise RuntimeError("隔离实例未在启动时限内就绪")
        if len(identity) != 3:
            raise RuntimeError("隔离实例身份结果格式不符")
        actual_datadir = Path(identity[2]).resolve()
        if (
            identity[0] != args.expected_version
            or identity[1] != str(port)
            or actual_datadir != datadir.resolve()
        ):
            raise RuntimeError("连接身份与本次独立 datadir/端口/版本不符，停止回放")
        verified_identity = True
        report["checks"].append(
            {"name": "isolated-identity", "passed": True, "version": identity[0], "port": port}
        )
        run_process(
            client,
            data=f"CREATE DATABASE `{args.database}` CHARACTER SET utf8mb4;",
            timeout=args.timeout,
        )
        database_client = client + [f"--database={args.database}"]
        run_process(database_client, data=seed, timeout=args.timeout)
        for attempt in (1, 2):
            execution = run_process(database_client, data=migration, timeout=args.timeout)
            checks = []
            for expected, query in expectations:
                observed = run_process(
                    database_client, data=query + ";", timeout=args.timeout
                ).stdout.rstrip("\r\n")
                checks.append(
                    {
                        "query": query,
                        "expected": expected,
                        "observed": observed,
                        "passed": observed == expected,
                    }
                )
            report["checks"].append(
                {
                    "name": f"migration-attempt-{attempt}",
                    "passed": all(c["passed"] for c in checks),
                    "scalar_assertions": checks,
                    "stdout_sha256": hashlib.sha256(execution.stdout.encode()).hexdigest(),
                }
            )
            if not all(check["passed"] for check in checks):
                raise RuntimeError(f"第 {attempt} 次回放的标量断言失败")
        report["status"] = (
            "passed-with-explicit-assertions"
            if expectations
            else "executed-twice; semantics-not-asserted"
        )
    except (OSError, ValueError, RuntimeError, subprocess.TimeoutExpired) as error:
        report["status"] = "failed"
        report["error"] = str(error)
    finally:
        if process is not None and process.poll() is None:
            # 只给已验证过身份的本次进程发 SQL；连接身份未完成时，仅终止自己启动的进程。
            if verified_identity:
                try:
                    run_process(client, data="SHUTDOWN;", timeout=5)
                    process.wait(timeout=10)
                except (OSError, RuntimeError, subprocess.TimeoutExpired):
                    process.terminate()
            else:
                process.terminate()
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                report["cleanup_warning"] = "进程仍未退出，保留临时目录；请按报告核对进程后清理"
        report["process_stopped"] = process is None or process.poll() is not None
        if log_handle:
            log_handle.close()
        server_log = root / "server.log"
        if server_log.exists():
            report["server_log_tail"] = server_log.read_text(encoding="utf-8", errors="replace")[
                -3000:
            ]
        if (
            report["process_stopped"]
            and marker.is_file()
            and root.parent.resolve() == Path(tempfile.gettempdir()).resolve()
        ):
            try:
                shutil.rmtree(root)
                report["runtime_removed"] = True
            except OSError as error:
                report["runtime_removed"] = False
                report["cleanup_warning"] = str(error)
        else:
            report["runtime_removed"] = False
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mysql", type=Path, required=True)
    parser.add_argument("--mysqld", type=Path, required=True)
    parser.add_argument(
        "--seed", type=Path, required=True, help="已审查的业务表结构/明确允许的数据"
    )
    parser.add_argument("--migration", type=Path, required=True)
    parser.add_argument("--database", required=True)
    parser.add_argument("--expected-version", required=True)
    parser.add_argument(
        "--expect-scalar", action="append", default=[], help="expected::SELECT ...（不带分号）"
    )
    parser.add_argument("--timeout", type=float, default=60)
    parser.add_argument("--execute", action="store_true", help="运行独立临时实例；默认仅计划")
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.timeout <= 0:
            raise ValueError("timeout 必须大于 0")
        protected = [
            args.seed.resolve(),
            args.migration.resolve(),
            args.mysql.resolve(),
            args.mysqld.resolve(),
        ]
        if args.report.resolve() in protected:
            raise ValueError("报告不能覆盖输入或运行时文件")
        report = verify(args)
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        print(report["status"])
        if report["status"] == "failed" or report.get("process_stopped") is False:
            parser.exit(1)
    except (OSError, ValueError, RuntimeError, subprocess.TimeoutExpired) as error:
        parser.exit(2, f"未完成验证: {error}\n")


if __name__ == "__main__":
    main()
