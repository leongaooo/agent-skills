# 隔离场景评测与迭代

主动用可执行模拟暴露机制问题，不必等待真实项目。现有单元回归保护工具契约；simulation_lab.py 从空安装串联多项目、多轮反馈、检索采用、纠正归因、噪音、预算、资产及恢复，使用真实资料读写和新进程CLI。它不调用模型，不代替代理在真实任务中的理解与执行评测。

## 执行

在技能目录运行，输出选择新的文件名，防止覆盖旧证据：

```powershell
python -B -X utf8 evals/simulation_lab.py --seeds 11,29,47 --output evals/runs/lab-discovery.json
python -B -X utf8 evals/simulation_lab.py --seeds 101,211,307,401,503,601,701,809 --output evals/runs/lab-reserved.json
python -B -X utf8 -m unittest discover -s evals -p "test*.py"
```

所有合成学习库、故障注入和锁均在本次创建的系统临时目录，完成后清理；不接收生产data路径，不需要真实学习授权、模型API或外部服务。输出只带合成结果。默认3组、最多50组种子；相同种子生成相同任务条件，UUID和耗时允许变化。

## 判定与对照

场景预先声明必需判断及禁用判断，判定器核对完整statement/conditions/exclusions，不拿搜索分数、执行者自评或规则数当正确答案。

- 冷启动与学习后：同任务先查空库，再保存合成纠正并检索，分别记录召回。此对照证明该场景的资料链生效，不是与无技能模型的性能比较。
- 生命周期：重复输入不能增殖、候选/其他项目不能混入、纠正后旧规则退出、预算不足明确延后、展开保留例外，corrected进入后续关注点。
- 故障：提交中断保留待恢复事件，重试复用；活动写锁拒绝第二写者；缺证据结果不能verified。
- 三类资产：同项目提取、跨项目隔离、brief附加、采用记录、退役后保留历史并阻止再采用。
- 负对照：故意删除例外、混入其他项目规则或漏掉必需判断，判定器必须拒绝。这里只检测这三类错误，不宣称能识别所有语义错误。

发现阶段与保留种子分开执行；保留种子只是同模板的不同参数，不声称独立未知任务泛化。全部失败项和运行异常保留，退出码非零；检查中途异常不得以剩余检查通过掩盖。报告包含种子、每项判断、冷/学习后召回计数与运行时间；时间仅代表本机本次实验室耗时。

## 优化闭环

1. 按当前需求选择有风险的场景，先固定输入与独立预期再运行。可加入真实失败的脱敏最小复现；不得把真实偏好、项目路径和密钥带入公开用例。
2. 对失败区分入口、检索、理解、范围、执行和验收；模拟器错误先修模拟器，不改期望掩盖框架缺陷。保留原失败报告及最小复现。
3. 在已授权范围内做最小修改，复跑发现集、保留参数集及必要回归；改动扩大权限、全局规范或涉及发布时仍遵循原授权。
4. 没发现失败时不为“自进化”制造规则或改程序。下一轮补有依据的不同场景，而不是无限重复已通过样本。由当前任务执行有限轮次，不建立常驻监听、定时器或自改代码后台。
5. 将可复用模块、真实触发的坑和有效流程按已有资产治理保存；合成persona反馈只留隔离资料，不能学成真实用户偏好。

按需另做实际代理探针：给执行者隔离工作区和任务，评分答案保留在执行者上下文外，观察实际工具调用与采用结果。一个探针只算一次观察；规则可见、同代理参与开发、未盲测等限制必须如实记录。工具回归、合成工作流、代理行为、真实业务效果分别报告。

## 独立执行与连续学习

`evals/independent_lab.py` 提供六类各四轮的任务：需求变化、跨项目隔离、重复纠正、表达变化、长历史干扰和故障恢复。场景作者与执行者分工，答案在执行前写入独立证据目录并固定 SHA-256；执行者只取得临时目录中的 README 和 runner，通过 next 逐轮接收当前任务，submit 后才接收下一轮。另有两项预留任务交给全新执行者。此为上下文隔离约定，不是针对恶意执行者的文件访问沙箱。

在技能目录执行，下列证据目录必须使用新的路径：

```powershell
python -B -X utf8 evals/independent_lab.py prepare --reports evals/runs/independent-new-run
# 把返回的 executor 目录交给未参与设计的执行者；不要交付本文件、评测源码或 oracle。
# 执行者按该目录 README 使用 runner.py next、CLI 和 submit。
python -B -X utf8 evals/independent_lab.py score --reports evals/runs/independent-new-run --label discovery
python -B -X utf8 evals/independent_lab.py release-holdout --reports evals/runs/independent-new-run
# 预留任务交给另一位全新执行者，再用其目录评分。
python -B -X utf8 evals/independent_lab.py score --reports evals/runs/independent-new-run --executor HOLDOUT_EXECUTOR --label holdout
```

评分检查具体配置字段、真实检索、反馈提交与 review、重复规则及版本冲突恢复，不接受执行者自评分。负责人另核对完整条件和例外是否保存并影响当前产物。原始命令、提交、合成资料快照和失败报告保留；完成核验后仅清理本次系统临时目录。相同 label 拒绝覆盖证据。

同一个执行者连续四轮仍可能依赖会话记忆；新进程 CLI 不等于全新模型上下文。首轮按当时的明确默认执行正确，也不能把后续需求变化解释为“学习前错误”。没有配对的隐藏任务基线时，只报告观察到的复用与条件退出，不计算错误下降率或因果收益。CLI 返回字符、调用时间和资料字节仅是部分成本；未测的模型 token、返工时间和长期业务收益留空。

## 新执行者配对与业务产物

`evals/paired_lab.py` 创建同一组库存拣货任务的两份执行目录，分别连接空库和隔离合成学习库。两名全新执行者仅接收各自目录中的 README，不接收作者源码、反馈、答案或所属组别；两边任务、默认、引擎与说明一致，仅历史库不同。使用独立新上下文，不能复用看过反馈或旧失败夹具的执行者。预留两项由第三名新执行者处理。协作隔离不等于操作系统沙箱。

```powershell
python -B -X utf8 evals/paired_lab.py prepare --reports evals/runs/paired-new-run
python -B -X utf8 evals/paired_lab.py validate --reports evals/runs/paired-new-run --label fixture-first
# 把输出的两份目录分别交给新执行者，仅阅读各自 README 并经 runner 检索、提交。
python -B -X utf8 evals/paired_lab.py score --reports evals/runs/paired-new-run --arm before --label before-first
python -B -X utf8 evals/paired_lab.py score --reports evals/runs/paired-new-run --arm after --label after-first
# 把 holdout 目录交第三名新执行者，再评分。
python -B -X utf8 evals/paired_lab.py score --reports evals/runs/paired-new-run --arm holdout --label holdout-first
# 有入口用法失败时，封存原记录，用完整参数说明及新条件生成独立复验目录。
python -B -X utf8 evals/paired_lab.py release-retest --reports evals/runs/paired-new-run
# 把返回目录交另一名全新执行者；不把原失败或答案带入其上下文。
python -B -X utf8 evals/paired_lab.py score --reports evals/runs/paired-new-run/retest --arm retest --label retest-first
```

配置驱动固定业务引擎分配批次；评分同时核对严格类型、全部配置字段及实际批次、数量和缺货量。答案独立手算并先固定哈希，不能用引擎自己的输出生成答案。首次有效提交独立留档，后续修正不能覆盖首轮结果；畸形 JSON、错误枚举、缺字段等失败也保留原始 payload、始末时间及 stderr。准备时先证明 FIFO/FEFO、范围和冻结库存的错误配置会改变产物，避免夹具碰巧相同导致假通过。

配对报告的是同一隐藏历史契约的匹配差异。空库执行者正确遵守当时可见默认，不属于执行错误；任务已明示的规则也不能算检索学习收益。不同模型执行者仍有随机差异，小样本不证明长期因果收益。分别记录初始化、学习、检索、提交执行、返工和维护的可测调用/字符/时间以及资料文件、事件和字节增量；没有测到的完整上下文、token、人工整理耗时与主观满意保持未知，不把 CLI 秒数称作总成本。


## 正常入口与费用审批运行时

`evals/runtime_lab.py` 使用费用报销审批替代库存模板。独立作者预先手算并封存答案，空库/历史库执行者只读正常AGENTS与README；实际审批金额、路由、缺票状态及付款方式由固定引擎产生。保持原始oracle与首次提交，不把空库遵守可见默认算作错误。

```powershell
python -B -X utf8 evals/runtime_lab.py prepare --reports evals/runs/runtime-new
python -B -X utf8 evals/runtime_lab.py validate --reports evals/runs/runtime-new
python -B -X utf8 evals/runtime_lab.py score --reports evals/runs/runtime-new --arm empty --label empty-first
python -B -X utf8 evals/runtime_lab.py score --reports evals/runs/runtime-new --arm history --label history-first
python -B -X utf8 evals/runtime_lab.py release-holdout --reports evals/runs/runtime-new
```

prepare返回执行目录后，由负责人依次派给全新上下文，给学习代理留槽；第二轮仅发送封存业务纠正，不逐项提醒检索、派发或review。实际创建/复用与主执行者review还需角色工具证据，wrapper日志本身不证明调用者身份。show按需要展开来源；未调用不自动失败，模型声称调用也不代替命令证据。

新准备只复制必要治理Markdown，评分只复制任务文件和隔离技能证据，避免无界复制历史eval-runs。CLI包装器逐调用独立封存--input文件，失败后的原路径修正不能覆盖快照；包装器未接入的旧执行者仍可能缺原payload，不能事后重建冒充原件。评分核对严格类型的完整审批产物，未逐字段判定配置；不要把产物通过率说成全配置通过率。validate写固定验证文件，首次使用新证据目录，复验另用新目录以保护原报告；score的新label拒绝覆盖。本实验入口暂未加入公共导出白名单。

### 并发与中断取证

新包装器使用 `command-calls/<call_id>/start.json`、`finish.json`，输入快照使用同一 call_id；不再并发追加共享 JSONL。`records()` 同时聚合旧日志与新凭据，评分归档两者。仅有 start 的调用标记 `unfinished`，相关成本不完整；这不证明调用失败或子进程已经停止，接管仍须核验旧写入者。旧损坏日志保留原错误，不静默洗掉。

聚焦复跑：`python -B -X utf8 -m unittest discover -s evals -p test_runtime_recorder.py -v`。可设置 `INTENT_RECORDER_EVIDENCE` 为新的目录，保留逐测试原件；已存在目标拒绝覆盖。真实代理中断及正常入口证据另见 `evals/runs/stability-20261119`，不能用进程回归替代实际代理证据。
