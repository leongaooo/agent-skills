---
name: personal-intent
description: 按需复用用户意图、工程经验与能力资产。实质任务做一次聚焦检索，有持久价值的新内容按授权最小保存，任务完成必要验证后及时交付。
---

# 个人意图与决策

让用户已经确认的判断和验证过的经验在下一次同类任务里派上用场，减少重复解释、定位和返工。

## 日常执行

1. **开工查一次。** 实质项目任务按当前 Git 根或已核实的稳定项目 ID 查询与本次选择有关的判断和资产。核对 `project_id`，范围不明时用可信项目资料核实。已有适用结果直接复用。机械编辑、单纯事实查询和没有复用线索的轻量操作可跳过。
2. **采用时核对。** 查到相关内容后核对适用条件、例外和当前实现。当前明确要求立即用于实施，继续遵守业务契约和行动授权。把确实影响实现或验收的依据留在原任务记录里。有失效或冲突且有依据时，按范围修正原入口。
3. **有新价值才保存。** 主执行者顺手判断新决定、已验证资产或代表性经验是否值得复用。已有可检索的等价入口直接沿用。用户决定留本技能，项目事实、工程契约与实现以项目资料为准，能力资产保留用途、条件和证据入口。实际写入按授权和单写者规则执行，并核验提交结果。

**交付以任务本身的必要验证为准。** 学习整理、额外回执、学习代理和日报复核不占用普通任务的交付时间。发现具体有价值的事项但当轮未保存时，随交付一句说明。用户明确要求做学习维护时，所要求的维护和验证属于当轮交付。安全、数据、金额、权限、设备和并发等必要检查按实际风险执行。

## 项目检索

在技能目录运行，其他目录使用脚本绝对路径。

```powershell
python -X utf8 scripts/intent.py brief --workspace WORKSPACE --require-project --query "页面 操作 当前目标"
python -X utf8 scripts/intent.py brief --project PROJECT_ID --require-project --query "模块 行为 验收"
```

`brief` 同时返回相关判断和能力资产。用更聚焦的词或按 ID 展开会改变当前选择的结果。项目名查询词只参与匹配，项目范围以显式工作区或已核实的 ID 为准。项目迁移见 [接入说明](README.md#开始使用)。

## 按需参考

- [写入、权威归属、纠偏与并发恢复](references/learning-policy.md)
- [检索预算、采用证据和收益](references/efficiency.md)及[能力资产](references/capabilities.md)
- [判断冲突](references/decision-policy.md)、[协作与交接](references/collaboration.md)和[界面任务](references/ui-collaboration.md)
- [隔离复验](references/simulation.md)及[备份、迁移和导出](references/portability.md)
