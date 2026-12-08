# Agent Skills

面向 Codex、OpenCode 等客户端的中文工作流技能集。每项可独立安装。

[本地技能完整清单](SKILL_CATALOG.md) 收录个人能力层的 121 项技能，包括本仓可安装的技能、已核对的公开来源和仅公开目录的条目。

## 安装

```powershell
npx --yes skills@1.10.0 add leongaooo/agent-skills --list
npx --yes skills@1.10.0 add leongaooo/agent-skills --skill frontend-scenario-fixer --agent codex opencode -y
```

将安装生成的 `skills-lock.json` 提交到项目后，可以在新检出中运行 `npx --yes skills@1.10.0 install --frozen-lockfile` 恢复。

## 技能

链接名称可直接用于 Skills CLI 的 `--skill` 参数。

| 用途 | 技能 |
| --- | --- |
| 界面修复与设计 | [design-director](skills/design-director/SKILL.md)、[frontend-scenario-fixer](skills/frontend-scenario-fixer/SKILL.md)、[admin-management-ui](skills/admin-management-ui/SKILL.md)、[digital-screen-ui](skills/digital-screen-ui/SKILL.md)、[landing-page-ui](skills/landing-page-ui/SKILL.md)、[mobile-app-ui](skills/mobile-app-ui/SKILL.md)、[touch-app-ui](skills/touch-app-ui/SKILL.md) |
| 文档、统计与发布 | [generate-doc-json](skills/generate-doc-json/SKILL.md)、[export-git-history](skills/export-git-history/SKILL.md)、[release-note-generator](skills/release-note-generator/SKILL.md)、[release-preparer](skills/release-preparer/SKILL.md) |
| 上下文与经验 | [jiang-ming-bai](skills/jiang-ming-bai/SKILL.md)、[new-codex-conversition](skills/new-codex-conversition/SKILL.md)、[personal-intent](skills/personal-intent/SKILL.md)、[experience-summarizer](skills/experience-summarizer/SKILL.md) |
| 插画 | [svg-illustration](skills/svg-illustration/SKILL.md) |

`generateDocJson` 和 `exportGitHistory` 的公开安装名分别为 `generate-doc-json` 和 `export-git-history`。`new-codex-conversition` 依赖 Codex 桌面端创建会话的工具。

## 验证与下载

GitHub Actions 检查技能元数据、相对文件链接、脚本、示例、安装及锁文件恢复，并验证 ZIP 和 SHA-256 清单。独立 ZIP 与校验清单见 [GitHub Releases](https://github.com/leongaooo/agent-skills/releases)。

如果客户端已安装同名技能，请在新会话中核对项目目录下的 `.agents/skills/<技能名>/SKILL.md` 和全局副本。验证某个发布版本时，可用空项目，并以版本页地址作为安装命令的来源。

辅助工具按技能说明使用 Python、Git、Node.js 或目标客户端提供的能力。仓库内容按 MIT License 发布。

[变更记录](CHANGELOG.md) · [MIT 许可证](LICENSE)
