# Agent Skills

面向 Codex、OpenCode 等客户端的中文工作流技能集。每项可独立安装。

## 安装

```powershell
npx --yes skills@1.10.0 add leongaooo/agent-skills --list
npx --yes skills@1.10.0 add leongaooo/agent-skills --skill frontend-scenario-fixer --agent codex opencode -y
```

将安装生成的 `skills-lock.json` 提交到项目后，可以在新检出中运行 `npx --yes skills@1.10.0 install --frozen-lockfile` 恢复。

## 技能

仓库当前包含 14 项独立技能，目录名就是 Skills CLI 的安装名。`generateDocJson` 的公开安装名为 `generate-doc-json`。

## 验证

每次提交由 GitHub Actions 检查技能 frontmatter、相对 Markdown 链接、JSON、Python 语法和每项 ZIP 打包。

辅助工具按技能说明使用 Python、Git、Node.js 或目标客户端提供的能力。仓库内容按 MIT License 发布。

[变更记录](CHANGELOG.md) · [MIT 许可证](LICENSE)
