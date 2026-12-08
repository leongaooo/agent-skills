---
name: export-git-history
description: 从远端 Git 分支生成可复核的 Excel 历史统计。适用于按人导出 Git 提交、跨分支去重、统计变更文件与行数、保留合并提交审计记录，或仅在报表内合并作者别名。简单的日志、分支或提交查询直接使用 Git。
compatibility: Requires Git and Python 3.11 or newer. Install the pinned Python packages from requirements.txt.
---

# Export Git History

生成一个 `.xlsx` 和一份 JSON 核验记录。工作簿以总览为首表，包含分支和人员统计，后续按人分表列出原始提交、完整 SHA、变更数据和分支归属。关键列支持筛选，时间和数字使用 Excel 数据类型。

## 运行

在安装后的技能目录执行。`--repo` 接受现有 Git 检出路径。带 `--fetch` 时先更新该仓库的远端跟踪引用。需要使用本地已保存的快照时去掉 `--fetch`，并在交付中说明数据来源。

```sh
python -m pip install -r requirements.txt
python -X utf8 scripts/export_git_history.py --repo "/path/to/repo" --remote origin --output "./report.xlsx" --fetch
```

`--verification` 可指定 JSON 路径，默认与 Excel 同目录，名称为 `report.verification.json`。`--alias` 可重复传入，格式为 `'原名 <old@example.com>=报表名 <new@example.com>'`。其他参数使用 `--help` 查看。

## 统计口径

- 从目标远端的本地跟踪分支读取已捕获的 Tip SHA。排除符号分支，拒绝浅克隆。按完整 SHA 全局去重。
- 提交归属唯一分支时直接归属。多个分支共享提交时优先采用远端默认分支，否则采用排序后的首个相关分支。
- 合并提交保留在人员明细，工作量为零。对普通提交用 Git 的文件差异统计新增、删除和二进制文件。变更总行数等于新增加删除。单次重命名计一个变更文件，二进制单独计数。
- 作者别名只影响人员分组和汇总。明细保留 Git 原始作者姓名和邮箱，提交时间保留 Git 记录的本地时刻。总览记录导出时的统计值。
- 行数是变更规模。说明工作产出时，结合提交目的、审阅记录和实际交付。

## 交付检查

读取 JSON 的 `sha256`，核对 Excel 文件和此次核验记录对应。复核唯一提交数等于计入普通提交与排除合并提交之和，人员合计与主归属分支合计一致。需要外发报表时，按授权检查其中的邮箱、提交消息及分支名称。Git 历史保持原状。
