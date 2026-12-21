# FastAPI 中文文档问答与 RAG 评估

项目使用本地 Embedding 和向量索引检索 FastAPI 中文文档。评估默认只运行检索，可逐题查看候选排序、文档命中和证据覆盖。CLI 和 Streamlit 提供可选的生成式问答。

```text
data/docs/*.md → 段落切片 + overlap → BGE Embedding → ChromaDB
问题 → BGE Embedding → Top K 片段 ┬→ 匹配金标文档和证据 → 评估报告
                                   └→ 构建 Prompt → DeepSeek → 答案（可选）
```

## 结果速览（最终验证）

固定配置 `chunk_size=300`、`overlap=50`、`top_k=4`，BGE-small-zh-v1.5 本地向量化、ChromaDB 索引。指标为证据级（必要证据单元是否进入 Top-4），仅汇总可答题：

| 题集 | 可答 / 总题数 | 证据 Recall@4 | 证据 MRR@4 | 证据 Hit@4 |
| --- | ---: | ---: | ---: | ---: |
| 修订后开发集 | 24 / 25 | 0.885 | 0.719 | 0.917 |
| 冻结留出集 | 8 / 10 | 0.563 | 0.448 | 0.625 |

300 字符配置由 200/300/400 受控切片对比选出（按证据 Recall → MRR → 上下文 token 数排序）。留出集样本小（8 道可答题），0.563 如实报告，逐题漏召回原因见「最终检索验证」与最终实验报告。

## 跑检索基线

在仓库根目录执行。检索评估使用本地模型和本地索引，无需配置 DeepSeek API Key。已配置项目 `.venv` 时，直接使用其中的 Python。

```powershell
.\.venv\Scripts\python.exe scripts/3_eval.py --mode retrieval
```

在新环境中使用 Python 3.10 安装本次验证使用的关键依赖版本，再运行评估。

```powershell
python -m pip install -r requirements-phase1.lock.txt
python scripts/3_eval.py --mode retrieval
```

首次运行需要从 Hugging Face 获取 BGE 模型。已验证环境为 Windows、Python 3.10.20、PyTorch 2.6.0+cu124，Embedding 在 CPU 上运行。依赖清单记录关键版本，PyTorch 的平台构建和部分传递依赖由安装环境决定。若要获取本次使用的 PyTorch 构建，见 [PyTorch 2.6.0 安装说明](https://pytorch.org/get-started/previous-versions/#v260)。

默认在 CPU 上运行 `BAAI/bge-small-zh-v1.5`，模型修订为 `7999e1d3359715c523056ef9478215996d62a620`，ChromaDB 使用余弦距离。初始配置为 `chunk_size=300`、`overlap=50`、`top_k=4`。切片按空行分段并尽量打包到目标字符数，相邻片段追加前一片段的尾部字符。长段落或重叠可能使片段超过目标字符数。缓存就绪后可设置 `EMBED_LOCAL_FILES_ONLY=true`，仅从本地读取模型。

每次运行使用独立的 `.eval_indexes/<run_id>/`，问答演示索引默认使用 `chroma_db/`。结果写入 `outputs/baseline/<run_id>/`。

- `report.json` 记录配置、环境和版本信息、指标分母、逐题检索信息、匹配的证据及失败样本。
- `summary.md` 提供适合直接阅读的摘要。

可用 `--chunk-size`、`--overlap`、`--top-k` 和 `--name` 调整评估。对比时保留原始报告并使用同一语料、题集、Embedding 和 K。若只比较切片大小，在同样的 overlap 下改一个变量。直接报告实测结果及样本范围。

## 第一期历史基线

在 `300/50/4` 配置下，8 篇语料生成 33 个片段。24 道可答题参与检索汇总，另有 1 道语料外题。

| 粒度 | Recall@4 | MRR@4 | Hit Rate@4 |
| --- | ---: | ---: | ---: |
| 文档 | 0.958 | 0.938 | 0.958 |
| 证据 | 0.854 | 0.753 | 0.875 |

这组指标来自一期语料和标注，后续重建复核得到相同的汇总指标。第二期更新了语料与金标，切片配置之间的差值使用第二期重新运行的 300 字符基线计算。[一期基线重建记录](outputs/PHASE1_BASELINE_REPORT.md)

## 第二期开发集切片实验

在仓库根目录运行开发集对比。脚本依次建立 200、300、400 三组独立索引，固定 overlap 为 50、K 为 4，并固定语料、题集、指标实现和 BGE 模型。300 字符组作为同批基线。

```powershell
python scripts/4_chunk_experiments.py --split development
```

产物写入 `outputs/phase2/chunk-size/<suite_id>/`。各组 `report.json` 保留原始 Top 4，`comparison.json` 记录相对 300 字符的逐题差值，`retrieval_diagnostics.json` 补充指定失败案例在各索引中的全量排名。按重新取得的全量排序定位证据时，先检查其 Top 4 前缀是否与主评估一致。

上下文字符数和 token 数都使用按原始排名拼接的检索片段。token 数由固定的 BGE tokenizer 统计，不含特殊 token、问题或 Prompt 模板。候选依次按开发集证据 Recall@4 降序、证据 MRR@4 降序、平均上下文 token 数升序选择。

| Chunk size | 片段数 | 证据 Recall@4 | 证据 MRR@4 | 证据 Hit Rate@4 | 平均上下文 BGE tokens |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 200 | 54 | 0.7604 | 0.7326 | 0.8333 | 423.08 |
| 300 | 34 | 0.9201 | 0.7708 | 1.0000 | 604.00 |
| 400 | 28 | 0.8854 | 0.7535 | 0.9167 | 725.44 |

本次三组的文档 Recall@4 均为 1.0000，证据覆盖仍有差异。按预定规则，300 字符是当时选出的候选。表中分数对应第二期的 24 道可答题及当时的语料和标注版本。[第二期实验报告](outputs/PHASE2_EXPERIMENT_REPORT.md)

## 金标与指标

[开发集](data/eval/golden_qa.jsonl) 保留 q01–q25，其中 24 道可答题、1 道语料外题，共 41 个必要证据单元。第三期 A 的人工决定、批量技术审查和修改前后内容见[变更记录](data/eval/phase3a_review_changes.json)。[第二期复核记录](data/eval/evidence_review.json) 对应历史实验快照。

- `relevant_docs` 使用 Markdown 文件名。
- `relevant_evidence` 中的每个单元包含稳定的 `id` 和至少一条 `alternatives`。每条备选证据含 `doc_id` 和原文 `quote`。经空白归一化后，指定文档的任一返回片段完整包含一段备选引文，即记该证据单元命中。重复片段不会重复计入已覆盖单元。跨片段的引文不拼接匹配。
- `reference_answer` 写入评估所需的核心答案。`supplementary_answer` 保留背景和解释，供审阅者查阅。q01、q02 有明确的逐题人工决定，其余可答题保留 `pending_review`。语料外题标为 `not_applicable`，检索指标记为 `null` 并单独计数。

| 指标 | 文档级 | 证据级 |
| --- | --- | --- |
| Recall@K | 命中的相关文件数 ÷ 金标相关文件数 | 命中的必要证据单元数 ÷ 金标必要证据单元数 |
| Hit Rate@K | Top K 片段来自至少一个金标文件的题目占比 | Top K 片段覆盖至少一个必要证据单元的题目占比 |
| MRR@K | 在原始 Top K 片段列表中，首个来自金标文件的片段的倒数排名取均值 | 在原始 Top K 片段列表中，首个命中证据的片段的倒数排名取均值 |

两层指标都从同一份 Top K 片段出发，未命中计 0。同源片段仍占各自的排名位置。报告还给出文档 Precision，其分母为返回片段对应的唯一文件数。汇总在有相应标注且检索成功的可答题上按题取均值。各阶段错误单独计数，排除在受影响指标的分母之外。运行中出现逐题错误时，CLI 写出报告后以非零退出。

文档命中表示找到了相应来源。证据命中进一步检查当前上下文是否包含标注引文，依赖引文长度与切片边界，也可能漏掉给出同等信息的未标注片段。

## 最终检索验证

项目负责人确认了留出集的 10 道题、11 个证据单元和 2 道语料外判定。正式评估复用同一版本的八篇语料和固定的 `300/50/4` 配置，依次重跑开发集和执行一次正式留出集检索。两次运行各自建立 Chroma 索引。保存了[获批草稿](data/eval/holdout_draft.jsonl)、[人工批准记录](data/eval/holdout_approval.json)、[冻结题集](data/eval/holdout_frozen.jsonl)和[冻结清单](data/eval/holdout_frozen.lock.json)。

| 题集 | 可答 / 总题数 | 证据 Recall@4 | 证据 MRR@4 | 证据 Hit@4 | 文档 Recall@4 | 平均上下文 BGE tokens |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 修订后开发集 | 24 / 25 | 0.8854 | 0.7188 | 0.9167 | 0.9583 | 605.64 |
| 冻结留出集 | 8 / 10 | 0.5625 | 0.4479 | 0.6250 | 0.8125 | 654.00 |

检索指标仅汇总可答题。上下文长度对所有成功检索的题取平均，包含语料外题的返回片段。留出集 h02 命中了请求体文档，Top-4 中缺少目标签名。h05 只召回 JWT 算法证据，缺少过期声明。h06 的部署文档未进入 Top-4，h08 的两项证据均未覆盖。留出集样本量有限，结果仅描述这批 FastAPI 题的检索表现。语料外题仅保留检索诊断，生成质量和拒答准确率未验证。[最终实验报告及逐题记录](outputs/FINAL_PROJECT_REPORT.md)

已缓存固定版本 BGE 时，在仓库根目录执行以下命令。正式入口校验题集、人工批准记录、语料、指标、执行代码、运行环境和检索配置的指纹。运行环境须与锁文件一致。不同运行环境可先使用上面的普通检索入口核对项目行为。

```powershell
$env:HF_HUB_OFFLINE = '1'
$env:TRANSFORMERS_OFFLINE = '1'
$env:EMBED_LOCAL_FILES_ONLY = 'true'
$env:EMBED_DEVICE = 'cpu'
$env:EMBED_MODEL = 'BAAI/bge-small-zh-v1.5'
$env:EMBED_REVISION = '7999e1d3359715c523056ef9478215996d62a620'
$env:DEEPSEEK_API_KEY = ''
.\.venv\Scripts\python.exe scripts/3_eval.py --split development --final --mode retrieval --name phase3-development
.\.venv\Scripts\python.exe scripts/3_eval.py --split holdout --mode retrieval --name phase3-holdout
```

逐题 JSON 和 Markdown 摘要分别写入 `outputs/phase3/development/<run_id>/` 和 `outputs/phase3/holdout/<run_id>/`。每条记录保留原始 Top-4 的排名、来源、文本、证据匹配情况及上下文长度。

## 可选生成与评审

生成和 LLM 评审会请求模型 API。需要运行时，从仓库根目录复制配置示例，在本地 `.env` 填入 `DEEPSEEK_API_KEY`。

```powershell
Copy-Item .env.example .env
```

确认配置及费用后手动运行生成评估。默认生成评估调用自建 LLM-as-Judge，对准确性、忠实度和完整性各给 1–5 分。添加 `--no-judge` 仍会生成答案，只跳过评审调用。生成评估另统计语料外题是否按提示词指定短语拒答。

```powershell
python scripts/3_eval.py --mode generation
python scripts/3_eval.py --mode generation --no-judge
```

默认模型为 `deepseek-flash`，配置项 `LLM_THINKING` 默认为 `disabled`。模型服务端可能更新别名的实际版本。查配置与调用方式可参考 [DeepSeek 模型说明](https://api-docs.deepseek.com/en/) 和 [Thinking 模式](https://api-docs.deepseek.com/guides/thinking_mode/)。

首次使用交互式问答时先构建演示索引，再选择终端或 Streamlit 入口。已有索引可直接查询。另建演示索引时，可设置 `CHROMA_DIR` 指向空目录，并让终端问答与 Streamlit 使用同一设置。

```powershell
python scripts/1_ingest.py
python scripts/2_query.py
python -m streamlit run app.py
```

## 代码与测试

| 路径 | 职责 |
| --- | --- |
| `data/docs/`、`data/eval/` | 8 篇 Markdown 语料与评估题集 |
| `src/ingest.py`、`src/retriever.py` | 文档读取、切片、Embedding、索引和检索 |
| `src/rag.py`、`src/llm.py` | Prompt 构建与可选生成 |
| `src/eval/`、`scripts/3_eval.py`、`scripts/4_chunk_experiments.py` | 指标、单次评估、开发集切片实验与可选评审 |
| `app.py`、`scripts/1_ingest.py`、`scripts/2_query.py` | Streamlit 演示、演示入库与终端问答 |
| `tests/` | 评估相关测试 |

```powershell
python -m pytest -q
```

## 许可证

MIT
