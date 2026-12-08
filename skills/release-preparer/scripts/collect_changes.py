"""收集本地 Git 发布证据；不 fetch、不切换分支，也不修改仓库。"""

from __future__ import annotations

import argparse
import json
import subprocess
from datetime import datetime
from pathlib import Path


def git(repo: Path, *arguments: str) -> str:
    """按参数数组调用 Git，避免路径、ref 或提交文本被 shell 再解释。"""
    result = subprocess.run(
        ["git", "-C", str(repo), *arguments],
        capture_output=True,
        encoding="utf-8",
        errors="strict",
        check=False,
    )
    if result.returncode:
        raise ValueError(f"Git 调用失败 ({arguments[0]}): {result.stderr.strip()}")
    return result.stdout


def named_values(values: list[str], label: str) -> dict[str, str]:
    """允许 Windows 路径包含冒号；只有首个等号分隔仓库名称和值。"""
    result = {}
    for value in values:
        name, separator, content = value.partition("=")
        if not separator or not name or not content or name in result:
            raise ValueError(f"{label} 需要唯一的 name=value: {value}")
        result[name] = content
    return result


def parse_time(value: str | None) -> datetime | None:
    if value is None:
        return None
    parsed = datetime.fromisoformat(value)
    if parsed.tzinfo is None:
        raise ValueError("日期必须带时区，例如 2026-01-10T00:00:00+08:00")
    return parsed


def collect(
    repositories: dict[str, str],
    bases: dict[str, str],
    heads: dict[str, str],
    since: datetime | None,
    until: datetime | None,
) -> dict:
    """显式时间比较使用 committer 时间和 [since, until)，不依赖 Git 的自然语言日期边界。"""
    if bool(since) != bool(until) or (since and until and since >= until):
        raise ValueError("时间范围必须同时提供有效的 since/until，且 since < until")
    if (set(bases) | set(heads)) - set(repositories):
        raise ValueError("base/head 引用了未声明的仓库")
    if not repositories:
        raise ValueError("至少指定一个仓库")
    report = {
        "schema_version": 1,
        "time_basis": "committer",
        "range": "half-open",
        "repositories": [],
    }
    for name, location in repositories.items():
        repo = Path(location).resolve(strict=True)
        head_ref = heads.get(name, "HEAD")
        head = git(repo, "rev-parse", "--verify", f"{head_ref}^{{commit}}").strip()
        base_ref = bases.get(name)
        base = (
            git(repo, "rev-parse", "--verify", f"{base_ref}^{{commit}}").strip()
            if base_ref
            else None
        )
        if base:
            git(repo, "merge-base", "--is-ancestor", base, head)
        elif since is None:
            raise ValueError(f"仓库 {name} 既无部署基线也无明确日期范围")

        revision = f"{base}..{head}" if base else head
        # 一次读取历史元数据，避免日期范围较小时仍为每个历史提交启动一次 Git。
        candidates = git(
            repo,
            "log",
            "--reverse",
            "--topo-order",
            "--format=%H%x00%aI%x00%cI%x00%P%x00%s",
            revision,
        ).splitlines()
        commits = []
        outside_dates = []
        for raw in candidates:
            commit_id, author_time, committer_time, parents, subject = raw.split("\x00", 4)
            timestamp = parse_time(committer_time)
            in_dates = since is None or since <= timestamp < until
            if not base and not in_dates:
                continue
            if base and not in_dates:
                outside_dates.append(commit_id)
            files = git(
                repo,
                "diff-tree",
                "--root",
                "-m",
                "--no-commit-id",
                "--name-only",
                "-r",
                "-z",
                commit_id,
            )
            commits.append(
                {
                    "sha": commit_id,
                    "subject": subject,
                    "author_time": author_time,
                    "committer_time": committer_time,
                    "parents": parents.split(),
                    "files": sorted({item for item in files.split("\x00") if item}),
                    "within_requested_dates": in_dates,
                }
            )
        dirty = git(repo, "status", "--porcelain=v1", "-z").split("\x00")
        # 不读取未跟踪文件内容；保留 porcelain 原始条目，避免误解 rename 的双路径结构。
        stash = git(
            repo,
            "for-each-ref",
            "--format=%(objectname) %(committerdate:iso-strict) %(subject)",
            "refs/stash",
        ).strip()
        report["repositories"].append(
            {
                "name": name,
                "path": str(repo),
                "branch": git(repo, "branch", "--show-current").strip() or "(detached)",
                "head": head,
                "base": base,
                "coverage": "deployment-base-to-target"
                if base
                else "date-only; deployed coverage unknown",
                "commits": commits,
                "dependency_commits_outside_dates": outside_dates,
                "worktree_porcelain_entries": [item for item in dirty if item],
                "stash_note": stash or None,
            }
        )
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--repo", action="append", default=[], required=True, help="name=repository-path"
    )
    parser.add_argument("--base", action="append", default=[], help="name=deployed-ref")
    parser.add_argument("--head", action="append", default=[], help="name=target-ref; 默认 HEAD")
    parser.add_argument("--since")
    parser.add_argument("--until")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    try:
        report = collect(
            named_values(args.repo, "repo"),
            named_values(args.base, "base"),
            named_values(args.head, "head"),
            parse_time(args.since),
            parse_time(args.until),
        )
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        print(f"Collected {sum(len(repo['commits']) for repo in report['repositories'])} commits")
    except (ValueError, OSError) as error:
        parser.exit(2, f"{error}\n")


if __name__ == "__main__":
    main()
