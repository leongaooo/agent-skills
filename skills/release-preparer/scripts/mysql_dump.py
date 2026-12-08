"""受限 MySQL dump 词法工具；所有输入只解析，不执行 SQL。"""

from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Token:
    kind: str
    raw: str
    start: int
    end: int


def tokens(text: str) -> list[Token]:
    """正确跳过字符串内的分号/注释符，保留 token 原文和偏移以生成可信的定义摘录。"""
    result = []
    index = 0
    while index < len(text):
        start = index
        char = text[index]
        if char.isspace():
            index += 1
            continue
        if char == "#" or (
            text.startswith("--", index) and (index + 2 == len(text) or text[index + 2].isspace())
        ):
            end = text.find("\n", index)
            index = len(text) if end < 0 else end + 1
            continue
        if text.startswith("/*", index):
            end = text.find("*/", index + 2)
            if end < 0:
                raise ValueError("未结束的 SQL 注释")
            if text.startswith("/*!", index):
                result.append(Token("executable-comment", text[index : end + 2], index, end + 2))
            index = end + 2
            continue
        if char in "'\"`":
            quote = char
            index += 1
            while index < len(text):
                if text[index] == "\\" and quote != "`":
                    index += 2
                elif text[index] == quote:
                    if index + 1 < len(text) and text[index + 1] == quote:
                        index += 2
                    else:
                        index += 1
                        break
                else:
                    index += 1
            else:
                raise ValueError("未结束的 SQL 字符串或标识符")
            result.append(
                Token("identifier" if quote == "`" else "string", text[start:index], start, index)
            )
        elif char.isalnum() or char in "_$":
            index += 1
            while index < len(text) and (text[index].isalnum() or text[index] in "_$"):
                index += 1
            result.append(Token("word", text[start:index], start, index))
        else:
            index += 1
            result.append(Token("symbol", char, start, index))
    return result


def statements(text: str) -> list[str]:
    """只用于普通 dump，不猜测 DELIMITER/存储程序；这些输入应交由数据库原生工具。"""
    result = []
    start = 0
    for token in tokens(text):
        if token.kind == "word" and token.raw.upper() == "DELIMITER":
            raise ValueError("dump 含 DELIMITER/存储程序，受限解析器不支持")
        if token.raw == ";":
            part = text[start : token.start].strip()
            if tokens(part):
                result.append(part)
            start = token.end
    tail = text[start:].strip()
    if tokens(tail):
        raise ValueError("dump 末尾存在未结束的语句")
    return result


def identifier(token: Token) -> str:
    if token.kind not in {"identifier", "word"}:
        raise ValueError(f"需要简单标识符: {token.raw}")
    return token.raw[1:-1].replace("``", "`") if token.kind == "identifier" else token.raw


def groups(items: list[Token]) -> list[list[Token]]:
    """按顶层逗号拆分，正确保留 DECIMAL、ENUM、索引和函数表达式的内部逗号。"""
    result = []
    start = 0
    depth = 0
    for index, token in enumerate(items):
        depth += (token.raw == "(") - (token.raw == ")")
        if depth < 0:
            raise ValueError("SQL 括号不匹配")
        if token.raw == "," and depth == 0:
            result.append(items[start:index])
            start = index + 1
    if depth != 0:
        raise ValueError("SQL 括号不匹配")
    if items[start:]:
        result.append(items[start:])
    return result


def parenthesized(items: list[Token], start: int) -> tuple[list[Token], int]:
    if start >= len(items) or items[start].raw != "(":
        raise ValueError("需要括号表达式")
    depth = 0
    for index in range(start, len(items)):
        depth += (items[index].raw == "(") - (items[index].raw == ")")
        if depth == 0:
            return items[start + 1 : index], index + 1
    raise ValueError("SQL 括号不匹配")


def raw_part(text: str, items: list[Token]) -> str:
    return text[items[0].start : items[-1].end] if items else ""


def create_table(statement: str) -> dict:
    items = tokens(statement)
    if any(item.kind == "executable-comment" for item in items):
        raise ValueError("建表内含版本化执行内容，需要原生工具核对")
    if [item.raw.upper() for item in items[:2]] != ["CREATE", "TABLE"]:
        raise ValueError("不是普通 CREATE TABLE")
    index = 2
    if [item.raw.upper() for item in items[index : index + 3]] == ["IF", "NOT", "EXISTS"]:
        index += 3
    table = identifier(items[index])
    body, end = parenthesized(items, index + 1)
    columns = []
    indexes = []
    for definition in groups(body):
        first = definition[0].raw.upper()
        raw = raw_part(statement, definition)
        if first in {
            "PRIMARY",
            "KEY",
            "INDEX",
            "UNIQUE",
            "FULLTEXT",
            "SPATIAL",
            "CONSTRAINT",
            "FOREIGN",
            "CHECK",
        }:
            indexes.append({"kind": first, "definition": raw})
        else:
            if len(definition) < 2:
                raise ValueError(f"列定义不完整: {raw}")
            columns.append({"name": identifier(definition[0]), "definition": raw})
    if not columns or len({column["name"] for column in columns}) != len(columns):
        raise ValueError(f"表 {table} 无列或列名重复")
    return {
        "name": table,
        "columns": columns,
        "indexes_and_constraints": indexes,
        "options": raw_part(statement, items[end:]),
        "create_sql": statement + ";",
    }


def literal(items: list[Token]) -> object:
    """仅接受字面量；函数/表达式明确拒绝，绝不 eval 备份文本。"""
    raw = "".join(item.raw for item in items)
    if len(items) == 1 and items[0].raw.upper() == "NULL":
        return None
    if len(items) == 1 and items[0].kind == "string":
        value = items[0].raw[1:-1]
        quote = items[0].raw[0]
        value = value.replace(quote * 2, quote)
        escapes = {"0": "\0", "n": "\n", "r": "\r", "t": "\t", "b": "\b", "Z": "\x1a"}
        return re.sub(r"\\(.)", lambda match: escapes.get(match[1], match[1]), value)
    if re.fullmatch(r"[+-]?\d+", raw):
        return int(raw)
    if re.fullmatch(r"[+-]?(?:\d+\.\d*|\d*\.\d+)(?:[Ee][+-]?\d+)?", raw):
        return {"decimal_literal": raw}
    if re.fullmatch(r"0[xX][0-9a-fA-F]+", raw):
        return {"hex_literal": raw}
    raise ValueError(f"INSERT 中存在不支持的非字面量值: {raw[:80]}")


def insert_rows(statement: str, table: dict) -> list[dict]:
    items = tokens(statement)
    if any(item.kind == "executable-comment" for item in items):
        raise ValueError("INSERT 内含版本化执行内容，需要原生工具核对")
    if [item.raw.upper() for item in items[:2]] != ["INSERT", "INTO"] or identifier(
        items[2]
    ) != table["name"]:
        raise ValueError("仅支持 INSERT INTO 简单表名")
    index = 3
    names = [column["name"] for column in table["columns"]]
    if items[index].raw == "(":
        columns, index = parenthesized(items, index)
        names = [identifier(group[0]) for group in groups(columns) if len(group) == 1]
        if len(names) != len(groups(columns)) or len(set(names)) != len(names):
            raise ValueError("INSERT 列清单不合法")
        if set(names) - {column["name"] for column in table["columns"]}:
            raise ValueError("INSERT 引用了未定义的列")
    if index >= len(items) or items[index].raw.upper() != "VALUES":
        raise ValueError("只支持 INSERT VALUES，不支持 INSERT SELECT/SET")
    rows = []
    index += 1
    while index < len(items):
        values, index = parenthesized(items, index)
        parsed = [literal(group) for group in groups(values)]
        if len(parsed) != len(names):
            raise ValueError("INSERT 值与列数量不一致")
        rows.append(dict(zip(names, parsed)))
        if index < len(items):
            if items[index].raw != ",":
                raise ValueError("不支持 INSERT 尾部附加语法")
            index += 1
            if index == len(items):
                raise ValueError("INSERT 存在尾随逗号")
    return rows
