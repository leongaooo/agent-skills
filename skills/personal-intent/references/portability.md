# 发布与迁移

所有工作资料都在本目录。data/state.json 是权威状态，data/index.md 可再生成，data/inbox 保留案例与来源。evals/runs 是本地验证/变更备份，export 不带这些运行证据。

## 公共包

export --mode public 只选择 SKILL.md、README.md、version.json、references/*.md、templates/*.json、scripts/*.py、evals/evals.json 、evals/test_intent.py 、evals/test_capabilities.py、evals/simulation_lab.py 和 evals/independent_lab.py。拒绝符号链接与重解析路径，禁止通过链接夹带其他文件。模板与公开验证文件只放合成数据，不能后来把真实用户案例写入公共白名单文件。

公共包没有学习授权、个人模型、项目路径或真实日志。接收者运行 init 后默认关闭学习，由新用户明确授权。白名单降低误带 data 的风险，无法代替对公开规则/模板内容的人工隐私审查。生成 ZIP 不触发上传或发布。

## 私人迁移包

export --mode private 在公共包基础上带 data，保留本人的模型、原始事件与授权。仅适用于同一用户指定的私人迁移，不作为他人用户的默认授权。解压到一个新的目录，避免覆盖现有 data；重新绑定平台入口和项目 workspaces。

每个包含 manifest.json，列出版本、mode、数据 revision、文件路径与 SHA-256。导出持锁，临时输出后独占创建最终文件；失败不覆盖原包，成功后核查 manifest 与 ZIP 内容。原始事件和 ZIP 的独占发布需要本机文件系统支持硬链接（如 NTFS）；不支持时明确失败，保留现有资料，不回退为可能覆盖或暴露半份文件的写入。

## 升级

先生成私人备份，替换程序/参考文件，保留 data。第一版只接受 schema_version=1，遇到其他版本失败退出；后续新增格式时必须提供独立迁移方案与验证，不能静默清空。学习只改 data，不能自行修改代码和发布策略。

0.5.0 增加可选 data/capabilities.json（独立 schema_version=1 和 revision），私人包带入，公共包排除。旧安装缺少该文件时按空库只读使用，首次授权保存才创建；不改写 state/inbox。回退旧程序时保留资产文件和新事件，不能覆盖为旧私人快照。

三类 `templates/capability-{module,pitfall,workflow}.json` 均为合成候选，已由现有 templates/*.json 白名单覆盖；原 capability.json 保留兼容，无 schema 或数据迁移。示例不携带本机项目路径、真实来源、授权或实验运行日志；公共导出仍排除 data 和 evals/runs，不扩大白名单。
