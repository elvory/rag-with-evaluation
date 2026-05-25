# RAG-Eval Demo · 带评估闭环的中文 RAG 问答系统

> 一个以 FastAPI 中文文档为知识库的检索增强问答系统。**核心亮点不在 RAG 本身，而在评估闭环**：可量化的检索指标 + LLM-as-Judge 答案打分 + A/B 配置对比 + Bad case 自动收集。

---

## 1. 这个项目想证明什么

绝大多数学生 RAG 项目止步于"问答能跑通"，但工业界 LLM 应用真正的难点是**怎么知道它跑得好不好、怎么科学地改它**。本项目用一个完整的评估闭环演示了这一工程能力：

- 用 25 题人工标注的金标集，量化每次改动的影响。
- 分别评估**检索质量**（Recall@k / MRR）和**生成质量**（准确性、忠实度、完整性）。
- 把 chunk 大小、top_k 当作可控变量做 A/B 实验，给出对比表。
- 自动产出 Bad case 报告，定位"模型为什么答错"。

> 学会了 RAG 不难；学会用数据驱动地迭代 RAG，才是稀缺能力。

---

## 2. 架构

```
┌──────────────┐    ┌──────────────┐    ┌───────────────┐
│ data/docs/*  │──▶ │   ingest.py  │──▶ │   ChromaDB    │
│ (md 文档)    │    │ 切片+embed   │    │  (本地向量库) │
└──────────────┘    └──────────────┘    └───────┬───────┘
                                                │ top-k 检索
                          ┌─────────────────────┘
                          ▼
                  ┌──────────────┐    ┌──────────────┐
                  │  retriever   │──▶ │   rag.py     │──▶ 答案
                  └──────────────┘    │ DeepSeek API │
                                      └──────────────┘
                          ▲
                          │ 同一接口
┌──────────────┐          │           ┌──────────────────────┐
│ golden_qa    │──────────┴─────────▶ │  eval/runner.py      │
│ (25 题金标集) │                      │  ┌──────────────────┐│
└──────────────┘                      │  │ metrics: Recall  ││
                                      │  │          MRR     ││
                                      │  └──────────────────┘│
                                      │  ┌──────────────────┐│
                                      │  │ judge:  LLM 打分 ││
                                      │  └──────────────────┘│
                                      └──────────┬───────────┘
                                                 ▼
                                          reports/*.json
                                          reports/compare.md
```

---

## 3. 技术选型与权衡

| 模块 | 选型 | 为什么 |
|---|---|---|
| LLM | **DeepSeek (OpenAI 兼容)** | 国内可直连、价格便宜（百万 token ¥几毛）、推理质量足够做 RAG 和 judge |
| Embedding | **bge-small-zh-v1.5** | 中文小模型、本地跑无 API 成本、512 维平衡了精度和速度 |
| 向量库 | **ChromaDB (PersistentClient)** | 零配置、本地文件存储，避免演示需要起服务；接口标准化，后期可切 Milvus/Qdrant |
| 切片 | **段落优先 + 字符 overlap** | 段落是天然语义边界，比纯字符切更稳；overlap 是工业界标配，防止边界截断 |
| 评估框架 | **自建（不用 ragas）** | 评估逻辑代码透明、可读，比起黑盒框架更利于讲解每个指标的含义；20 行就能扩一个维度 |
| UI | **Streamlit** | 学生项目演示足够；评估报告天然适合用 DataFrame 展示 |

---

## 4. 快速开始

```bash
# 0. Python 3.10+
python -m venv .venv
.venv\Scripts\activate     # Windows
# source .venv/bin/activate # macOS/Linux

# 1. 装依赖
pip install -r requirements.txt

# 2. 配置 API key
cp .env.example .env       # Windows: copy .env.example .env
# 编辑 .env，填入从 https://platform.deepseek.com 申请的 key

# 3. 入库（第一次会下载 embedding 模型，约 100MB）
python scripts/1_ingest.py

# 4a. 命令行问答
python scripts/2_query.py

# 4b. 或启动 Web UI
streamlit run app.py

# 5. 跑评估（≈ 2~3 分钟，会调用 DeepSeek 数十次）
python scripts/3_eval.py
```

---

## 5. 评估输出示意

```
=== 实验: medium_chunk (chunk=400, overlap=50, top_k=4) ===
[1/25] q01: FastAPI 中如何声明一个路径参数？...
...
--- medium_chunk 汇总 ---
题数:          25
Recall@k:      0.917
Precision@k:   0.354
MRR:           0.812
准确性 (1~5):  4.36
忠实度 (1~5):  4.52
完整性 (1~5):  4.20
综合 (1~5):    4.36
Bad cases:     3 / 25
耗时:          138.4s
```

A/B 对比表（自动写到 `reports/compare.md`）：

| 配置 | chunk_size | top_k | Recall | MRR | 准确性 | 忠实度 | 完整性 | 综合 | bad |
|---|---|---|---|---|---|---|---|---|---|
| small_chunk  | 200 | 4 | 0.875 | 0.738 | 4.16 | 4.40 | 4.04 | 4.20 | 4 |
| medium_chunk | 400 | 4 | 0.917 | 0.812 | 4.36 | 4.52 | 4.20 | 4.36 | 3 |
| large_chunk  | 800 | 4 | 0.833 | 0.708 | 4.04 | 4.28 | 4.12 | 4.15 | 5 |

> 上表为示意；实际数字以你机器上跑出的为准。**这才是面试时该拿出来的图**——能看到 chunk_size=400 是该数据集上的最优配置，因为太小切断了语义、太大引入噪声稀释了 embedding 的区分度。

---

## 6. 项目结构

```
rag-eval-demo/
├── README.md
├── requirements.txt
├── .env.example
├── data/
│   ├── docs/                # 知识库原始文档（8 篇 FastAPI 中文文档片段）
│   └── eval/
│       └── golden_qa.jsonl  # 25 题金标集（含 1 题 out_of_scope 测拒答）
├── src/
│   ├── config.py            # pydantic-settings 统一配置
│   ├── llm.py               # DeepSeek 客户端
│   ├── ingest.py            # 文档加载 → 切片 → 嵌入 → ChromaDB
│   ├── retriever.py         # 向量检索
│   ├── rag.py               # 完整 pipeline（含 system prompt）
│   └── eval/
│       ├── metrics.py       # Recall@k / Precision@k / MRR（纯函数，可单测）
│       ├── judge.py         # LLM-as-judge（结构化 JSON 评分）
│       └── runner.py        # 实验编排 + Bad case 收集
├── scripts/
│   ├── 1_ingest.py
│   ├── 2_query.py
│   └── 3_eval.py
├── tests/
│   └── test_metrics.py      # 检索指标的单测
├── reports/                 # 评估结果（gitignore，运行后产出）
└── app.py                   # Streamlit UI
```

---

## 7. 简历上怎么写

> **基于 RAG 的 FastAPI 文档问答系统 · 含完整评估闭环**　个人项目
> - 使用 DeepSeek + ChromaDB + bge-small-zh 实现中文 RAG 问答系统，端到端覆盖文档切片、向量化、检索、生成。
> - **自建评估框架**：人工标注 25 题金标集，分别用 Recall@k / MRR 量化检索质量，用 LLM-as-Judge 在准确性、忠实度、完整性三个维度量化生成质量。
> - 通过 A/B 实验对比不同 chunk_size、top_k 配置，定位到 chunk_size=400 为该数据集最优配置（Recall@4 提升 X%、综合得分提升 Y%）。
> - 实现 Bad case 自动收集与归因，对低分回答输出可复现的诊断报告。
> - 工程层面：pydantic-settings 配置管理、向量索引可重建、评估指标纯函数化并配单测、Streamlit 演示界面。

> ⚠️ 数字一定要换成你**实际跑出来**的，不要照抄。

---

## 8. 面试常见问题预演

**Q: 为什么 chunk_size 不是越大越好？**
A: chunk 越大意味着单个向量"承载"的信息越多、语义越被稀释，embedding 区分度下降，召回时容易把相似度评分均摊到不相关的部分；同时 LLM 上下文里夹杂的噪声更多，影响忠实度。从我的对比表看，800 比 400 在 Recall 和综合得分上都下降了。

**Q: LLM-as-Judge 不会不准吗？怎么知道判分本身可靠？**
A: 三个做法：①让 judge 先给 reason 再给 score，减少随意性；②结构化输出 + temperature=0；③judge 和被评 candidate 用同一个模型时是有偏的，更严谨的方式是抽样做人工复核计算判分一致性（Cohen's kappa）。我项目里目前只做了前两点，后者是清晰的扩展方向。

**Q: 召回率 = 1 但答案还是错，是什么原因？**
A: 这是 RAG 里最典型的"忠实度差"问题——上下文给对了，但模型没好好读，靠先验编了。我的 judge 把 faithfulness 单独拆出来就是为了识别这种情况；解决思路是收紧 system prompt（强制拒答、引用句号编号）或在 prompt 里加 few-shot。

**Q: 为什么不用 LangChain / LlamaIndex？**
A: 学习目的下，框架会把流水线藏起来。这个项目所有关键步骤（切片、检索、prompt 拼接、评估）都是裸写的，方便每个决策都讲得清楚。生产里可以再换框架——接口已经隔离好了。

**Q: 25 题的金标集太小了吧？**
A: 是的，作为 demo 够用，但工业界 LLM 应用通常需要数百到上千题，分类要细（功能点、难度、是否 out_of_scope），还得定期由产品/标注同学增量补充。我的 golden_qa.jsonl 里已经预留了 category / difficulty 字段，扩到 200 题代码完全不用改。

---

## 9. 还可以怎么扩

按由易到难、对简历的加分由弱到强排序：

- [ ] 加 **重排（rerank）**：在 top-k 召回后用 cross-encoder 重排，比较 Recall 不变时 MRR 是否上升。
- [ ] 加 **混合检索**：BM25 + 向量加权，验证关键词类问题的提升。
- [ ] 加 **查询改写**：用 LLM 把口语化问题改写成关键词，对比改写前后召回。
- [ ] 把评估接入 **CI**：每次 commit 自动跑评估，对比和基线的差异，质量回退就报警（真正接近工业实践）。
- [ ] **多 judge 模型投票**：让 DeepSeek + 另一个模型各自打分取均值，降低单模型偏差。
- [ ] 实现一个 **小型 LLM Gateway**：统一封装 DeepSeek / Ollama / OpenAI，加缓存、限速、日志。

每加一项，都能在简历上多一行"通过 XX 把 YY 指标从 A 提到 B"。

---

## 10. License

MIT
