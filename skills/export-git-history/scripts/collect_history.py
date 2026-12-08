"""Collect one Git snapshot with stable branch attribution and report-only aliases."""

import re
import subprocess
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

STAT_KEYS = ("files", "additions", "deletions", "totalLines", "binaryFiles")
ALIAS = re.compile(r"(.+?)\s*<([^<>]+)>\s*=\s*(.+?)\s*<([^<>]+)>")


@dataclass(frozen=True)
class Commit:
    sha: str
    name: str
    email: str
    time: datetime
    subject: str
    merge: bool
    primary: str
    branches: tuple[str, ...]
    stats: dict[str, int]


@dataclass(frozen=True)
class Branch:
    name: str
    sha: str
    time: datetime
    history_count: int
    totals: dict[str, int]


@dataclass(frozen=True)
class Person:
    name: str
    email: str
    commits: list[Commit]
    totals: dict[str, int]


@dataclass(frozen=True)
class History:
    remote: str
    fetched: bool
    default_branch: str | None
    alias_count: int
    totals: dict[str, int]
    branches: list[Branch]
    people: list[Person]


def git(repo: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "--no-replace-objects", *args],
        cwd=repo,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if result.returncode:
        # Git errors may echo a configured authenticated remote URL.
        reason = re.sub(
            r"(https?://)[^\s/@]+@", r"\1[redacted]@", result.stderr.strip()
        )
        raise ValueError(f"Git {args[0]} 失败（退出码 {result.returncode}）。{reason}")
    return result.stdout


def parse_aliases(values: list[str]) -> dict[tuple[str, str], tuple[str, str]]:
    aliases = {}
    for value in values:
        match = ALIAS.fullmatch(value.strip())
        if not match:
            raise ValueError("作者别名格式应为 Name <email>=Name <email>。")
        name, email, target, target_email = (part.strip() for part in match.groups())
        if not all((name, email, target, target_email)):
            raise ValueError("作者别名中的姓名和邮箱不能为空。")
        key = name.lower(), email.lower()
        if key in aliases:
            raise ValueError(f"原始作者 {name} 有多条别名映射。")
        aliases[key] = target, target_email
    return aliases


def get_numstat(repo: Path, sha: str) -> dict[str, int]:
    stats = dict.fromkeys(STAT_KEYS, 0)
    raw = git(
        repo,
        "diff-tree",
        "--no-commit-id",
        "--numstat",
        "-z",
        "-r",
        "--root",
        "--no-ext-diff",
        "--no-textconv",
        "--find-renames=50%",
        sha,
        "--",
    )
    records = iter(raw.split("\0")[:-1])
    for record in records:
        added, deleted, filename = record.split("\t", 2)
        # With -z, a rename has an empty path field followed by old and new paths.
        if not filename:
            next(records)
            next(records)
        stats["files"] += 1
        if added == "-" or deleted == "-":
            stats["binaryFiles"] += 1
        else:
            stats["additions"] += int(added)
            stats["deletions"] += int(deleted)
    stats["totalLines"] = stats["additions"] + stats["deletions"]
    return stats


def summarize(commits: list[Commit]) -> dict[str, int]:
    totals = {
        "uniqueCommits": len(commits),
        "countedCommits": 0,
        "excludedMerges": 0,
        **dict.fromkeys(STAT_KEYS, 0),
    }
    for commit in commits:
        if commit.merge:
            totals["excludedMerges"] += 1
            continue
        totals["countedCommits"] += 1
        for key in STAT_KEYS:
            totals[key] += commit.stats[key]
    return totals


def collect_history(
    repo: Path, remote: str, fetch: bool, alias_values: list[str]
) -> History:
    aliases = parse_aliases(alias_values)
    git(repo, "remote", "get-url", "--", remote)
    if fetch:
        git(repo, "fetch", "--prune", "--", remote)
    if git(repo, "rev-parse", "--is-shallow-repository").strip() == "true":
        raise ValueError("完整历史需要非浅克隆。请先补全目标远端的 Git 历史。")

    prefix = f"refs/remotes/{remote}/"
    snapshot = {}
    default_ref = ""
    raw = git(
        repo,
        "for-each-ref",
        "--sort=refname",
        "--format=%(refname)%09%(symref)%09%(objectname)%09%(committerdate:iso-strict)",
        prefix.rstrip("/"),
    )
    for line in raw.splitlines():
        ref, symbolic, sha, time = line.split("\t")
        if not ref.startswith(prefix):
            continue
        if ref == f"{prefix}HEAD":
            default_ref = symbolic
        if not symbolic:
            snapshot[ref.removeprefix(prefix)] = sha, datetime.fromisoformat(time)

    if not snapshot:
        raise ValueError(
            f"{remote} 没有可读取的远端跟踪分支。确认远端已拉取并包含分支。"
        )

    # The symbolic HEAD may be stale or absent. In that case keep the fallback explicit.
    default_name = default_ref.removeprefix(prefix)
    default_branch = default_name if default_name in snapshot else None

    branch_history = {}
    commit_branches = defaultdict(list)
    for name, (sha, _) in snapshot.items():
        # Walk the captured SHA so a concurrent fetch cannot mix different ref versions.
        shas = git(repo, "rev-list", sha, "--").splitlines()
        branch_history[name] = len(shas)
        for item in shas:
            commit_branches[item].append(name)

    commits = []
    attributed = defaultdict(list)
    for sha, containing in commit_branches.items():
        raw = git(
            repo,
            "show",
            "-s",
            "--no-show-signature",
            "--encoding=UTF-8",
            "--format=%P%x00%an%x00%ae%x00%cI%x00%s",
            sha,
            "--",
        ).rstrip("\n")
        parents, name, email, time, subject = raw.split("\0")
        merge = len(parents.split()) > 1
        primary = default_branch if default_branch in containing else containing[0]
        commit = Commit(
            sha,
            name,
            email,
            datetime.fromisoformat(time),
            subject,
            merge,
            primary,
            tuple(containing),
            dict.fromkeys(STAT_KEYS, 0) if merge else get_numstat(repo, sha),
        )
        commits.append(commit)
        attributed[primary].append(commit)

    commits.sort(key=lambda commit: (commit.time, commit.sha))
    grouped = defaultdict(list)
    for commit in commits:
        key = commit.name.lower(), commit.email.lower()
        identity = aliases.get(key, (commit.name, commit.email))
        grouped[identity].append(commit)

    people = [
        Person(name, email, items, summarize(items))
        for (name, email), items in sorted(grouped.items())
    ]
    branches = [
        Branch(name, sha, time, branch_history[name], summarize(attributed[name]))
        for name, (sha, time) in snapshot.items()
    ]
    return History(
        remote,
        fetch,
        default_branch,
        len(aliases),
        summarize(commits),
        branches,
        people,
    )
