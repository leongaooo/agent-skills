"""Export a verified workbook and matching SHA-256 record from Git history."""

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from collect_history import collect_history


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True, help="Git checkout")
    parser.add_argument("--remote", default="origin", help="configured remote name")
    parser.add_argument("--output", type=Path, required=True, help="output .xlsx path")
    parser.add_argument(
        "--verification", type=Path, help="optional .json verification path"
    )
    parser.add_argument(
        "--fetch", action="store_true", help="fetch and prune the named remote first"
    )
    parser.add_argument(
        "--alias",
        action="append",
        default=[],
        help="report-only mapping: Original Name <old@example.com>=Report Name <new@example.com>",
    )
    args = parser.parse_args()

    repo = args.repo.resolve()
    output = args.output.resolve()
    verification = (
        args.verification or output.with_suffix(".verification.json")
    ).resolve()
    if output.suffix.lower() != ".xlsx" or verification.suffix.lower() != ".json":
        parser.error("--output 要使用 .xlsx，--verification 要使用 .json。")
    if not args.remote or args.remote.startswith("-"):
        parser.error("--remote 必须是仓库中已配置的远端名称。")

    try:
        from write_report import write_report
    except ModuleNotFoundError as error:
        raise ValueError("请先安装技能目录中的 requirements.txt。") from error

    history = collect_history(repo, args.remote, args.fetch, args.alias)
    output.parent.mkdir(parents=True, exist_ok=True)
    verification.parent.mkdir(parents=True, exist_ok=True)
    with (
        TemporaryDirectory(dir=output.parent) as workbook_stage,
        TemporaryDirectory(dir=verification.parent) as verification_stage,
    ):
        staged_workbook = Path(workbook_stage) / output.name
        staged_verification = Path(verification_stage) / verification.name
        people = write_report(staged_workbook, repo.name, history)
        with staged_workbook.open("rb") as workbook_file:
            digest = hashlib.file_digest(workbook_file, "sha256").hexdigest()

        record = {
            "workbook": output.name,
            "sha256": digest,
            "remote": history.remote,
            "fetched": history.fetched,
            "defaultBranch": history.default_branch,
            "totals": history.totals,
            "branches": [
                {
                    "name": branch.name,
                    "tipSha": branch.sha,
                    "historyCommits": branch.history_count,
                    **branch.totals,
                }
                for branch in history.branches
            ],
            "people": people,
        }
        payload = json.dumps(record, ensure_ascii=False, indent=2)
        staged_verification.write_text(payload + "\n", encoding="utf-8")
        # The digest detects an interruption between the two atomic file replacements.
        os.replace(staged_workbook, output)
        os.replace(staged_verification, verification)
    print(payload)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        raise SystemExit(1) from error
