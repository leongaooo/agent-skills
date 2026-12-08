# Agent Skills

面向 Codex、OpenCode 等客户端的中文工作流技能。每项可独立安装。

## 安装

在项目目录运行以下命令，将 `release-note-generator` 换成所需技能的名称。

```sh
npx --yes skills@1.10.0 add leongaooo/agent-skills --list
npx --yes skills@1.10.0 add leongaooo/agent-skills --skill release-note-generator --agent codex opencode -y
```

将安装生成的 `skills-lock.json` 提交到项目后，可以在新检出中按锁文件恢复。

```sh
npx --yes skills@1.10.0 install --frozen-lockfile
```

## 技能与示例

| 技能 | 用途 | 示例 |
| --- | --- | --- |
| [release-note-generator](skills/release-note-generator/SKILL.md) | 把确认过的变更整理为中文发版日志 | 根据这两项变更写一份发版日志。新增审批状态筛选。修复返回列表时丢失筛选条件。 |
| [jiang-ming-bai](skills/jiang-ming-bai/SKILL.md) | 梳理上下文和需要决定的问题 | 根据上文，把这件事讲明白，列出现在要决定的事项。 |
| [svg-illustration](skills/svg-illustration/SKILL.md) | 为缺省态、操作引导和设备说明绘制可编辑的 SVG | 画一张手推车沿轨道移动的 SVG 示意图，交付可编辑源码。 |

SVG 投影示例可直接用 Node.js 运行。

```sh
node skills/svg-illustration/examples/projected-cart.mjs > cart.svg
```

[变更记录](CHANGELOG.md) · [MIT 许可证](LICENSE)
