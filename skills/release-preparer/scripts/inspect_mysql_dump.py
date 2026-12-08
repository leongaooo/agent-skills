"""只读提取常见 MySQL dump 结构和显式允许的权限数据；不连接数据库。"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

from mysql_dump import create_table, identifier, insert_rows, statements, tokens


def inspect(text: str, selected: set[str], data_tables: set[str]) -> tuple[dict, str]:
    """遇到未覆盖的结构性语法即失败；种子仅包含已解析的建表和允许的 INSERT。"""
    parsed = statements(text)
    tables = {}
    inserts = []
    ignored = {}
    for statement in parsed:
        items = tokens(statement)
        words = [item.raw.upper() for item in items]
        if items and all(item.kind == "executable-comment" for item in items):
            # mysqldump 的独立版本化 SET/ALTER KEYS 可忽略；版本化视图/触发器不能漏掉。
            contents = " ".join(re.sub(r"^/\*!\d*\s*|\*/$", "", item.raw).strip() for item in items)
            if not re.match(
                r"^(SET\b|ALTER TABLE\b.*\b(?:ENABLE|DISABLE) KEYS$)",
                contents,
                re.IGNORECASE | re.DOTALL,
            ):
                raise ValueError("不支持的版本化可执行注释，不能证明结构完整")
            ignored["dump-session-directives"] = ignored.get("dump-session-directives", 0) + 1
        elif words[:2] == ["CREATE", "TABLE"]:
            table = create_table(statement)
            if table["name"] in tables:
                raise ValueError(f"重复建表定义: {table['name']}")
            tables[table["name"]] = table
        elif words[:2] == ["INSERT", "INTO"]:
            inserts.append((identifier(items[2]), statement))
        elif words[:2] in (["CREATE", "DATABASE"], ["DROP", "TABLE"]):
            ignored["dump-recreate-directives"] = ignored.get("dump-recreate-directives", 0) + 1
        elif (
            words[0] in {"SET", "USE", "LOCK", "UNLOCK", "START", "COMMIT"}
            or words[:2] == ["ALTER", "TABLE"]
            and re.search(r"\b(?:ENABLE|DISABLE)\s+KEYS\s*$", statement, re.IGNORECASE)
        ):
            ignored["dump-session-directives"] = ignored.get("dump-session-directives", 0) + 1
        else:
            raise ValueError(f"不支持的 dump 语句: {' '.join(words[:4])[:100]}")
    requested = selected | data_tables
    missing = requested - set(tables)
    if missing:
        raise ValueError(f"指定表未找到: {', '.join(sorted(missing))}")
    chosen = selected or set(tables)
    if data_tables - chosen:
        raise ValueError("data-table 必须也在选定的 table 范围内")
    schema = [tables[name] for name in tables if name in chosen]
    seed_parts = [table["create_sql"] for table in schema]
    data = {name: [] for name in sorted(data_tables)}
    for name, statement in inserts:
        if name in data_tables:
            data[name].extend(insert_rows(statement, tables[name]))
            seed_parts.append(statement + ";")
    versions = re.findall(
        r"(?m)^-- (?:Server version\s+|Source Server Version\s*:\s*)([^\r\n]+)", text
    )
    return {
        "schema_version": 1,
        "parser_scope": "bounded-mysql-dump; raw definitions retained",
        "declared_server_versions": versions,
        "tables": schema,
        "explicitly_allowed_table_data": data,
        "ignored_directives": ignored,
    }, "\n\n".join(seed_parts) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dump", type=Path, required=True)
    parser.add_argument("--encoding", default="utf-8-sig")
    parser.add_argument("--max-bytes", type=int, default=128 * 1024 * 1024)
    parser.add_argument("--table", action="append", default=[])
    parser.add_argument("--data-table", action="append", default=[])
    parser.add_argument("--seed-out", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    try:
        source = args.dump.resolve(strict=True)
        outputs = [args.out] + ([args.seed_out] if args.seed_out else [])
        resolved = [path.resolve() for path in outputs]
        if source in resolved or len(set(resolved)) != len(resolved):
            raise ValueError("输出不能覆盖备份原件或互相覆盖")
        if args.max_bytes <= 0 or source.stat().st_size > args.max_bytes:
            raise ValueError(
                "备份超过显式内存读取上限；改用流式/数据库原生工具或确认后调整 max-bytes"
            )
        content = source.read_bytes()
        report, seed = inspect(content.decode(args.encoding), set(args.table), set(args.data_table))
        report.update(
            {
                "source": str(source),
                "bytes": len(content),
                "sha256": hashlib.sha256(content).hexdigest(),
                "encoding": args.encoding,
                "production_executed": False,
            }
        )
        # 所有解析成功后才写最终结果；失败不输出似是而非的部分报告。
        for output in outputs:
            output.parent.mkdir(parents=True, exist_ok=True)
        if args.seed_out:
            args.seed_out.write_text(seed, encoding="utf-8")
        args.out.write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        print(
            f"Parsed {len(report['tables'])} tables; copied data only for {len(args.data_table)} explicit tables"
        )
    except (ValueError, OSError, UnicodeError, IndexError) as error:
        parser.exit(2, f"解析未完成，不能据此宣称全量同步: {error}\n")


if __name__ == "__main__":
    main()
