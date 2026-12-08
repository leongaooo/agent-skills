"""验证脚本的事实提取、输入边界和隔离清理行为，不依赖线上数据库。"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

from collect_changes import collect, named_values, parse_time
from inspect_mysql_dump import inspect
from mysql_dump import create_table, insert_rows, statements
from verify_mysql_migration import parse_expectations, reviewed_sql, verify

DUMP = """-- Server version 8.0.45
/*!40101 SET NAMES utf8mb4 */;
CREATE DATABASE IF NOT EXISTS sample;
USE sample;
DROP TABLE IF EXISTS `permission`;
CREATE TABLE `permission` (
    `id` bigint NOT NULL,
    `label` varchar(100) DEFAULT NULL COMMENT '名称,说明; -- 保留',
    `amount` decimal(10,2),
    `kind` enum('A,B','C'),
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_label` (`label`(20))
) ENGINE=InnoDB;
LOCK TABLES `permission` WRITE;
INSERT INTO `permission` VALUES (1,'中文; /*文本*/ --内容',12.50,'A,B'),(2,'O\\'Brien',NULL,'C');
UNLOCK TABLES;
CREATE TABLE `account` (`id` bigint, `password` varchar(100));
INSERT INTO `account` VALUES (9,'never-copy-this');
"""


class DumpTests(unittest.TestCase):
    def test_embedded_delimiters_and_comments(self):
        report, seed = inspect(DUMP, {"permission"}, {"permission"})
        self.assertEqual(len(report["tables"][0]["columns"]), 4)
        self.assertEqual(len(report["tables"][0]["indexes_and_constraints"]), 2)
        self.assertEqual(
            report["explicitly_allowed_table_data"]["permission"][0]["label"],
            "中文; /*文本*/ --内容",
        )
        self.assertEqual(
            report["explicitly_allowed_table_data"]["permission"][1]["label"], "O'Brien"
        )
        self.assertNotIn("never-copy-this", seed)
        self.assertNotIn("CREATE DATABASE", seed)
        self.assertNotIn("DROP TABLE", seed)

    def test_no_implicit_data_copy(self):
        report, seed = inspect(DUMP, set(), set())
        self.assertEqual(report["explicitly_allowed_table_data"], {})
        self.assertNotIn("INSERT", seed)

    def test_explicit_insert_columns_and_doubled_quotes(self):
        table = create_table("CREATE TABLE t (`id` BIGINT, label VARCHAR(100))")
        self.assertEqual(
            insert_rows("INSERT INTO t (label,id) VALUES ('it''s',3)", table),
            [{"label": "it's", "id": 3}],
        )

    def test_structure_alter_rejected(self):
        with self.assertRaisesRegex(ValueError, "不支持"):
            inspect(DUMP + "ALTER TABLE permission ADD extra INT;", set(), set())

    def test_versioned_trigger_rejected(self):
        with self.assertRaisesRegex(ValueError, "版本化"):
            inspect(
                DUMP
                + "/*!50003 CREATE TRIGGER hidden BEFORE INSERT ON permission FOR EACH ROW SET @x=1 */;",
                set(),
                set(),
            )

    def test_routine_delimiter_rejected(self):
        with self.assertRaisesRegex(ValueError, "DELIMITER"):
            statements("DELIMITER $$\nCREATE PROCEDURE p() BEGIN SELECT 1; END$$")

    def test_nonliteral_data_rejected(self):
        with self.assertRaisesRegex(ValueError, "非字面量"):
            inspect(DUMP.replace("12.50", "NOW()"), {"permission"}, {"permission"})

    def test_missing_table_rejected(self):
        with self.assertRaisesRegex(ValueError, "未找到"):
            inspect(DUMP, {"absent"}, set())

    def test_unterminated_sql_rejected(self):
        for text in ["SELECT 'oops;", "/*oops", "CREATE TABLE t (id int)"]:
            with self.subTest(text=text), self.assertRaises(ValueError):
                statements(text)

    def test_data_count_mismatch_rejected(self):
        table = create_table("CREATE TABLE t (id INT, value TEXT)")
        with self.assertRaisesRegex(ValueError, "数量"):
            insert_rows("INSERT INTO t VALUES (1)", table)


class GitTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory(prefix="release-git-test-")
        self.repo = Path(self.directory.name)
        self.command("init", "--quiet")
        self.command("config", "user.name", "Release Test")
        self.command("config", "user.email", "release-test@example.invalid")
        self.commit("baseline", "2026-01-09T10:00:00+08:00")
        self.base = self.command("rev-parse", "HEAD").strip()
        self.commit("inside", "2026-01-10T12:00:00+08:00", "2026-01-08T00:00:00+08:00")
        self.inside = self.command("rev-parse", "HEAD").strip()
        self.commit("upper-bound", "2026-01-11T00:00:00+08:00")

    def tearDown(self):
        self.directory.cleanup()

    def command(self, *arguments, env=None):
        return subprocess.check_output(
            ["git", "-C", str(self.repo), *arguments], env=env, encoding="utf-8"
        )

    def commit(self, subject, committed, authored=None):
        (self.repo / "change.txt").write_text(subject, encoding="utf-8")
        self.command("add", "change.txt")
        env = {
            **os.environ,
            "GIT_AUTHOR_DATE": authored or committed,
            "GIT_COMMITTER_DATE": committed,
        }
        self.command("commit", "--quiet", "-m", subject, env=env)

    def test_date_filter_is_half_open_committer_time(self):
        report = collect(
            {"app": str(self.repo)},
            {},
            {},
            parse_time("2026-01-10T00:00:00+08:00"),
            parse_time("2026-01-11T00:00:00+08:00"),
        )
        repo = report["repositories"][0]
        self.assertEqual([item["sha"] for item in repo["commits"]], [self.inside])
        self.assertIn("unknown", repo["coverage"])
        self.assertIsNone(repo["stash_note"])

    def test_base_range_keeps_dependencies_outside_date(self):
        report = collect(
            {"app": str(self.repo)},
            {"app": self.base},
            {},
            parse_time("2026-01-10T00:00:00+08:00"),
            parse_time("2026-01-11T00:00:00+08:00"),
        )
        repo = report["repositories"][0]
        self.assertEqual(len(repo["commits"]), 2)
        self.assertEqual(len(repo["dependency_commits_outside_dates"]), 1)

    def test_diverged_base_rejected(self):
        self.command("checkout", "--quiet", "--detach", self.base)
        self.commit("other", "2026-01-10T14:00:00+08:00")
        other = self.command("rev-parse", "HEAD").strip()
        with self.assertRaises(ValueError):
            collect({"app": str(self.repo)}, {"app": other}, {"app": self.inside}, None, None)

    def test_dirty_worktree_preserved(self):
        (self.repo / "user-change.txt").write_text("keep", encoding="utf-8")
        report = collect({"app": str(self.repo)}, {"app": self.base}, {}, None, None)
        self.assertTrue(report["repositories"][0]["worktree_porcelain_entries"])
        self.assertEqual((self.repo / "user-change.txt").read_text(), "keep")

    def test_time_and_named_argument_validation(self):
        with self.assertRaises(ValueError):
            parse_time("2026-01-10T00:00:00")
        with self.assertRaises(ValueError):
            named_values(["app=one", "app=two"], "repo")


class VerificationTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory(prefix="release-input-test-")
        self.root = Path(self.directory.name)
        for name in ["mysql", "mysqld", "seed.sql", "migration.sql"]:
            (self.root / name).write_text("SELECT 1;", encoding="utf-8")
        self.args = argparse.Namespace(
            mysql=self.root / "mysql",
            mysqld=self.root / "mysqld",
            seed=self.root / "seed.sql",
            migration=self.root / "migration.sql",
            database="release_demo",
            expected_version="8.0.45",
            expect_scalar=[],
            execute=False,
            timeout=10,
        )

    def tearDown(self):
        self.directory.cleanup()

    def test_default_plan_never_starts_process(self):
        with (
            patch("verify_mysql_migration.subprocess.Popen") as spawn,
            patch("verify_mysql_migration.run_process") as run,
        ):
            report = verify(self.args)
            self.assertEqual(report["mode"], "plan-only")
            spawn.assert_not_called()
            run.assert_not_called()

    def test_wrong_version_stops_before_initialization(self):
        self.args.execute = True
        completed = subprocess.CompletedProcess(
            [], 0, stdout="mysqld Ver 9.2.0 for Win64", stderr=""
        )
        with (
            patch("verify_mysql_migration.run_process", return_value=completed),
            patch("verify_mysql_migration.tempfile.mkdtemp") as directory,
        ):
            with self.assertRaisesRegex(ValueError, "版本"):
                verify(self.args)
            directory.assert_not_called()

    def test_initialization_failure_is_reported_and_cleaned(self):
        self.args.execute = True
        version = subprocess.CompletedProcess(
            [], 0, stdout="mysqld Ver 8.0.45 for Win64", stderr=""
        )
        with patch(
            "verify_mysql_migration.run_process", side_effect=[version, RuntimeError("init failed")]
        ):
            report = verify(self.args)
            self.assertEqual(report["status"], "failed")
            self.assertTrue(report["process_stopped"])
            self.assertTrue(report["runtime_removed"])

    def test_system_operations_rejected(self):
        for sql in [
            "USE mysql;",
            "SHUTDOWN;",
            "CREATE USER x;",
            "SELECT 1 INTO OUTFILE '/tmp/x';",
            "source input.sql",
        ]:
            with self.subTest(sql=sql):
                (self.root / "migration.sql").write_text(sql, encoding="utf-8")
                with self.assertRaises(ValueError):
                    reviewed_sql(self.root / "migration.sql")

    def test_scalar_query_validation(self):
        self.assertEqual(parse_expectations(["2::SELECT COUNT(*) FROM demo"])[0][0], "2")
        for value in ["2::DELETE FROM demo", "2::SELECT 2; DROP TABLE demo"]:
            with self.assertRaises(ValueError):
                parse_expectations([value])


if __name__ == "__main__":
    unittest.main()
