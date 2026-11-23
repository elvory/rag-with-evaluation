# Phase 2 证据复核与检索优化实验报告

项目为 `rag-with-evaluation`，本地路径为 `D:\Projects\Python\rag-eval-demo`。本报告生成日期为 2026-11-23，时区为 Asia/Shanghai。

## 1. 完成情况与结论

完成了 Phase 1 本地快照、25 题官方资料与证据交叉核对、41 项证据审查清单、10 道留出集草案、200/300/400 三组真实 Dense 检索实验和 4 题的全索引排序诊断。自动化测试合计 56 项通过。

本次三组开发集实验中，300 字符配置的证据 Recall@4 为 0.920139、MRR@4 为 0.770833、Hit@4 为 1.000000，按预先声明的指标优先级保留为后续候选。200 和 400 都没有超过同轮 300 的证据 Recall。400 平均上下文 BGE tokens 增加 20.11%，同时证据 Recall 下降 3.4722 个百分点。

41 个开发集证据单元和 10 道新题仍待独立人工复核。正式留出集未冻结、未执行检索，因此当前结论仅适用于开发集及其待复核标注。未调用在线生成或 Judge，也没有答案正确率、忠实度或泛化成绩。

## 2. Phase 1 保护与代码版本

Phase 1 历史报告此前按清理要求移出项目，当前回收站中未找到可恢复记录。本轮首先用未改动的 Phase 1 代码、语料和题集重新真实运行，得到与历史记录一致的 0.854167 / 0.753472 / 0.875000 三项证据指标和 33 个片段。新报告明确标为重建验证，原 4 个实验索引仍保留。

Phase 1 快照保存为本地分支 `codex/phase1-baseline-snapshot` 和提交 `b56f3ee329d567c42caca46d1b045be03e4d35a1`。提交前检查了实际文件清单、大小和常见密钥特征，仅纳入代码、测试、配置示例及重建的文本记录，未纳入虚拟环境、模型缓存和索引。

Phase 2 工作分支为 `codex/phase2-evidence-experiments`，HEAD 为上述 Phase 1 快照，Phase 2 改动目前在未提交工作树中。三组实验记录的实际源码 SHA-256 为 `3ce37bd06a16bd0c35e5055fff9e467c3e377b682dbe8f22617c9b1620b90d12`，同时记录 `git_dirty=true`。

- [Phase 1 重建记录](PHASE1_BASELINE_REPORT.md)
- 本轮套件 ID 为 `20261123T053151Z-c67fe85ac289`，UTC 时间为 `2026-11-23T05:31:51+00:00`。
- 三组使用新的 `.eval_indexes/<run_id>/`，结果写入新的 `outputs/phase2/chunk-size/<suite_id>/`。
- Phase 1 已提交报告与快照内容一致，日常 `chroma_db/` 路径未创建。没有覆盖、删除或改名 Phase 1 报告。

## 3. 语料、题集与模型指纹

- 本轮语料集合 SHA-256 为 `e59f6061c8c72f1259bbe455460dcdd78f6227dcb9877c13026193f62486cc46`。
- 开发集 SHA-256 为 `4526811b750523932c0b9850375a71f4262ad216926fc26d537e5810a65df962`。
- 留出集草案 SHA-256 为 `0b3f842218bc374a147faae8098e6508becb1e857b7bdb74cf1f52e1bf43e588`。
- Embedding 为 `BAAI/bge-small-zh-v1.5`，revision 为 `7999e1d3359715c523056ef9478215996d62a620`。
- 文档与查询均做向量归一化，查询不加 instruction，距离为 cosine，设备为 CPU，向量维度 512，模型最大长度 512 tokens。
- 使用已有 `.venv` 和本地 Hugging Face 缓存。真实运行显式使用 `HF_HUB_OFFLINE=1`、`EMBED_LOCAL_FILES_ONLY=true` 和空的 DeepSeek Key，单进程顺序处理三组，复用同一 Embedding 实例。

Python 为 3.10.20，ChromaDB 为 1.5.9，Sentence Transformers 为 3.4.1，Transformers 为 4.57.6，Hugging Face Hub 为 0.36.2，PyTorch 为 2.6.0+cu124，NumPy 为 2.2.6。逐文件语料哈希与环境版本在 `comparison.json` 和逐题报告中保留。

## 4. 金标与证据审查

审查覆盖原有 25 道题及全部 39 个旧证据 ID。为 q04 补上“拒绝枚举外值”，为 q05 补上“路径参数必需”，当前共 41 个证据单元。旧引文、备选、问题、标准答案、来源与修改理由均保留在 `data/eval/evidence_review.json`，没有删除旧 ID 或困难问题。

主要修订包括默认 422 校验范围、参数来源推断前提、q13 的异步阻塞与 CPU 进程池说明、CORS 凭据示例、密码哈希示例、历史 OAuth 密码流程的适用范围，以及部署和鉴权问题的范围。

q21 改为明确的单主机 4 worker 场景，使用 `uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4`。旧 `uvicorn.workers` 弃用说明保留在语料背景中。q22 将 2×CPU+1 限定为 Gunicorn 的起点估算，q23 将反向代理写为按需使用，q25 明确应用级依赖覆盖 app 的路径操作。

所有项的 `human_confirmation_status` 为 `pending_review`。Codex 的官方资料与代码交叉核对没有被写成人工确认。q08 的整段列表、q25 的组合用途引文，以及部分答案中的补充说明，仍需要人工确认必要证据粒度和等义替代项。精确引文匹配可能漏掉其他正确表达。

证据审查清单在 `data/eval/evidence_review.json` 中逐项提供 question_id、evidence_id、来源文档、原始完整引文、预期结论、歧义、建议修改、当前备选、官方来源及人工状态。下表为索引。

| question_id | evidence_id | 来源文档 | 预期支持的结论 | 建议修改 | 人工状态 |
|---|---|---|---|---|---|
| q01 | q01.e1 | 01-path-params.md | 使用花括号声明路径占位符，并以同名函数参数接收 | keep_original | pending_review |
| q02 | q02.e1 | 01-path-params.md | 路径类型无法转换时默认返回 HTTP 422 与含位置和类型的 JSON 校验详情 | replace_quote | pending_review |
| q03 | q03.e1 | 01-path-params.md | 具体路由先于会匹配它的参数路由，否则路径文字会被当作参数 | keep_original | pending_review |
| q04 | q04.e1 | 01-path-params.md | 声明具有字符串值的枚举类型 | keep_original | pending_review |
| q04 | q04.e2 | 01-path-params.md | 使用枚举作为路径参数注解，使路径输入受其值约束 | keep_original | pending_review |
| q04 | q04.e3 | 01-path-params.md | 枚举之外的值会被拒绝 | add_required_unit | pending_review |
| q05 | q05.e1 | 01-path-params.md | 路径参数位于 URL 路径模板，由同名参数接收 | keep_original | pending_review |
| q05 | q05.e2 | 02-query-params.md | 查询字符串来自问号后的键值对 | keep_original | pending_review |
| q05 | q05.e3 | 02-query-params.md | 查询参数可选，也可声明默认值 | keep_original | pending_review |
| q05 | q05.e4 | 01-path-params.md | 路径参数是 URL 路径中的必需部分，缺少则不能匹配该路由 | add_required_unit | pending_review |
| q06 | q06.e1 | 02-query-params.md | 用默认值 None 使普通查询参数可省略 | keep_original | pending_review |
| q07 | q07.e1 | 02-query-params.md | 对 bool 查询参数，short=1 是真值 | keep_original | pending_review |
| q08 | q08.e1 | 03-request-body.md | Pydantic 模型可用于声明请求体 | keep_original | pending_review |
| q08 | q08.e2 | 03-request-body.md | FastAPI 解析 JSON、转换和校验类型、生成错误并公开 JSON Schema | keep_original | pending_review |
| q09 | q09.e1 | 03-request-body.md | 默认参数来源的推断规则，包含路径、查询、请求体三种情况 | replace_quote | pending_review |
| q10 | q10.e1 | 04-dependencies.md | 使用 Depends 将可调用依赖声明在 FastAPI 路径操作上 | keep_original | pending_review |
| q11 | q11.e1 | 04-dependencies.md | FastAPI 的依赖可以是类，因为类可调用 | keep_original | pending_review |
| q11 | q11.e2 | 04-dependencies.md | FastAPI 解析类的构造参数，并把实例作为依赖结果 | replace_quote | pending_review |
| q12 | q12.e1 | 04-dependencies.md | 同一请求中的重复依赖默认可复用缓存 | keep_original | pending_review |
| q13 | q13.e1 | 05-async-await.md | 需要等待支持 await 的异步库时使用 async def | keep_original | pending_review |
| q13 | q13.e2 | 05-async-await.md | 只需调用同步阻塞库时，路由可声明为普通 def | replace_quote | pending_review |
| q13 | q13.e3 | 05-async-await.md | FastAPI 在线程池调度普通 def 路径操作 | keep_original | pending_review |
| q13 | q13.e4 | 05-async-await.md | 同一应用支持不同路径操作分别采用同步或异步声明 | keep_original | pending_review |
| q14 | q14.e1 | 05-async-await.md | 在 async 路由中直接调用同步阻塞 requests.get 会阻塞所在 worker 的事件循环 | keep_original | pending_review |
| q15 | q15.e1 | 06-middleware.md | 后添加的中间件在外层，请求先运行，响应后运行 | keep_original | pending_review |
| q16 | q16.e1 | 06-middleware.md | 用 @app.middleware("http") 注册 HTTP 中间件 | keep_original | pending_review |
| q16 | q16.e2 | 06-middleware.md | 在 call_next 前后量耗时并写入响应的 X-Process-Time | replace_quote | pending_review |
| q17 | q17.e1 | 06-middleware.md | FastAPI 的 CORSMiddleware 可用于跨域处理 | keep_original | pending_review |
| q17 | q17.e2 | 06-middleware.md | 将 CORSMiddleware 注册到应用，并显式配置允许的源、方法和头 | replace_quote | pending_review |
| q18 | q18.e1 | 07-security-oauth2.md | 历史教学流程中提交用户名密码到示例 token 端点，换取访问令牌 | keep_original | pending_review |
| q18 | q18.e2 | 07-security-oauth2.md | 后续访问在 Authorization 头中以 Bearer 发送访问令牌 | keep_original | pending_review |
| q19 | q19.e1 | 07-security-oauth2.md | JWT 密钥从环境变量或部署机密配置读取并与源码分离 | replace_quote | pending_review |
| q20 | q20.e1 | 07-security-oauth2.md | 密码只保存哈希，例子使用 pwdlib/Argon2 | replace_quote | pending_review |
| q20 | q20.e2 | 07-security-oauth2.md | 用推荐配置生成哈希，在登录时把提交的密码与保存哈希比较 | replace_quote | pending_review |
| q21 | q21.e1 | 08-deployment.md | 单机 Uvicorn 以 --workers 4 启动 main:app | replace_quote | pending_review |
| q21 | q21.e2 | 08-deployment.md | 开发用途的 --reload 与 --workers 不可同时启用 | replace_quote | pending_review |
| q22 | q22.e1 | 08-deployment.md | Gunicorn 建议从 2 × CPU 核数 + 1 起步，再按负载压测调整 | replace_quote | pending_review |
| q23 | q23.e1 | 08-deployment.md | 反向代理在入口接受连接并将应用请求转发至 Uvicorn | replace_quote | pending_review |
| q23 | q23.e2 | 08-deployment.md | 反向代理可负责 TLS、静态内容及入口限速 | replace_quote | pending_review |
| q25 | q25.e1 | 06-middleware.md | 将鉴权依赖注册为应用级依赖，使其作用到该应用的路径操作 | replace_quote | pending_review |
| q25 | q25.e2 | 06-middleware.md | HTTP 中间件用于请求耗时、日志、跨域等跨路由处理 | keep_original | pending_review |

官方核对来源包括 [FastAPI 路径参数](https://fastapi.tiangolo.com/tutorial/path-params/)、[请求体](https://fastapi.tiangolo.com/tutorial/body/)、[异步说明](https://fastapi.tiangolo.com/async/)、[中间件](https://fastapi.tiangolo.com/tutorial/middleware/)、[CORS](https://fastapi.tiangolo.com/tutorial/cors/)、[应用级依赖](https://fastapi.tiangolo.com/tutorial/dependencies/global-dependencies/)、[JWT 与密码哈希教程](https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/)、[Uvicorn 部署](https://uvicorn.dev/deployment/)。逐题细分链接和核对日期保存在审查 JSON。

## 5. 开发集与留出集

开发集固定为原 q01–q25，保留原顺序，包含 24 道可答题和 q24 一道库外题。全部题目已有开发使用历史，本次比较只使用这一开发集。语料和标准答案在实验前修订并记录新指纹，三组使用完全相同的新版本。Phase 1 原 300 的指标无法与本轮新 300 直接用作 chunk 优化幅度，因为语料、部分题面、标准答案和证据集合都已修订。

`data/eval/holdout_draft.jsonl` 包含 h01–h10 共 10 道草案，其中 8 道可答题、2 道近域不可答题和 12 个证据单元。覆盖事实、同义转换、多段证据、易混概念。全部问题仍为 pending_review，没有运行候选排序或生成评分。

当前没有创建 `holdout_frozen.jsonl` 或冻结清单。正式留出集入口需要人工审核状态、题集哈希、语料哈希、指标实现哈希、Embedding 修订和一个预选配置都匹配。套件只支持开发集，不能通过它对正式留出集做三组扫描。独立测试验证尚未完成。

## 6. 固定实验协议与真实对照

三组固定 overlap=50、K=4、Embedding 与 revision、语料、开发集、指标实现、cosine 距离与模型配置。仅 chunk size 为 200、300、400。每组新建独立 Chroma 索引。运行前后比较源码、数据、环境与模型配置指纹，变量漂移或结果不完整时不发布比较。

预先声明的候选选择规则为证据 Recall 降序、证据 MRR 降序、平均 BGE 上下文 tokens 升序，仍相同则报告并列。全部 25 题均保留在逐题记录中，指标按 24 道可答题宏平均，库外题使用 null。MRR 按原始块排名，重复来源占据实际位置。

| Chunk Size | 片段数 | 证据 Recall@4 | 证据 MRR@4 | 证据 Hit@4 | 文档 Recall | 文档 MRR | 文档 Precision | 文档 Hit |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 200 | 54 | 0.760417 | 0.732639 | 0.833333 | 1.000000 | 0.979167 | 0.652778 | 1.000000 |
| 300 | 34 | 0.920139 | 0.770833 | 1.000000 | 1.000000 | 0.906250 | 0.631944 | 1.000000 |
| 400 | 28 | 0.885417 | 0.753472 | 0.916667 | 1.000000 | 0.937500 | 0.576389 | 1.000000 |

文档 Precision 使用唯一返回来源数作分母，其他文档集合指标也去重计数；两层 MRR 都使用原始块位置。所有组检索成功 25 题、失败 0，生成和 Judge 各跳过 25 题。

| Chunk Size | 平均字符 | 字符中位数 | 字符 P95 | 平均 BGE tokens | token 中位数 | token P95 | 实验内部秒数 |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 200 | 763.32 | 765 | 897 | 423.08 | 418 | 517 | 1.185 |
| 300 | 1130.28 | 1143 | 1260 | 604.00 | 598 | 683 | 0.991 |
| 400 | 1346.28 | 1343 | 1511 | 725.44 | 719 | 849 | 1.012 |

上下文为按原始排名用两个换行拼接的四个块，长度统计覆盖全部 25 次查询。tokens 使用本实验 BGE tokenizer，未加特殊 token，未截断，未包含问题或生成 Prompt。不同切片大小对应不同上下文预算，结果同时报告检索质量和上下文代价。内部时间未包含 Python 导入、模型初始化及额外全索引诊断，运行顺序和缓存未做性能实验控制，因此仅作参考。

## 7. 逐题差异

每个格依次为证据 Recall / RR / Hit，完整文档级差异、上下文差异与前后命中 ID 在 comparison.json 的 paired_delta_vs_300 中保留。

| 题目 | 200 | 300 | 400 |
|---|---|---|---|
| q01 | 1.0000 / 1.0000 / 1.0000 | 1.0000 / 1.0000 / 1.0000 | 1.0000 / 1.0000 / 1.0000 |
| q02 | 1.0000 / 1.0000 / 1.0000 | 1.0000 / 1.0000 / 1.0000 | 1.0000 / 1.0000 / 1.0000 |
| q03 | 1.0000 / 1.0000 / 1.0000 | 1.0000 / 1.0000 / 1.0000 | 0.0000 / 0.0000 / 0.0000 |
| q04 | 0.0000 / 0.0000 / 0.0000 | 0.3333 / 1.0000 / 1.0000 | 1.0000 / 1.0000 / 1.0000 |
| q05 | 0.5000 / 0.3333 / 1.0000 | 0.7500 / 0.5000 / 1.0000 | 0.7500 / 0.5000 / 1.0000 |
| q06 | 1.0000 / 1.0000 / 1.0000 | 1.0000 / 1.0000 / 1.0000 | 1.0000 / 1.0000 / 1.0000 |
| q07 | 0.0000 / 0.0000 / 0.0000 | 1.0000 / 1.0000 / 1.0000 | 0.0000 / 0.0000 / 0.0000 |
| q08 | 1.0000 / 1.0000 / 1.0000 | 1.0000 / 0.5000 / 1.0000 | 1.0000 / 1.0000 / 1.0000 |
| q09 | 1.0000 / 0.5000 / 1.0000 | 1.0000 / 0.5000 / 1.0000 | 1.0000 / 0.5000 / 1.0000 |
| q10 | 0.0000 / 0.0000 / 0.0000 | 1.0000 / 0.2500 / 1.0000 | 1.0000 / 0.2500 / 1.0000 |
| q11 | 0.5000 / 1.0000 / 1.0000 | 1.0000 / 1.0000 / 1.0000 | 1.0000 / 1.0000 / 1.0000 |
| q12 | 1.0000 / 0.2500 / 1.0000 | 1.0000 / 0.2500 / 1.0000 | 1.0000 / 1.0000 / 1.0000 |
| q13 | 0.7500 / 1.0000 / 1.0000 | 1.0000 / 1.0000 / 1.0000 | 1.0000 / 1.0000 / 1.0000 |
| q14 | 1.0000 / 1.0000 / 1.0000 | 1.0000 / 1.0000 / 1.0000 | 1.0000 / 0.5000 / 1.0000 |
| q15 | 1.0000 / 0.5000 / 1.0000 | 1.0000 / 0.5000 / 1.0000 | 1.0000 / 1.0000 / 1.0000 |
| q16 | 1.0000 / 1.0000 / 1.0000 | 1.0000 / 1.0000 / 1.0000 | 1.0000 / 1.0000 / 1.0000 |
| q17 | 0.5000 / 1.0000 / 1.0000 | 0.5000 / 0.2500 / 1.0000 | 1.0000 / 0.5000 / 1.0000 |
| q18 | 0.0000 / 0.0000 / 0.0000 | 1.0000 / 0.2500 / 1.0000 | 1.0000 / 0.3333 / 1.0000 |
| q19 | 1.0000 / 1.0000 / 1.0000 | 1.0000 / 1.0000 / 1.0000 | 1.0000 / 1.0000 / 1.0000 |
| q20 | 1.0000 / 1.0000 / 1.0000 | 1.0000 / 1.0000 / 1.0000 | 1.0000 / 1.0000 / 1.0000 |
| q21 | 1.0000 / 1.0000 / 1.0000 | 1.0000 / 1.0000 / 1.0000 | 1.0000 / 1.0000 / 1.0000 |
| q22 | 1.0000 / 1.0000 / 1.0000 | 1.0000 / 1.0000 / 1.0000 | 1.0000 / 1.0000 / 1.0000 |
| q23 | 1.0000 / 1.0000 / 1.0000 | 1.0000 / 1.0000 / 1.0000 | 1.0000 / 1.0000 / 1.0000 |
| q24 | N/A / N/A / N/A | N/A / N/A / N/A | N/A / N/A / N/A |
| q25 | 1.0000 / 1.0000 / 1.0000 | 0.5000 / 0.5000 / 1.0000 | 0.5000 / 0.5000 / 1.0000 |

- 200 相比 300，证据 Recall 改善 1 题（q25），下降 7 题（q04、q05、q07、q10、q11、q13、q18），持平 16 题。库外题独立列为 N/A。
- 400 相比 300，证据 Recall 改善 2 题（q04、q17），下降 2 题（q03、q07），持平 20 题。库外题独立列为 N/A。

400 对 q04、q17 有帮助，但损失 q03、q07。200 只在 q25 的证据覆盖上优于 300，并且多道题下降。本轮无法支持“更大块更好”或“换成 400 可提升整体效果”的结论，保留 300 作为待独立验证的候选。

## 8. 四题失败与历史案例复盘

全索引诊断为独立查询，保留全部真实候选及排名。四题乘三组的 12 个诊断前缀均与主实验 Top-4 一致，以下排名可用于解释本次截断位置。诊断记录中的每个必要引文在对应索引中都存在，因此这四题没有观察到完整引文在全索引中消失的情况。更深的语义匹配原因仍需干预实验，规则筛选出的候选并未被自动当作最终根因。

### q02

当前问题为“如果路径参数类型不匹配会怎么样？”。

Phase 1 历史现象为文件命中但证据未覆盖。复核把默认 422 校验行为、detail 的位置与类型说明写明确，并保留了旧引文与修改理由。当前三组都在首位命中完整证据。

预期证据如下。

- `q02.e1`，来源 `01-path-params.md`，引文“路径参数无法转换为所声明的类型时会返回 HTTP 422，JSON 的 `detail` 中包含错误位置和类型。”。

| 配置 | 证据 Recall / RR / Hit | 各单元全索引排名 |
|---|---|---|
| 200 | 1.0000 / 1.0000 / 1.0000 | q02.e1=1 |
| 300 | 1.0000 / 1.0000 / 1.0000 | q02.e1=1 |
| 400 | 1.0000 / 1.0000 / 1.0000 | q02.e1=1 |

300 组真实 Top-4 如下，全文与其他两组的候选保存在逐题 JSON。

| 排名 | 来源 | 余弦相似度 | 片段开头 |
|---:|---|---:|---|
| 1 | 01-path-params.md | 0.678739 | ` 传递给你的函数。路径参数必须出现在 URL 路径中，缺失时该路由不匹配。 ## 类型转换与校验 FastAPI 按类型注解校验路径参数。默认情况下，路径参数无法转换为所声明的类型时会返回 HTTP 422，JSON … |
| 2 | 01-path-params.md | 0.645627 | # 路径参数 在路由路径字符串中用 `{参数名}` 声明路径参数，并在函数签名中声明同名参数： ```python from fastapi import FastAPI app = FastAPI() @app.get… |
| 3 | 03-request-body.md | 0.613397 | t[Image] \| None = None ``` ## 请求体 + 路径 + 查询参数同时使用 ```python @app.put("/items/{item_id}") async def update_item… |
| 4 | 01-path-params.md | 0.597731 | ould be a valid integer" } ] } ``` ## 顺序很重要 创建路径操作时，固定路径必须放在带参数路径之前。例如 `/users/me` 必须声明在 `/users/{user_id}` 之前… |

本题当前已命中。语料及标签修订、切片边界与向量都发生关联变化，不能把历史改善单独归因于 chunk size，也不能凭此证明旧标注是唯一原因。

先让人工确认引文足以支持完整答案。保留该题用于回归，后续检索调参关注其余真实缺口。

### q04

当前问题为“如何限制路径参数只能取某几个固定值？”。

该题需要枚举定义、在路径函数中使用枚举类型、拒绝枚举外取值三项证据，新增第三项使评估覆盖标准答案的必要要点。

预期证据如下。

- `q04.e1`，来源 `01-path-params.md`，引文“class ModelName(str, Enum):”。
- `q04.e2`，来源 `01-path-params.md`，引文“@app.get("/models/{model_name}") / async def get_model(model_name: ModelName):”。
- `q04.e3`，来源 `01-path-params.md`，引文“不在枚举中的值会被拒绝。”。

| 配置 | 证据 Recall / RR / Hit | 各单元全索引排名 |
|---|---|---|
| 200 | 0.0000 / 0.0000 / 0.0000 | q04.e1=44，q04.e2=29，q04.e3=29 |
| 300 | 0.3333 / 1.0000 / 1.0000 | q04.e1=1，q04.e2=19，q04.e3=19 |
| 400 | 1.0000 / 1.0000 / 1.0000 | q04.e1=1，q04.e2=1，q04.e3=1 |

300 组真实 Top-4 如下，全文与其他两组的候选保存在逐题 JSON。

| 排名 | 来源 | 余弦相似度 | 片段开头 |
|---:|---|---:|---|
| 1 | 01-path-params.md | 0.680387 | ould be a valid integer" } ] } ``` ## 顺序很重要 创建路径操作时，固定路径必须放在带参数路径之前。例如 `/users/me` 必须声明在 `/users/{user_id}` 之前… |
| 2 | 04-dependencies.md | 0.631614 | 把这个结果赋给路径操作函数中的参数。 ## 类作为依赖 可调用对象不限于函数，类同样可以做依赖： ```python class CommonQueryParams: def __init__(self, q: str … |
| 3 | 03-request-body.md | 0.619096 | t[Image] \| None = None ``` ## 请求体 + 路径 + 查询参数同时使用 ```python @app.put("/items/{item_id}") async def update_item… |
| 4 | 02-query-params.md | 0.618757 | # 查询参数 未显式声明参数来源时，未出现在路径模板中的普通标量参数通常作为查询参数： ```python from fastapi import FastAPI app = FastAPI() @app.get("/i… |

300 只取到枚举定义，其余两项在全索引排名 19；400 把三项放进同一高排名片段，200 的定义与用法片段分别位于 44、29。观测支持切片内容组合与排序共同影响、Top-4 截断这个机制。每项在索引里都存在，无法把当前缺失归为语料没有证据。尚未用重排或其他 Embedding 对照来隔离深层原因。

优先比较候选池扩大后能否稳定覆盖三项，再评估有限候选上的重排。无需为了本题只保留更容易的枚举定义。

### q17

当前问题为“处理跨域用什么？”。

需要 CORSMiddleware 引入以及注册/配置的两项证据。修订 CORS 示例的凭据、允许方法和请求头条件是官方文档一致性修复。

预期证据如下。

- `q17.e1`，来源 `06-middleware.md`，引文“from fastapi.middleware.cors import CORSMiddleware”。
- `q17.e2`，来源 `06-middleware.md`，引文“app.add_middleware( /     CORSMiddleware, /     allow_origins=["https://example.com"], /     allow_credentials=True, /     allow_methods=["GET", "POST"], /     allow_headers=["Authorization", "Content-Type"],”。

| 配置 | 证据 Recall / RR / Hit | 各单元全索引排名 |
|---|---|---|
| 200 | 0.5000 / 1.0000 / 1.0000 | q17.e1=1，q17.e2=20 |
| 300 | 0.5000 / 0.2500 / 1.0000 | q17.e1=4，q17.e2=11 |
| 400 | 1.0000 / 0.5000 / 1.0000 | q17.e1=2，q17.e2=2 |

300 组真实 Top-4 如下，全文与其他两组的候选保存在逐题 JSON。

| 排名 | 来源 | 余弦相似度 | 片段开头 |
|---:|---|---:|---|
| 1 | 05-async-await.md | 0.482381 | 交给进程池或独立进程。线程池适合阻塞 I/O，也可用于会释放 GIL 的扩展函数。 ## 简单规则 - 你**必须** `await`：用 `async def`。 - 你**不能** `await`，但用了三方阻塞库：… |
| 2 | 05-async-await.md | 0.453361 | 据库驱动 `asyncpg`、`httpx.AsyncClient`），用 `async def`： ```python @app.get("/items/") async def read_items(): resul… |
| 3 | 05-async-await.md | 0.440089 | # 并发与 async / await FastAPI 的同一个应用可以混用普通 `def` 和 `async def` 路径操作函数。根据每个路由调用的库选择写法。 ## 什么时候用 `async def` 如果你的路… |
| 4 | 06-middleware.md | 0.435942 | Time"] = str(process_time) return response ``` 中间件函数接收： - `request`：一个 `Request` 对象。 - `call_next`：一个函数，它会接收 `… |

300 的前三位来自异步主题，第四位包含引入信息，注册配置排名 11；200 的配置排名 20；400 两项都在第 2 位。观测支持短术语查询的 Dense 排序偏离和候选截断，尚不能确认是 Embedding 模型能力、表述、块内容混合中的哪一项占主因。

用开发集中更多跨域/CORS 术语题检查问题是否稳定。可先试候选重排，若关键字类持续漏召回，再比较带明确中文/API 分词策略的 BM25 融合。

### q25

当前问题为“FastAPI 中，如何对一个应用的路径操作统一鉴权，HTTP 中间件更适合承担什么工作？”。

Phase 1 问题原文为“依赖注入和中间件，哪个更适合做全局鉴权？”。

原题“哪个更适合全局鉴权”存在范围和普遍推荐歧义。现在限定 app 的路径操作，并以官方的应用级 dependencies 配置和中间件跨路由用途提供证据。历史问题和标准答案在审查清单中完整保留。

预期证据如下。

- `q25.e1`，来源 `04-dependencies.md`，引文“应用级鉴权可以通过 `FastAPI(dependencies=[Depends(verify_token)])` 配置，对该应用的路径操作生效。”。
- `q25.e2`，来源 `06-middleware.md`，引文“- 记录请求耗时、写入日志。 / - 处理 CORS（跨域资源共享），但更推荐使用 `CORSMiddleware`。”。

| 配置 | 证据 Recall / RR / Hit | 各单元全索引排名 |
|---|---|---|
| 200 | 1.0000 / 1.0000 / 1.0000 | q25.e1=1，q25.e2=4 |
| 300 | 0.5000 / 0.5000 / 1.0000 | q25.e1=2，q25.e2=5 |
| 400 | 0.5000 / 0.5000 / 1.0000 | q25.e1=2，q25.e2=6 |

300 组真实 Top-4 如下，全文与其他两组的候选保存在逐题 JSON。

| 排名 | 来源 | 余弦相似度 | 片段开头 |
|---:|---|---:|---|
| 1 | 06-middleware.md | 0.647455 | # 中间件 中间件是一个函数，它在每个请求被路径操作处理**之前**运行，也在每个响应返回**之前**运行。 ## 创建中间件 使用 `@app.middleware("http")` 装饰器创建中间件： ```pyth… |
| 2 | 04-dependencies.md | 0.635212 | mmons: CommonQueryParams = Depends()): ... ``` FastAPI 按路径操作函数的参数解析规则处理类的构造参数，并把构造出的实例作为依赖结果。 ## 子依赖 依赖可以依赖其它依… |
| 3 | 08-deployment.md | 0.630921 | # 部署 FastAPI 应用需要 ASGI 服务器来运行，Uvicorn 是其中一种选择。 ## 直接运行 Uvicorn ```bash uvicorn main:app --host 0.0.0.0 --port … |
| 4 | 05-async-await.md | 0.623891 | # 并发与 async / await FastAPI 的同一个应用可以混用普通 `def` 和 `async def` 路径操作函数。根据每个路由调用的库选择写法。 ## 什么时候用 `async def` 如果你的路… |

300 的应用级依赖证据在第 2 位，另一用途证据在第 5 位；400 为第 2、6 位；200 为第 1、4 位。中间件用途落在 Top-4 外导致部分覆盖。q25.e2 引文同时含日志和 CORS 行，人工仍需确认这种组合引文与必需结论边界是否合适。当前规则只判断引文，无法替代语义充分性判定。

保留失败与标注歧义。人工先确定必要用途是否需要整段引文，再用冻结后的标签评估候选重排，避免根据某个配置的分数改写标签。


## 9. 自动化验证

完整回归测试为 `56 passed in 17.03s`，Phase 1 原有 39 项保留，新增 17 项测试实例。`pip check` 返回 `No broken requirements found.`，`git diff --check` 通过。

新增覆盖原 25 题的 ID 和顺序、41 项当前标注与 39 项旧快照的映射、待审核状态、正式留出冻结/哈希门槛、固定单变量配置、源码/语料/题集/运行环境/模型/指标漂移、独立索引、上下文长度、原始排名、JSON null 与严格 JSON、以及第二组失败时保留已有报告和已完成的第一组结果。

集成测试使用替身验证编排和错误分支，三组正式指标全部来自本地真实 BGE 和 Chroma。两者的结果范围在报告中分别说明。

## 10. 复现入口与产物

在项目根目录使用已有环境执行。

```powershell
$env:DEEPSEEK_API_KEY = ''
$env:EMBED_LOCAL_FILES_ONLY = 'true'
$env:HF_HUB_OFFLINE = '1'
.\.venv\Scripts\python.exe scripts/4_chunk_experiments.py --split development
.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider
```

每次执行会建立新的独立目录，不覆盖已有套件。具体参数固定在 suite 中，运行信息与全部候选永久保留到该次输出。

- [三组比较与逐题配对 JSON](phase2/chunk-size/20261123T053151Z-c67fe85ac289/comparison.json)
- [三组比较摘要](phase2/chunk-size/20261123T053151Z-c67fe85ac289/comparison.md)
- [四题全索引候选与排名](phase2/chunk-size/20261123T053151Z-c67fe85ac289/retrieval_diagnostics.json)

本轮已生成本文件 `outputs/PHASE2_EXPERIMENT_REPORT.md`。证据清单及草案在 `data/eval/`，三组完整逐题 JSON 由 comparison.json 中的 report 路径定位。

## 11. 简历价值与仍待验证的成果

可以准确描述已实现并验证了本地 BGE+Chroma 检索评估、证据级指标与原始块 MRR、独立索引、受控切片实验、逐题/全索引排名诊断，以及 56 项回归测试。也可以描述建立了 25 道开发题、41 个待复核证据单元及 10 道待复核留出草案，并据开发集实测保留 300 配置。

可用的简历候选文字为“构建基于 BGE 与 ChromaDB 的中文文档检索评估，按证据单元计算 Recall@K、MRR 与 Hit；固定模型和语料完成三组切片对照，保留逐题候选与失败诊断，建立 56 项回归测试。”如填写当前 0.9201 Recall，需要明确样本为开发集、标注仍待人工复核。

尚不能写成已完成的人工金标、独立测试集成绩、检索优化提升 X%、回答准确率、Faithfulness 或线上性能提升。当前 300 沿用原初始参数，在本轮候选中表现最高。证据精确引文的长度、等义遗漏和权重仍影响分数，小语料与 24 道适用题也限制外推。

## 12. Phase 3 建议与 Git 状态

优先人工确认审查清单和留出草案，然后冻结预选的 300 配置进行独立验证。当前三组文档 Recall 都为 1，证据覆盖却不同，说明文件命中无法代替证据充分性。

值得做一次小规模 Reranker 对照。300 配置下，四题诊断中的必要证据最晚出现在全索引第 19 位，提示可以试取候选 20 后重排到最终 4，固定语料、标签与预算，记录质量和延迟。该结果只提供实验方向，当前没有运行重排模型，也没有验证收益。Hybrid Search 可作为术语类问题持续漏召回时的后续分支，当前优先级低于证据确认与候选排序验证。

Phase 2 修改或新增的文件如下。

- `README.md`
- `data/docs/01-path-params.md`
- `data/docs/02-query-params.md`
- `data/docs/03-request-body.md`
- `data/docs/04-dependencies.md`
- `data/docs/05-async-await.md`
- `data/docs/06-middleware.md`
- `data/docs/07-security-oauth2.md`
- `data/docs/08-deployment.md`
- `data/eval/golden_qa.jsonl`
- `scripts/3_eval.py`
- `src/eval/runner.py`
- `tests/test_runner.py`
- `data/eval/evidence_review.json`
- `data/eval/holdout_draft.jsonl`
- `scripts/4_chunk_experiments.py`
- `src/eval/datasets.py`
- `src/eval/suite.py`
- `tests/test_evidence_review.py`
- `tests/test_phase2_datasets.py`
- `tests/test_phase2_suite.py`

另新增本报告与 `outputs/phase2/` 下的九个真实实验文件。当前分支 `codex/phase2-evidence-experiments`，HEAD `b56f3ee`。Phase 1 快照已本地提交，Phase 2 工作树尚未暂存和提交。未执行 Git push、force push、部署或收费服务请求。
