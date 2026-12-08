"""Run the public CLI against a synthetic remote and inspect the exported workbook."""

import hashlib
import json
import os
import subprocess
import sys
import unittest
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory

from openpyxl import load_workbook

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "export_git_history.py"


class ExportHistoryTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory(prefix="export-git-history-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.source = self.root / "synthetic source"
        self.source.mkdir()
        self.env = {
            **os.environ,
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_AUTHOR_DATE": "2024-03-01T09:30:00+08:00",
            "GIT_COMMITTER_DATE": "2024-03-01T09:30:00+08:00",
            "PYTHONUTF8": "1",
        }

        self.git(self.source, "init", "--initial-branch=main", "--template=")
        self.git(self.source, "config", "core.autocrlf", "false")
        self.git(self.source, "config", "user.name", "Alice")
        self.git(self.source, "config", "user.email", "alice@example.com")

        (self.source / "notes.txt").write_bytes(b"alpha\nbeta\n")
        self.git(self.source, "add", "notes.txt")
        self.git(self.source, "commit", "-m", "first snapshot")
        self.root_sha = self.git(self.source, "rev-parse", "HEAD")
        self.git(self.source, "branch", "release")
        self.git(self.source, "checkout", "-b", "feature")
        self.git(self.source, "mv", "notes.txt", "renamed notes.txt")
        self.git(
            self.source,
            "commit",
            "-m",
            "rename notes",
            "--author=Alice Dev <alice-dev@example.com>",
        )
        self.rename_sha = self.git(self.source, "rev-parse", "HEAD")
        (self.source / "renamed notes.txt").write_bytes(b"alpha\ngamma\n")
        (self.source / "sample.bin").write_bytes(b"\x00\x01\x02")
        self.git(self.source, "add", "renamed notes.txt", "sample.bin")
        self.git(
            self.source,
            "commit",
            "-m",
            "change one line and add binary",
            "--author=Alice Dev <alice-dev@example.com>",
        )
        self.git(self.source, "checkout", "main")
        (self.source / "main.txt").write_bytes(b"main\n")
        self.git(self.source, "add", "main.txt")
        self.git(
            self.source, "commit", "-m", "=SUM(1,2)", "--author=Bob <bob@example.com>"
        )
        self.git(self.source, "merge", "--no-ff", "-m", "merge feature", "feature")

        self.checkout = self.root / "checkout"
        self.git(self.root, "clone", str(self.source), str(self.checkout))
        self.report = self.root / "report.xlsx"
        self.record = self.root / "report.verification.json"

    def git(self, cwd, *args):
        return subprocess.check_output(
            ["git", *args],
            cwd=cwd,
            encoding="utf-8",
            stderr=subprocess.STDOUT,
            env=self.env,
        ).strip()

    def export(self, repo, *options):
        return subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                "--repo",
                str(repo),
                "--output",
                str(self.report),
                *options,
            ],
            cwd=self.root,
            env=self.env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )

    def test_full_remote_snapshot_and_excel(self):
        before = self.git(self.checkout, "rev-parse", "HEAD")
        self.git(self.source, "branch", "archive")
        result = self.export(
            self.checkout,
            "--fetch",
            "--alias",
            "Alice Dev <alice-dev@example.com>=Alice <alice@example.com>",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.git(self.checkout, "rev-parse", "HEAD"), before)
        self.assertEqual(self.git(self.checkout, "status", "--porcelain"), "")

        record = json.loads(self.record.read_text(encoding="utf-8"))
        self.assertEqual(
            record["sha256"], hashlib.sha256(self.report.read_bytes()).hexdigest()
        )
        self.assertTrue(record["fetched"])
        self.assertEqual(record["defaultBranch"], "main")
        self.assertEqual(
            record["totals"],
            {
                "uniqueCommits": 5,
                "countedCommits": 4,
                "excludedMerges": 1,
                "files": 5,
                "additions": 4,
                "deletions": 1,
                "totalLines": 5,
                "binaryFiles": 1,
            },
        )
        self.assertEqual(
            [branch["name"] for branch in record["branches"]],
            [
                "archive",
                "feature",
                "main",
                "release",
            ],
        )
        for key, total in record["totals"].items():
            self.assertEqual(sum(person[key] for person in record["people"]), total)
            self.assertEqual(sum(branch[key] for branch in record["branches"]), total)

        workbook = load_workbook(self.report)
        try:
            self.assertEqual(workbook.sheetnames, ["总览", "人员-Alice", "人员-Bob"])
            self.assertEqual(workbook["总览"]["J4"].value, 5)
            self.assertEqual(len(workbook["总览"].tables), 2)
            alice = workbook["人员-Alice"]
            self.assertEqual(alice.freeze_panes, "B6")
            self.assertEqual(alice.tables["PersonCommits1"].ref, "A5:O9")
            rows = list(alice.iter_rows(min_row=6, values_only=True))
            self.assertEqual(
                {row[2] for row in rows}, {"alice@example.com", "alice-dev@example.com"}
            )
            self.assertEqual({row[0] for row in rows}, {datetime(2024, 3, 1, 9, 30)})
            self.assertEqual(len({row[10] for row in rows}), 4)
            root = next(row for row in rows if row[10] == self.root_sha)
            self.assertEqual(root[13:], ("main", "archive, feature, main, release"))
            rename = next(row for row in rows if row[10] == self.rename_sha)
            self.assertEqual(rename[3:8], (1, 0, 0, 0, 0))
            merge = next(row for row in rows if row[12] == "忽略-合并提交")
            self.assertEqual(merge[3:8], (0, 0, 0, 0, 0))
            self.assertEqual(workbook["人员-Bob"]["I6"].value, "=SUM(1,2)")
            self.assertEqual(workbook["人员-Bob"]["I6"].data_type, "s")
        finally:
            workbook.close()

    def test_missing_default_branch_uses_stable_attribution(self):
        self.git(self.checkout, "symbolic-ref", "-d", "refs/remotes/origin/HEAD")
        result = self.export(self.checkout)
        self.assertEqual(result.returncode, 0, result.stderr)
        record = json.loads(self.record.read_text(encoding="utf-8"))
        self.assertIsNone(record["defaultBranch"])
        self.assertFalse(record["fetched"])
        branches = {branch["name"]: branch for branch in record["branches"]}
        self.assertEqual(branches["feature"]["countedCommits"], 3)
        self.assertEqual(branches["main"]["countedCommits"], 1)

    def test_shallow_clone_stops_before_any_report(self):
        shallow = self.root / "shallow"
        self.git(self.root, "clone", "--depth=1", self.source.as_uri(), str(shallow))
        result = self.export(shallow)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("非浅克隆", result.stderr)
        self.assertFalse(self.report.exists())
        self.assertFalse(self.record.exists())


if __name__ == "__main__":
    unittest.main()
