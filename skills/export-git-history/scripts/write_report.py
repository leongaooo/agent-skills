"""Build the workbook, then verify the saved values against the collected snapshot."""

import re
from pathlib import Path

from collect_history import STAT_KEYS, Commit, History
from openpyxl import Workbook, load_workbook
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo

DATE_FORMAT = "yyyy-mm-dd hh:mm:ss"
INTEGER_FORMAT = "#,##0"

DETAIL_HEADERS = (
    "提交时间",
    "作者",
    "邮箱",
    "变更文件数",
    "新增行",
    "删除行",
    "变更总行数",
    "二进制文件数",
    "提交备注",
    "短SHA",
    "完整SHA",
    "提交类型",
    "统计状态",
    "主归属分支",
    "包含该提交的远端分支",
)
BRANCH_HEADERS = (
    "分支",
    "Tip SHA",
    "Tip 时间",
    "历史提交数",
    "主归属普通提交",
    "主归属合并(不计)",
    "变更文件数",
    "新增行",
    "删除行",
    "变更总行数",
    "二进制文件数",
)
PEOPLE_HEADERS = (
    "作者",
    "邮箱",
    "全局唯一提交",
    "计入普通提交",
    "合并提交(不计)",
    "变更文件数",
    "新增行",
    "删除行",
    "变更总行数",
    "二进制文件数",
    "人员工作表",
)


def sheet_name(name: str, used: set[str]) -> str:
    base = re.sub(r"[\x00-\x1f\\/:*?\[\]]", "-", f"人员-{name}")
    attempt = 1
    while True:
        suffix = f"-{attempt}" if attempt > 1 else ""
        length = 31 - len(suffix)
        # Limit the UTF-16 length for Excel while preserving complete characters.
        prefix = base.encode("utf-16-le")[: length * 2].decode(
            "utf-16-le", errors="ignore"
        )
        candidate = prefix.rstrip("'") + suffix
        if candidate.lower() not in used:
            used.add(candidate.lower())
            return candidate
        attempt += 1


def set_cell(cell, value):
    if isinstance(value, str):
        value = ILLEGAL_CHARACTERS_RE.sub("\ufffd", value) or None
        if value is not None and len(value) > 32767:
            raise ValueError(
                f"{cell.parent.title}!{cell.coordinate} 超过 Excel 的单元格字符上限。"
            )
    cell.value = value
    if isinstance(value, str):
        # Preserve Git subjects beginning with "=" and strings resembling formula errors.
        cell.data_type = "s"
    return value


def prepare_sheet(sheet, widths, title, note, frozen):
    sheet.freeze_panes = frozen
    sheet.sheet_view.showGridLines = False
    for column, width in enumerate(widths, 1):
        sheet.column_dimensions[get_column_letter(column)].width = width
    for row, value, background, foreground, size in (
        (1, title, "16324F", "FFFFFF", 17),
        (2, note, "EAF0F6", "334155", 11),
    ):
        sheet.merge_cells(
            start_row=row, end_row=row, start_column=1, end_column=len(widths)
        )
        cell = sheet.cell(row, 1)
        set_cell(cell, value)
        cell.font = Font(bold=row == 1, size=size, color=foreground)
        cell.fill = PatternFill("solid", fgColor=background)
        cell.alignment = Alignment(vertical="center", wrap_text=True)
        sheet.row_dimensions[row].height = 34 if row == 1 else 28


def add_table(sheet, name, start, headers, rows, *, dates=(), numbers=(), wrap=()):
    normalized = []
    center = Alignment(horizontal="center", vertical="center")
    wrapped = Alignment(horizontal="center", vertical="center", wrap_text=True)
    sheet.row_dimensions[start].height = 26
    for row_number, row in enumerate((headers, *rows), start):
        values = []
        for column, value in enumerate(row, 1):
            cell = sheet.cell(row_number, column)
            values.append(set_cell(cell, value))
            cell.alignment = (
                wrapped if row_number == start or column in wrap else center
            )
            if row_number > start and column in dates:
                cell.number_format = DATE_FORMAT
            if row_number > start and column in numbers:
                cell.number_format = INTEGER_FORMAT
        normalized.append(tuple(values))

    end = start + len(rows)
    table = Table(
        displayName=name, ref=f"A{start}:{get_column_letter(len(headers))}{end}"
    )
    table.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)
    sheet.add_table(table)
    return start, normalized


def stat_values(totals):
    return tuple(totals[key] for key in STAT_KEYS)


def detail_row(commit: Commit):
    # Excel date cells carry no timezone. The report keeps Git's local wall-clock time.
    return (
        commit.time.replace(tzinfo=None),
        commit.name,
        commit.email,
        *stat_values(commit.stats),
        commit.subject,
        commit.sha[:10],
        commit.sha,
        "合并提交" if commit.merge else "普通提交",
        "忽略-合并提交" if commit.merge else "计入",
        commit.primary,
        ", ".join(commit.branches),
    )


def write_report(target: Path, repository_name: str, history: History) -> list[dict]:
    workbook = Workbook()
    summary = workbook.active
    summary.title = "总览"
    used = {"总览"}
    expected = {}
    people = []
    snapshot = "已刷新远端引用" if history.fetched else "现有远端跟踪引用"

    for number, person in enumerate(history.people, 1):
        title = sheet_name(person.name, used)
        sheet = workbook.create_sheet(title)
        prepare_sheet(
            sheet,
            (21, 16, 28, 13, 11, 11, 13, 14, 44, 12, 44, 12, 18, 26, 50),
            f"统计人员 · {person.name}",
            f"统计邮箱 {person.email}。明细保留原始作者。合并提交保留审计行，工作量为 0。",
            "B6",
        )
        set_cell(sheet["A3"], f"数据来源 · {history.remote} · {snapshot}")
        detail = add_table(
            sheet,
            f"PersonCommits{number}",
            5,
            DETAIL_HEADERS,
            [detail_row(commit) for commit in person.commits],
            dates=(1,),
            numbers=(4, 5, 6, 7, 8),
            wrap=(9, 15),
        )
        expected[title] = [detail]
        people.append(
            {
                "name": person.name,
                "email": person.email,
                "sheet": title,
                **person.totals,
            }
        )

    prepare_sheet(
        summary,
        (25, 29, 23, 18, 22, 22, 16, 16, 18, 18, 27),
        f"{repository_name} · Git 历史统计",
        f"{history.remote} · {snapshot}。按完整 SHA 去重，应用 {history.alias_count} 条作者别名。",
        "A8",
    )
    metrics = (
        "远端分支数",
        len(history.branches),
        "全局唯一提交",
        history.totals["uniqueCommits"],
        "计入普通提交",
        history.totals["countedCommits"],
        "排除合并提交",
        history.totals["excludedMerges"],
        "变更总行数",
        history.totals["totalLines"],
    )
    for column, value in enumerate(metrics, 1):
        cell = summary.cell(4, column, value)
        cell.font = Font(bold=True)
        cell.alignment = Alignment(
            horizontal="center", vertical="center", wrap_text=True
        )
        if isinstance(value, int):
            cell.number_format = INTEGER_FORMAT
            cell.fill = PatternFill("solid", fgColor="F8D88E")
    summary.row_dimensions[4].height = 27

    branch_rows = [
        (
            branch.name,
            branch.sha[:10],
            branch.time.replace(tzinfo=None),
            branch.history_count,
            branch.totals["countedCommits"],
            branch.totals["excludedMerges"],
            *stat_values(branch.totals),
        )
        for branch in history.branches
    ]
    author_rows = [
        (
            person["name"],
            person["email"],
            person["uniqueCommits"],
            person["countedCommits"],
            person["excludedMerges"],
            *stat_values(person),
            person["sheet"],
        )
        for person in people
    ]
    expected["总览"] = [
        add_table(
            summary,
            "BranchSummary",
            7,
            BRANCH_HEADERS,
            branch_rows,
            dates=(3,),
            numbers=tuple(range(4, 12)),
        ),
        add_table(
            summary,
            "PeopleSummary",
            10 + len(branch_rows),
            PEOPLE_HEADERS,
            author_rows,
            numbers=tuple(range(3, 11)),
        ),
    ]
    workbook.save(target)

    saved = load_workbook(target, read_only=True, data_only=True)
    try:
        if saved.sheetnames != workbook.sheetnames:
            raise ValueError("工作簿回读的工作表与预期不一致。")
        saved_metrics = tuple(cell.value for cell in saved["总览"][4][: len(metrics)])
        if saved_metrics != metrics:
            raise ValueError("工作簿回读的总览统计值与预期不一致。")
        for name, tables in expected.items():
            for start, rows in tables:
                actual = saved[name].iter_rows(
                    min_row=start,
                    max_row=start + len(rows) - 1,
                    max_col=len(rows[0]),
                    values_only=True,
                )
                for row_number, (left, right) in enumerate(
                    zip(actual, rows, strict=True), start
                ):
                    if left != right:
                        raise ValueError(
                            f"工作簿回读的 {name} 第 {row_number} 行与预期不一致。"
                        )
    finally:
        saved.close()

    return people
