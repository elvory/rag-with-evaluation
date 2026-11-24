# Phase 3A 证据人工复核清单

> 本清单保留批量修订前的题目和引文。第三期 A 的最终题集、已应用修订和人工决定以[变更记录](../data/eval/phase3a_review_changes.json)为准。

本清单供人工逐项核对。开发集有 24 道可答题、41 个证据单元，留出集草稿有 8 道可答题、12 个单元。另有 3 道语料外题单独审查。已记录 q01、q02 的人工审核决定，其余人工确认栏待填写。留出集仍是草稿。

**审查依据**　[审查输入与版本](#审查输入与版本)记录了 2026 年 11 月 23 日的 Phase 2 快照。证据来自本地 Markdown 原文，外部官方链接仅供核实技术事实。充分性判断和修改建议均供人工裁决。本清单记录人工决定，所引用的题面、参考答案和证据来自该快照。

## 审查输入与版本

- Git 快照 `851124ec5ef3f5c7c68917bb5676fa11b064d151`。
- Phase 2 报告记录的源码清单 SHA-256 `3ce37bd06a16bd0c35e5055fff9e467c3e377b682dbe8f22617c9b1620b90d12`。逐文件复核与本快照一致。
- Phase 2 报告记录的语料清单 SHA-256 `e59f6061c8c72f1259bbe455460dcdd78f6227dcb9877c13026193f62486cc46`。下表列出单篇原始文件指纹。

| 输入 | SHA-256（原始文件字节） |
| --- | --- |
| [data/eval/golden_qa.jsonl](../data/eval/golden_qa.jsonl) | `4526811b750523932c0b9850375a71f4262ad216926fc26d537e5810a65df962` |
| [data/eval/holdout_draft.jsonl](../data/eval/holdout_draft.jsonl) | `0b3f842218bc374a147faae8098e6508becb1e857b7bdb74cf1f52e1bf43e588` |
| [data/eval/evidence_review.json](../data/eval/evidence_review.json) | `17b57bca4a6be424b57a26ee0c994317e3c587fbc5704d9c5d14707b8cc47318` |
| [src/eval/metrics.py](../src/eval/metrics.py) | `b5bb6ef2802dd070c9ef6893377f058faed78fb978905c7d4ffdd463e5f7d5c3` |
| [data/docs/01-path-params.md](../data/docs/01-path-params.md) | `50aa0140867f90b2dffc10203e3f1b47470c9feb161abebc969a46c2664bbb27` |
| [data/docs/02-query-params.md](../data/docs/02-query-params.md) | `b4987c8a92f8c5671624e58bd9e55e5e25636e499083ff6caea1e77b2f3a33eb` |
| [data/docs/03-request-body.md](../data/docs/03-request-body.md) | `a971c8230f0f43c8253c73e983ce6baf30d57ca83892d7274116dceb1ca1f4c3` |
| [data/docs/04-dependencies.md](../data/docs/04-dependencies.md) | `7e38e130c52cc0673bc6abed479ea415378e23839f4ae07bc09cd83c78137d13` |
| [data/docs/05-async-await.md](../data/docs/05-async-await.md) | `ac65824480d61979fc0dc869df7dad39514d32421058d0c01c2d65a4a184da6f` |
| [data/docs/06-middleware.md](../data/docs/06-middleware.md) | `24533f906c0f2c36e8f2a56b6f15d21a9848920390cce7d7ad087403f75a7f75` |
| [data/docs/07-security-oauth2.md](../data/docs/07-security-oauth2.md) | `7e3cee5161449835391c31c91d4ebaa38507c7249aff4126711d3164e6aab1a1` |
| [data/docs/08-deployment.md](../data/docs/08-deployment.md) | `b3d9e3a2e2e8965999a12089d9f75ba0ef847d414e0681e3234ce1021e1c08d6` |

## 填写说明

先核对题意和完整参考答案，再逐项读同源引文。每个单元选 **保留**、**修改** 或 **暂缓**；修改时记录要支持的命题、同源文件和完整引文。如涉及拆分或合并，列出全部新单元、参考答案的联动修改和旧 ID 的去向。

单元之间是各自独立计数的必要证据。一个单元内的备选是「或」关系，每条备选都要单独支撑同一命题。当前匹配要求一段同源切片完整包含归一化空白后的引文，不能把多个切片拼成一条引文。

每项的 **当前引文** 按原样列出题集里已登记的全部可用备选。**等义替代或修订提案** 是待人审的想法，尚未登记或评测。即使代码示例或解释在语义上正确，也需先确认同源原文确实存在并完整支持该命题，才可考虑新增为匹配项。

逐项结论不能代替整题确认。批次结尾另有题级记录栏，用于核对题意、参考答案和证据总量。保留或修改要由审阅人显式填写；预留的空格和模板示例都不代表审核通过。本轮只制作清单，没有运行检索或模型，也没有冻结留出集。

| 批次 | 范围 | 单元数 |
| --- | --- | ---: |
| [D1](#d1) | 开发集 q01–q05 | 10 |
| [D2](#d2) | 开发集 q06–q11 | 8 |
| [D3](#d3) | 开发集 q12–q15 | 7 |
| [D4](#d4) | 开发集 q16–q19 | 7 |
| [D5](#d5) | 开发集 q20–q23、q25 | 9 |
| [H1](#h1) | 留出集草稿 h01–h05 | 7 |
| [H2](#h2) | 留出集草稿 h06–h08 | 5 |
| | 开发集合计 | 41 |
| | 留出集草稿合计 | 12 |

## 两个需要先决定证据边界的题

### q08 请求体模型的多项行为

目前 q08.e1 是模型声明，q08.e2 是连续五条列表，涵盖 JSON 解析、类型转换、数据校验及报错、注入模型实例、生成 JSON Schema。模型实例注入属于列表额外内容，参考答案未把它单列。本地清楚提到 JSON Schema 和自动文档，JSON Schema 纳入 OpenAPI 的明确表述可查官方资料。

| 选择 | 人工确认内容 | 计分边界 |
| --- | --- | --- |
| 保留 | 确认五行连续证据的整段要求，认可本地「JSON Schema 用于自动文档」足以支撑答案的 OpenAPI 说法，或者只换等义完整引文。 | 2 个单元，各占题内 Recall 的 1/2，列表部分覆盖不计该项。 |
| 拆分 | 保留模型声明，将计算拆成 JSON 解析、类型转换、数据校验并报告错误、JSON Schema/自动文档四项。若保留 OpenAPI 字样，需确认本地语料是否要补明确关系；模型实例注入默认作为示例。 | 共 5 个单元，各占 1/5。四项行为合计 4/5，而当前整组只占 1/2，可单独反映部分覆盖。 |
| 收窄 | 同步改题或答案，确认只考模型声明和请求数据解析校验，自动文档作为可选说明；改用直接承载所选命题的连续原文。 | 可继续用 2 个单元，各占 1/2，但所测结论比原来少。 |

**人工选择**　___　**引用或备注**　___　**审阅人／日期**　___

技术对照。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/body/#results) [2. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/body/#automatic-docs)

### q25 应用级鉴权与 HTTP 中间件

目前 q25.e1 已把应用级鉴权限定在该 FastAPI 实例的路径操作。q25.e2 把耗时、日志与 CORS 连成一个引文，但当前答案只点名耗时和日志。参考答案中『按请求执行』的范围可从中间件开头说明核对，它没有纳入现有 q25.e2 的引文。

| 选择 | 人工确认内容 | 计分边界 |
| --- | --- | --- |
| 保留 | 将两行组合当成横切用途的证据，并确认答案是否同时要求 CORS；如要求，应在标准答案明示。 | 2 个单元，各占 1/2；只检到日志行不算命中用途项。 |
| 拆分 | 只有在人工确认 CORS 和耗时/日志均为必考后，才分别设两项并同步改答案。若想明确评估『按请求执行』，也可另立该命题并用中间件开头的规则作证。 | 单拆耗时/日志和 CORS 时共有 3 项，各占 1/3，中间件合计 2/3；另评请求阶段还需再算权重。 |
| 收窄 | 保留应用级配置，q25.e2 仅用日志及耗时一行。CORS 当举例背景；如继续要求『按请求执行』必须有匹配证据，或将该细节留作非必评分说明。 | 2 个单元，各占 1/2，改变命中条件但不改计分权重。 |

**人工选择**　___　**引用或备注**　___　**审阅人／日期**　___

技术对照。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/dependencies/global-dependencies/) [2. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/dependencies/#what-is-dependency-injection) [3. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/middleware/)

两题的变化都可能影响证据命中位置和部分覆盖。此处不改变 Phase 2 记录，也没有计算拟议口径下的分数。如人审最终选择修改，应保留前后版本并让后续比较使用同一套题目、语料和标注。

## 53 个证据单元

## D1

**开发集 q01–q05 · 10 项**

<!-- evidence-unit:q01.e1 -->
### q01.e1

**题目**　FastAPI 中如何声明一个路径参数？

**当前参考答案**　在路径中用大括号包裹参数名，例如 /items/{item_id}，并在函数签名中以同名参数接收，配合类型注解 FastAPI 会自动做类型转换和校验。

**预期命题**　使用花括号声明路径占位符，并以同名函数参数接收

**当前引文 1**　[data/docs/01-path-params.md](../data/docs/01-path-params.md#L3) 第 3 行

```text
在路由路径字符串中用 `{参数名}` 声明路径参数，并在函数签名中声明同名参数：
```

**当前引文 2**　[data/docs/01-path-params.md](../data/docs/01-path-params.md#L10-L11) 第 10–11 行

```text
@app.get("/items/{item_id}")
async def read_item(item_id: int):
```

**初步判断**　直接支持路由占位符和同名参数两部分。

**歧义与范围**　文字规则和最小代码示例都足以证明声明方式。两者都未单独证明完整校验行为，类型转换仅是解答补充。

**等义替代或修订提案**　保留两个同等解释。若将类型转换和校验升为必评，另建单元，使用类型校验段落，不能用它替代声明语法。

**官方参考**　核对记录 2026-11-23。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/path-params/#path-parameters-with-types)

**人工确认**　通过，保留 `q01.e1` 的两条备选。两条备选引文均能支持路径参数声明及同名参数绑定的核心结论。审阅人：项目负责人。日期：2026-11-24。

<!-- evidence-unit:q02.e1 -->
### q02.e1

**题目**　如果路径参数类型不匹配会怎么样？

**当前参考答案**　默认情况下，路径参数无法转换为声明的类型时，FastAPI 会返回 HTTP 422。在响应 JSON 的 detail 中能看到错误位置和类型。

**预期命题**　路径类型无法转换时默认返回 HTTP 422 与含位置和类型的 JSON 校验详情

**当前引文 1**　[data/docs/01-path-params.md](../data/docs/01-path-params.md#L19) 第 19 行

```text
路径参数无法转换为所声明的类型时会返回 HTTP 422，JSON 的 `detail` 中包含错误位置和类型。
```

**初步判断**　直接支持类型转换失败、422 与错误详情。默认限定可在紧邻上文确认。

**歧义与范围**　旧引文把示例路径和参数名绑在一起，泛化规则和无关前缀不能区分。

**等义替代或修订提案**　若要求引文内部体现默认语境，向前纳入「默认情况下，」。仅包含 `HTTP 422` 的片段不足。

**官方参考**　核对记录 2026-11-23。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/path-params/#data-validation) [2. github.com](https://github.com/fastapi/fastapi/blob/0.115.14/fastapi/exception_handlers.py#L17-L23)

**人工确认**　项目负责人选择 A，通过引文修订。引文纳入原文紧邻的「默认情况下，」。题目与参考答案沿用现有版本。

**人工批准的修订引文（已应用到开发集）**

```text
默认情况下，路径参数无法转换为所声明的类型时会返回 HTTP 422，JSON 的 `detail` 中包含错误位置和类型。
```

<!-- evidence-unit:q03.e1 -->
### q03.e1

**题目**　/users/me 和 /users/{user_id} 的顺序有讲究吗？

**当前参考答案**　有。固定路径必须放在带参数路径之前，否则 /users/me 会被匹配到 user_id="me" 的动态路由上。

**预期命题**　具体路由先于会匹配它的参数路由，否则路径文字会被当作参数

**当前引文 1**　[data/docs/01-path-params.md](../data/docs/01-path-params.md#L35) 第 35 行

```text
创建路径操作时，固定路径必须放在带参数路径之前。例如 `/users/me` 必须声明在 `/users/{user_id}` 之前，否则 `/users/me` 会被匹配到 `user_id="me"` 上。
```

**初步判断**　直接支持重叠匹配时的顺序和错误分流结果。

**歧义与范围**　单段说明覆盖完整条件；不把该规则扩展至互不重叠的路由。

**等义替代或修订提案**　可接受也能证明先匹配具体路径的同版本语料说明。仅列出两条 URL 不成立。

**官方参考**　核对记录 2026-11-23。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/path-params/#order-matters)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

<!-- evidence-unit:q04.e1 -->
### q04.e1

**题目**　如何限制路径参数只能取某几个固定值？

**当前参考答案**　使用继承自 str 的 Enum 类作为类型注解，FastAPI 会拒绝枚举外的值。

**预期命题**　声明具有字符串值的枚举类型

**当前引文 1**　[data/docs/01-path-params.md](../data/docs/01-path-params.md#L44) 第 44 行

```text
class ModelName(str, Enum):
```

**初步判断**　代码声明足以判断字符串枚举类型；允许成员要结合下面的枚举体。

**歧义与范围**　目前用代码声明作为证据，没有把使用枚举的注解误当作枚举定义的等价引文。

**等义替代或修订提案**　如果成员声明也必须由该单元证明，可扩展到 `class` 和一个实际成员值。枚举注解不能替代定义。

**官方参考**　核对记录 2026-11-23。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/path-params/#predefined-values) [2. github.com](https://github.com/fastapi/fastapi/blob/0.115.14/docs/en/docs/tutorial/path-params.md#L121-L145)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

<!-- evidence-unit:q04.e2 -->
### q04.e2

**题目**　如何限制路径参数只能取某几个固定值？

**当前参考答案**　使用继承自 str 的 Enum 类作为类型注解，FastAPI 会拒绝枚举外的值。

**预期命题**　使用枚举作为路径参数注解，使路径输入受其值约束

**当前引文 1**　[data/docs/01-path-params.md](../data/docs/01-path-params.md#L49-L50) 第 49–50 行

```text
@app.get("/models/{model_name}")
async def get_model(model_name: ModelName):
```

**初步判断**　路由和签名联合证明枚举类型应用在路径参数上。

**歧义与范围**　跨两行代码明确将该类型用在路径参数上。单独提及 Enum 或拒答异常都不能代替注解。

**等义替代或修订提案**　可接受等价的同源路径模板加枚举注解。只出现类型名不能替代。

**官方参考**　核对记录 2026-11-23。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/path-params/#predefined-values) [2. github.com](https://github.com/fastapi/fastapi/blob/0.115.14/docs/en/docs/tutorial/path-params.md#L121-L145)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

<!-- evidence-unit:q04.e3 -->
### q04.e3

**题目**　如何限制路径参数只能取某几个固定值？

**当前参考答案**　使用继承自 str 的 Enum 类作为类型注解，FastAPI 会拒绝枚举外的值。

**预期命题**　枚举之外的值会被拒绝

**当前引文 1**　[data/docs/01-path-params.md](../data/docs/01-path-params.md#L54) 第 54 行

```text
不在枚举中的值会被拒绝。
```

**初步判断**　直接证明枚举校验会拒绝枚举外值。

**歧义与范围**　原证据只覆盖声明和用法。允许值限制是题目明确要求，需独立证据。

**等义替代或修订提案**　保留为结果单元。枚举类型定义或签名只证明方法，无法替代明确的拒绝行为。

**官方参考**　核对记录 2026-11-23。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/path-params/#predefined-values) [2. github.com](https://github.com/fastapi/fastapi/blob/0.115.14/docs/en/docs/tutorial/path-params.md#L121-L145)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

<!-- evidence-unit:q05.e1 -->
### q05.e1

**题目**　查询参数和路径参数有什么区别？

**当前参考答案**　路径参数是 URL 路径模板中的必需部分。查询参数来自问号后的键值对，可设默认值或设为可选。未显式指定参数来源时，不在路径里的普通标量参数通常是查询参数。

**预期命题**　路径参数位于 URL 路径模板，由同名参数接收

**当前引文 1**　[data/docs/01-path-params.md](../data/docs/01-path-params.md#L3) 第 3 行

```text
在路由路径字符串中用 `{参数名}` 声明路径参数，并在函数签名中声明同名参数：
```

**当前引文 2**　[data/docs/01-path-params.md](../data/docs/01-path-params.md#L10-L11) 第 10–11 行

```text
@app.get("/items/{item_id}")
async def read_item(item_id: int):
```

**初步判断**　两条备选均支持路径模板及参数名绑定。必填由 e4 单列。

**歧义与范围**　原有文字规则和示例均支持位置及匹配规则。必填条件已补入原文，是否独立计分保留给人工。

**等义替代或修订提案**　两条当前备选可保留。若要评估普通标量的缺省推断，应另立单元并注明无显式来源的前提。

**官方参考**　核对记录 2026-11-23。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/path-params-numeric-validations/#declare-metadata) [2. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/query-params/) [3. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/body/#request-body-path-query-parameters)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

<!-- evidence-unit:q05.e2 -->
### q05.e2

**题目**　查询参数和路径参数有什么区别？

**当前参考答案**　路径参数是 URL 路径模板中的必需部分。查询参数来自问号后的键值对，可设默认值或设为可选。未显式指定参数来源时，不在路径里的普通标量参数通常是查询参数。

**预期命题**　查询字符串来自问号后的键值对

**当前引文 1**　[data/docs/02-query-params.md](../data/docs/02-query-params.md#L15) 第 15 行

```text
查询字符串是 URL 中 `?` 之后的键值对集合，用 `&` 分隔。例如：
```

**初步判断**　直接说明问号后的查询键值对。

**歧义与范围**　明确 URL 构成；不将参数来源自动推断和 URL 语法视为等价。

**等义替代或修订提案**　若改用 URL 实例，应能从文字或代码区分路径与查询，不能仅以出现问号作为等义证据。

**官方参考**　核对记录 2026-11-23。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/path-params-numeric-validations/#declare-metadata) [2. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/query-params/) [3. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/body/#request-body-path-query-parameters)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

<!-- evidence-unit:q05.e3 -->
### q05.e3

**题目**　查询参数和路径参数有什么区别？

**当前参考答案**　路径参数是 URL 路径模板中的必需部分。查询参数来自问号后的键值对，可设默认值或设为可选。未显式指定参数来源时，不在路径里的普通标量参数通常是查询参数。

**预期命题**　查询参数可选，也可声明默认值

**当前引文 1**　[data/docs/02-query-params.md](../data/docs/02-query-params.md#L25) 第 25 行

```text
由于查询参数不是路径中的固定部分，它们可以是可选的，也可以有默认值。上面例子中 `skip` 默认 0、`limit` 默认 10。
```

**初步判断**　规则句支持可选和默认值。尾部示例是辅助信息。

**歧义与范围**　现有两句引文含一般规则和一组默认值示例。第二句不是必要概念，保留原边界供人工确认。

**等义替代或修订提案**　可审核是否仅保留规则句以减轻例子导致的边界限制。只说默认值或缺省可选其一的片段不能替代两项并列结论。

**官方参考**　核对记录 2026-11-23。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/path-params-numeric-validations/#declare-metadata) [2. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/query-params/) [3. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/body/#request-body-path-query-parameters)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

<!-- evidence-unit:q05.e4 -->
### q05.e4

**题目**　查询参数和路径参数有什么区别？

**当前参考答案**　路径参数是 URL 路径模板中的必需部分。查询参数来自问号后的键值对，可设默认值或设为可选。未显式指定参数来源时，不在路径里的普通标量参数通常是查询参数。

**预期命题**　路径参数是 URL 路径中的必需部分，缺少则不能匹配该路由

**当前引文 1**　[data/docs/01-path-params.md](../data/docs/01-path-params.md#L15) 第 15 行

```text
路径参数必须出现在 URL 路径中，缺失时该路由不匹配。
```

**初步判断**　直接支持路径部分必填、缺失时路由不匹配。

**歧义与范围**　初始参考答案已包含必填，但旧的声明示例只隐含路径匹配条件，补显式规则。

**等义替代或修订提案**　可选把 e1 与 e4 合并为复合要求。合并后其余单元从每项 1/4 改为 1/3，同一引文须支持位置和必填。

**官方参考**　核对记录 2026-11-23。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/path-params-numeric-validations/#declare-metadata) [2. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/query-params/) [3. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/body/#request-body-path-query-parameters)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

**D1 题级确认**　核对每道题完整参考答案，并检查所有必要命题是否被当前单元覆盖。

| 题号 | 题面及答案决定 | 全部必要证据覆盖／待补 | 审阅人／日期 |
| --- | --- | --- | --- |
| q01 | 通过。类型转换与校验作为补充说明，建议在标准答案中明确区分核心答案与补充说明。 | 两条备选支持声明与同名参数绑定。类型转换与校验不纳入必评证据。 | 项目负责人／2026-11-24 |
| q02 | 选择 A，保留题面和参考答案。 | 批准在现有引文前纳入同一行的「默认情况下，」，覆盖默认校验响应的适用条件。 | 项目负责人／D1 会话确认 |
| q03 | ___ | ___ | ___ |
| q04 | ___ | ___ | ___ |
| q05 | ___ | ___ | ___ |

## D2

**开发集 q06–q11 · 8 项**

<!-- evidence-unit:q06.e1 -->
### q06.e1

**题目**　怎么让一个查询参数变成可选的？

**当前参考答案**　把查询参数的默认值设为 None。例如 q: str | None = None。决定是否可省略的是默认值。

**预期命题**　用默认值 None 使普通查询参数可省略

**当前引文 1**　[data/docs/02-query-params.md](../data/docs/02-query-params.md#L29) 第 29 行

```text
将默认值设为 `None`，可以声明可选查询参数：
```

**当前引文 2**　[data/docs/02-query-params.md](../data/docs/02-query-params.md#L35) 第 35 行

```text
async def read_item(item_id: str, q: Union[str, None] = None):
```

**初步判断**　文字和 `= None` 的函数示例都支持可省略。

**歧义与范围**　一个是规则，另一个是明确的可省略参数签名。不会只因为出现 Union 就判为命中。

**等义替代或修订提案**　保留两条。仅写 `str | None` 或 `Union[str, None]` 无法证明可省略，必须有默认值或明确规则。

**官方参考**　核对记录 2026-11-23。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/query-params/#optional-parameters)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

<!-- evidence-unit:q07.e1 -->
### q07.e1

**题目**　查询参数 short=1 会被解析成什么？

**当前参考答案**　如果声明类型为 bool，FastAPI 会自动把 1/true/on/yes 等转换为 Python 的 True。

**预期命题**　对 bool 查询参数，short=1 是真值

**当前引文 1**　[data/docs/02-query-params.md](../data/docs/02-query-params.md#L49) 第 49 行

```text
`short` 可以接收 `1`、`true`、`on`、`yes` 等多种表示真值的写法，FastAPI 会自动转换为 Python 的 `bool`。
```

**初步判断**　明确同类型真值写法，并在局部例子中和布尔值关联。

**歧义与范围**　原文 True 的含义由‘表示真值’明确表达，代码中的 false 默认值不构成等价证据。

**等义替代或修订提案**　若要求 Python `True` 显式出现，可提议补一条语料说明后再标注。`short: bool = False` 不是同等证据。

**官方参考**　核对记录 2026-11-23。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/query-params/#query-parameter-type-conversion)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

<!-- evidence-unit:q08.e1 -->
### q08.e1

**题目**　Pydantic 模型在 FastAPI 中有什么作用？

**当前参考答案**　用于声明请求体的结构和类型，FastAPI 会基于它自动完成 JSON 解析、类型转换、数据校验、错误响应生成、以及 OpenAPI/JSON Schema 文档。

**预期命题**　Pydantic 模型可用于声明请求体

**当前引文 1**　[data/docs/03-request-body.md](../data/docs/03-request-body.md#L3) 第 3 行

```text
当客户端（例如浏览器）需要将数据发送给 API 时，会将数据放在"请求体"中。使用 Pydantic 模型声明请求体：
```

**初步判断**　直接支持用 Pydantic 模型声明请求体。

**歧义与范围**　现有原文区分用途及客户数据来源。

**等义替代或修订提案**　保留独立单元。若接受代码备选，需要同时看到模型定义或来源，以及该模型如何用在路由参数上。

**官方参考**　核对记录 2026-11-23。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/body/#results) [2. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/body/#automatic-docs)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

<!-- evidence-unit:q08.e2 -->
### q08.e2

**题目**　Pydantic 模型在 FastAPI 中有什么作用？

**当前参考答案**　用于声明请求体的结构和类型，FastAPI 会基于它自动完成 JSON 解析、类型转换、数据校验、错误响应生成、以及 OpenAPI/JSON Schema 文档。

**预期命题**　FastAPI 解析 JSON、转换和校验类型、生成错误并公开 JSON Schema

**当前引文 1**　[data/docs/03-request-body.md](../data/docs/03-request-body.md#L26-L30) 第 26–30 行

```text
1. 把请求体读取为 JSON。
2. 转换为对应类型（如果必要）。
3. 校验数据，如果不合法则返回清晰的错误，指出错误所在位置。
4. 在函数中以 `item` 参数提供 Pydantic 模型实例。
5. 生成 JSON Schema 定义，用于自动文档（Swagger UI、ReDoc）。
```

**初步判断**　连续列表共同支持读取、转换、验证和自动文档。列表夹带实例注入，且局部只写 JSON Schema 与自动文档。

**歧义与范围**　多项行为集中在一条列表，引文过长或切片边界可能导致漏标，但拆分会改变权重，保持原口径待人工复核。

**等义替代或修订提案**　在本清单专项中选保留、拆分或收窄。不能把任何一条列表行单独登记为整个单元的等义备选。

**官方参考**　核对记录 2026-11-23（Asia/Shanghai）。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/body/#results) [2. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/body/#automatic-docs)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

<!-- evidence-unit:q09.e1 -->
### q09.e1

**题目**　未显式声明参数来源时，FastAPI 怎么区分参数来自路径、查询还是请求体？

**当前参考答案**　参数名出现在路径模板中时取自路径。没有显式指定来源时，Pydantic 模型参数默认取自请求体，其余普通标量参数取自查询字符串。

**预期命题**　默认参数来源的推断规则，包含路径、查询、请求体三种情况

**当前引文 1**　[data/docs/03-request-body.md](../data/docs/03-request-body.md#L58) 第 58 行

```text
未显式指定来源时，路径模板中的同名参数来自路径，Pydantic 模型参数来自请求体，其他标量参数来自查询字符串。
```

**初步判断**　同一文字段明确区分路径、模型请求体和其余标量查询三个默认来源。

**歧义与范围**　旧签名需要通过例子推断通用规则，也没有显式排除 Query/Body 覆盖。新引文直接说明同一组缺省规则。

**等义替代或修订提案**　若用示例替代，证据应覆盖三个来源并说明缺省前提。单个签名或 Query 例外不足。

**官方参考**　核对记录 2026-11-23。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/body/#request-body-path-query-parameters) [2. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/query-param-models/) [3. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/body-multiple-params/#singular-values-in-body)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

<!-- evidence-unit:q10.e1 -->
### q10.e1

**题目**　依赖注入用什么装饰器或函数实现？

**当前参考答案**　通过 fastapi.Depends，把依赖函数作为参数传给路径操作函数的参数默认值，例如 commons: dict = Depends(common_parameters)。

**预期命题**　使用 Depends 将可调用依赖声明在 FastAPI 路径操作上

**当前引文 1**　[data/docs/04-dependencies.md](../data/docs/04-dependencies.md#L20) 第 20 行

```text
commons: dict = Depends(common_parameters)
```

**初步判断**　代码具体展示把可调用对象作为 `Depends` 的参数。

**歧义与范围**　该引文是有效的传统声明。仅出现 Depends 名字不足以证明用法。

**等义替代或修订提案**　在文档中定位能表达同样调用关系的示例或规则。仅 `Depends` 类名不成立。

**官方参考**　核对记录 2026-11-23。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/dependencies/#declare-the-dependency-in-the-dependant)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

<!-- evidence-unit:q11.e1 -->
### q11.e1

**题目**　类可以作为依赖项吗？

**当前参考答案**　可以。类是可调用对象，FastAPI 按路径操作函数的参数规则解析构造参数，并将构造出的实例作为依赖结果。

**预期命题**　FastAPI 的依赖可以是类，因为类可调用

**当前引文 1**　[data/docs/04-dependencies.md](../data/docs/04-dependencies.md#L38) 第 38 行

```text
可调用对象不限于函数，类同样可以做依赖：
```

**初步判断**　直接说明类因可调用而能作为依赖。

**歧义与范围**　文字说明充分。无需把函数依赖的实例当作备选。

**等义替代或修订提案**　可接受同样解释可调用类的规则；单独构造函数签名不足。

**官方参考**　核对记录 2026-11-23。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/dependencies/classes-as-dependencies/#classes-as-dependencies)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

<!-- evidence-unit:q11.e2 -->
### q11.e2

**题目**　类可以作为依赖项吗？

**当前参考答案**　可以。类是可调用对象，FastAPI 按路径操作函数的参数规则解析构造参数，并将构造出的实例作为依赖结果。

**预期命题**　FastAPI 解析类的构造参数，并把实例作为依赖结果

**当前引文 1**　[data/docs/04-dependencies.md](../data/docs/04-dependencies.md#L52) 第 52 行

```text
FastAPI 按路径操作函数的参数解析规则处理类的构造参数，并把构造出的实例作为依赖结果。
```

**初步判断**　直接说明 FastAPI 解析构造参数并注入类实例。

**歧义与范围**　旧引文只有 Python 构造函数签名，没有任何框架处理动作；替换为可独立支撑结论的文字证据。

**等义替代或修订提案**　如要使用代码替代，应同时能看出类的参数与依赖声明，以及实例作为结果。单独 `__init__` 不够。

**官方参考**　核对记录 2026-11-23。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/dependencies/classes-as-dependencies/#classes-as-dependencies)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

**D2 题级确认**　核对每道题完整参考答案，并检查所有必要命题是否被当前单元覆盖。

| 题号 | 题面及答案决定 | 全部必要证据覆盖／待补 | 审阅人／日期 |
| --- | --- | --- | --- |
| q06 | ___ | ___ | ___ |
| q07 | ___ | ___ | ___ |
| q08 | ___ | ___ | ___ |
| q09 | ___ | ___ | ___ |
| q10 | ___ | ___ | ___ |
| q11 | ___ | ___ | ___ |

## D3

**开发集 q12–q15 · 7 项**

<!-- evidence-unit:q12.e1 -->
### q12.e1

**题目**　同一个请求里同一个依赖会被重复调用吗？

**当前参考答案**　默认不会。FastAPI 在同一次请求中会对相同依赖做缓存，只调用一次。

**预期命题**　同一请求中的重复依赖默认可复用缓存

**当前引文 1**　[data/docs/04-dependencies.md](../data/docs/04-dependencies.md#L56) 第 56 行

```text
并对同一请求中的相同依赖做缓存（默认开启）。
```

**初步判断**　直接说明请求内默认缓存相同依赖。

**歧义与范围**　原文包含默认限定。异常配置不应算默认行为证据。

**等义替代或修订提案**　若扩问关闭缓存，再独立补 `use_cache=False` 和适用条件。当前点无需把例外设为必要证据。

**官方参考**　核对记录 2026-11-23。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/dependencies/sub-dependencies/#using-the-same-dependency-multiple-times)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

<!-- evidence-unit:q13.e1 -->
### q13.e1

**题目**　什么时候应该用 async def 而不是 def？

**当前参考答案**　路径操作需要等待支持 await 的异步库时用 async def。使用只有同步阻塞接口的库时，可用普通 def，FastAPI 会在线程池运行这种路径操作。同一应用可以混用两种路由写法。避免直接在 async def 中执行阻塞调用。

**预期命题**　需要等待支持 await 的异步库时使用 async def

**当前引文 1**　[data/docs/05-async-await.md](../data/docs/05-async-await.md#L7) 第 7 行

```text
如果你的路径操作函数中调用的库支持 `await`（例如异步数据库驱动 `asyncpg`、`httpx.AsyncClient`），用 `async def`：
```

**初步判断**　直接说明 await 型库为何用 async def。

**歧义与范围**　句子同时包含使用条件和决策，保留。

**等义替代或修订提案**　可接受同时显示异步库、`await` 和 `async def` 的相同用途示例。签名本身不足。

**官方参考**　核对记录 2026-11-23。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/async/#in-a-hurry) [2. fastapi.tiangolo.com](https://fastapi.tiangolo.com/async/#path-operation-functions) [3. fastapi.tiangolo.com](https://fastapi.tiangolo.com/async/#concurrency-parallelism-web-machine-learning) [4. docs.python.org](https://docs.python.org/3.10/library/asyncio-task.html#asyncio.to_thread) [5. docs.python.org](https://docs.python.org/3.10/library/concurrent.futures.html#processpoolexecutor)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

<!-- evidence-unit:q13.e2 -->
### q13.e2

**题目**　什么时候应该用 async def 而不是 def？

**当前参考答案**　路径操作需要等待支持 await 的异步库时用 async def。使用只有同步阻塞接口的库时，可用普通 def，FastAPI 会在线程池运行这种路径操作。同一应用可以混用两种路由写法。避免直接在 async def 中执行阻塞调用。

**预期命题**　只需调用同步阻塞库时，路由可声明为普通 def

**当前引文 1**　[data/docs/05-async-await.md](../data/docs/05-async-await.md#L18) 第 18 行

```text
如果路由要调用只提供同步阻塞接口的库（例如 `requests`），可以写成普通 `def`：
```

**初步判断**　直接说明同步阻塞库场景可用普通 def。

**歧义与范围**　移除‘大多数 ORM’的含混前提，保留阻塞库到普通 def 的建议。

**等义替代或修订提案**　保留阻塞库这一前提。若有线程池证据，也只能证明 e3 的执行方式，不能自动补本项。

**官方参考**　核对记录 2026-11-23。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/async/#in-a-hurry) [2. fastapi.tiangolo.com](https://fastapi.tiangolo.com/async/#path-operation-functions) [3. fastapi.tiangolo.com](https://fastapi.tiangolo.com/async/#concurrency-parallelism-web-machine-learning) [4. docs.python.org](https://docs.python.org/3.10/library/asyncio-task.html#asyncio.to_thread) [5. docs.python.org](https://docs.python.org/3.10/library/concurrent.futures.html#processpoolexecutor)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

<!-- evidence-unit:q13.e3 -->
### q13.e3

**题目**　什么时候应该用 async def 而不是 def？

**当前参考答案**　路径操作需要等待支持 await 的异步库时用 async def。使用只有同步阻塞接口的库时，可用普通 def，FastAPI 会在线程池运行这种路径操作。同一应用可以混用两种路由写法。避免直接在 async def 中执行阻塞调用。

**预期命题**　FastAPI 在线程池调度普通 def 路径操作

**当前引文 1**　[data/docs/05-async-await.md](../data/docs/05-async-await.md#L27) 第 27 行

```text
FastAPI 会在线程池中运行用普通 `def` 声明的路径操作函数，避免阻塞事件循环。
```

**初步判断**　直接说明由 FastAPI 在线程池调度普通 def 路径操作。

**歧义与范围**　独立于选择同步接口的规则；不会把普通函数直接调用也当作线程池调度。

**等义替代或修订提案**　保留路径操作范围。一般工具函数直接调用与框架路由调度是不同命题。

**官方参考**　核对记录 2026-11-23。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/async/#in-a-hurry) [2. fastapi.tiangolo.com](https://fastapi.tiangolo.com/async/#path-operation-functions) [3. fastapi.tiangolo.com](https://fastapi.tiangolo.com/async/#concurrency-parallelism-web-machine-learning) [4. docs.python.org](https://docs.python.org/3.10/library/asyncio-task.html#asyncio.to_thread) [5. docs.python.org](https://docs.python.org/3.10/library/concurrent.futures.html#processpoolexecutor)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

<!-- evidence-unit:q13.e4 -->
### q13.e4

**题目**　什么时候应该用 async def 而不是 def？

**当前参考答案**　路径操作需要等待支持 await 的异步库时用 async def。使用只有同步阻塞接口的库时，可用普通 def，FastAPI 会在线程池运行这种路径操作。同一应用可以混用两种路由写法。避免直接在 async def 中执行阻塞调用。

**预期命题**　同一应用支持不同路径操作分别采用同步或异步声明

**当前引文 1**　[data/docs/05-async-await.md](../data/docs/05-async-await.md#L3) 第 3 行

```text
FastAPI 的同一个应用可以混用普通 `def` 和 `async def` 路径操作函数。根据每个路由调用的库选择写法。
```

**初步判断**　直接说明同一应用可混用两类路径操作。

**歧义与范围**　直接修正旧知识点，官方复核仍成立。

**等义替代或修订提案**　若要把参考答案的『避免在 async def 里直接阻塞』纳入必要指标，另立单元引用 05 文档里的直接阻塞条目。不能换掉混用结论。

**官方参考**　核对记录 2026-11-23。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/async/#in-a-hurry) [2. fastapi.tiangolo.com](https://fastapi.tiangolo.com/async/#path-operation-functions) [3. fastapi.tiangolo.com](https://fastapi.tiangolo.com/async/#concurrency-parallelism-web-machine-learning) [4. docs.python.org](https://docs.python.org/3.10/library/asyncio-task.html#asyncio.to_thread) [5. docs.python.org](https://docs.python.org/3.10/library/concurrent.futures.html#processpoolexecutor)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

<!-- evidence-unit:q14.e1 -->
### q14.e1

**题目**　在 async def 路径函数里直接调用 requests.get 会有什么后果？

**当前参考答案**　同步的 requests.get 会阻塞当前 worker 的事件循环。在调用返回前，依赖该事件循环的其他请求也会受影响。

**预期命题**　在 async 路由中直接调用同步阻塞 requests.get 会阻塞所在 worker 的事件循环

**当前引文 1**　[data/docs/05-async-await.md](../data/docs/05-async-await.md#L31) 第 31 行

```text
- 在 `async def` 路径操作中直接调用阻塞函数（比如 `time.sleep`、同步 `requests.get`）会阻塞当前 worker 的事件循环，影响其他请求。
```

**初步判断**　直接支持同一 worker 的事件循环和其他请求受影响。

**歧义与范围**　当前引文限制到同一事件循环，不能推断其他进程被阻塞，保留。

**等义替代或修订提案**　其他进程是否受影响不在本项。可接受保留直接阻塞及同一事件循环范围的更短摘句。

**官方参考**　核对记录 2026-11-23。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/async/#path-operation-functions) [2. fastapi.tiangolo.com](https://fastapi.tiangolo.com/async/#other-utility-functions)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

<!-- evidence-unit:q15.e1 -->
### q15.e1

**题目**　中间件的执行顺序是怎样的？

**当前参考答案**　最后添加的中间件在最外层。它在请求进入时最先执行，在响应返回时最后执行。

**预期命题**　后添加的中间件在外层，请求先运行，响应后运行

**当前引文 1**　[data/docs/06-middleware.md](../data/docs/06-middleware.md#L52) 第 52 行

```text
每次添加中间件都会包裹已有的中间件栈，最后添加的中间件在最外层。请求最先经过最外层的中间件，响应最后经过它。
```

**初步判断**　直接支持栈外层、请求先、响应后三层含义。

**歧义与范围**　现有引文完整覆盖两条方向，无需把部分流程替作等价证据。

**等义替代或修订提案**　若换成示例，应同时支持请求和响应的相反顺序。不接受仅说明一条方向的备选。

**官方参考**　核对记录 2026-11-23。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/middleware/#multiple-middleware-execution-order)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

**D3 题级确认**　核对每道题完整参考答案，并检查所有必要命题是否被当前单元覆盖。

| 题号 | 题面及答案决定 | 全部必要证据覆盖／待补 | 审阅人／日期 |
| --- | --- | --- | --- |
| q12 | ___ | ___ | ___ |
| q13 | ___ | ___ | ___ |
| q14 | ___ | ___ | ___ |
| q15 | ___ | ___ | ___ |

## D4

**开发集 q16–q19 · 7 项**

<!-- evidence-unit:q16.e1 -->
### q16.e1

**题目**　如何用 FastAPI 中间件给响应添加 X-Process-Time 头？

**当前参考答案**　注册 @app.middleware("http")，用 time.perf_counter() 在 await call_next(request) 前后计时，将耗时写入 response.headers["X-Process-Time"] 后返回响应。

**预期命题**　用 @app.middleware("http") 注册 HTTP 中间件

**当前引文 1**　[data/docs/06-middleware.md](../data/docs/06-middleware.md#L7) 第 7 行

```text
使用 `@app.middleware("http")` 装饰器创建中间件：
```

**当前引文 2**　[data/docs/06-middleware.md](../data/docs/06-middleware.md#L7) 第 7 行

```text
@app.middleware("http")
```

**初步判断**　文字和装饰器是同一 HTTP 中间件注册方式。

**歧义与范围**　文字和装饰器代码是相同机制的两个引文。

**等义替代或修订提案**　两条均可保留。`CORSMiddleware` 注册是另一个用例，不能替代这个装饰器。

**官方参考**　核对记录 2026-11-23。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/middleware/#before-and-after-the-response)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

<!-- evidence-unit:q16.e2 -->
### q16.e2

**题目**　如何用 FastAPI 中间件给响应添加 X-Process-Time 头？

**当前参考答案**　注册 @app.middleware("http")，用 time.perf_counter() 在 await call_next(request) 前后计时，将耗时写入 response.headers["X-Process-Time"] 后返回响应。

**预期命题**　在 call_next 前后量耗时并写入响应的 X-Process-Time

**当前引文 1**　[data/docs/06-middleware.md](../data/docs/06-middleware.md#L17-L20) 第 17–20 行

```text
start_time = time.perf_counter()
    response = await call_next(request)
    process_time = time.perf_counter() - start_time
    response.headers["X-Process-Time"] = str(process_time)
```

**初步判断**　引文展示计时和写头；紧邻下一行返回响应，当前引文未纳入。

**歧义与范围**　由 time.time 更新为用于测时的单调计数器，保留计时起止和写头操作。

**等义替代或修订提案**　如『返回响应』必须作为证明的一部分，可将连续范围延一行纳入 `return response`。单看设置请求头不能判定此函数正确。

**官方参考**　核对记录 2026-11-23。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/middleware/#before-and-after-the-response)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

<!-- evidence-unit:q17.e1 -->
### q17.e1

**题目**　处理跨域用什么？

**当前参考答案**　用 fastapi.middleware.cors.CORSMiddleware，调用 app.add_middleware 注册，并按需求配置 allow_origins、allow_methods 和 allow_headers。

**预期命题**　FastAPI 的 CORSMiddleware 可用于跨域处理

**当前引文 1**　[data/docs/06-middleware.md](../data/docs/06-middleware.md#L39) 第 39 行

```text
from fastapi.middleware.cors import CORSMiddleware
```

**初步判断**　导入行直接标识要用的类和模块。

**歧义与范围**　导入语句标识了模块和类；注册配置由另一必要单元证明。

**等义替代或修订提案**　接受与该名称对应的同一文档用途说明；仅出现 CORS 这个术语不成立。

**官方参考**　核对记录 2026-11-23。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/cors/#use-corsmiddleware)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

<!-- evidence-unit:q17.e2 -->
### q17.e2

**题目**　处理跨域用什么？

**当前参考答案**　用 fastapi.middleware.cors.CORSMiddleware，调用 app.add_middleware 注册，并按需求配置 allow_origins、allow_methods 和 allow_headers。

**预期命题**　将 CORSMiddleware 注册到应用，并显式配置允许的源、方法和头

**当前引文 1**　[data/docs/06-middleware.md](../data/docs/06-middleware.md#L41-L46) 第 41–46 行

```text
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://example.com"],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Authorization", "Content-Type"],
```

**初步判断**　代码支持注册以及允许源、方法和请求头的完整配置。

**歧义与范围**　原示例用 credentials=True 和通配方法、头；新引文为实际显式取值配置，仍覆盖注册及允许列表。

**等义替代或修订提案**　若需要不同源和方法的例子，备选仍须完整说明配置维度。仅有 `allow_origins` 不证明本组合单元。

**官方参考**　核对记录 2026-11-23。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/cors/#use-corsmiddleware)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

<!-- evidence-unit:q18.e1 -->
### q18.e1

**题目**　FastAPI 教学示例里，历史 OAuth2 password flow 的大致流程是什么？

**当前参考答案**　用户向客户端输入用户名和密码，客户端 POST 到示例的 /token。服务端验证凭据后返回 JWT 访问令牌，客户端保存并在后续请求的 Authorization 头中发送 Bearer <token>。这是历史流程。

**预期命题**　历史教学流程中提交用户名密码到示例 token 端点，换取访问令牌

**当前引文 1**　[data/docs/07-security-oauth2.md](../data/docs/07-security-oauth2.md#L7-L9) 第 7–9 行

```text
1. 用户在前端输入用户名和密码。
2. 前端将用户名密码 POST 到 `/token` 端点。
3. 后端验证凭据，生成一个 JWT 访问令牌返回。
```

**初步判断**　连续步骤覆盖用户名密码提交、示例端点、验证与发令牌。

**歧义与范围**　保留这段顺序。JWT 是示例实现，不能当作 OAuth 要求或面向生产的安全推荐。

**等义替代或修订提案**　继续按历史示例判定。必要时在答案补上适用范围。不要把外部规范或现代授权码流程当成此单元的原文备选。

**官方参考**　核对记录 2026-11-23。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/security/first-steps/#how-it-looks) [2. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/) [3. www.rfc-editor.org](https://www.rfc-editor.org/rfc/rfc9700.html#section-2.4)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

<!-- evidence-unit:q18.e2 -->
### q18.e2

**题目**　FastAPI 教学示例里，历史 OAuth2 password flow 的大致流程是什么？

**当前参考答案**　用户向客户端输入用户名和密码，客户端 POST 到示例的 /token。服务端验证凭据后返回 JWT 访问令牌，客户端保存并在后续请求的 Authorization 头中发送 Bearer <token>。这是历史流程。

**预期命题**　后续访问在 Authorization 头中以 Bearer 发送访问令牌

**当前引文 1**　[data/docs/07-security-oauth2.md](../data/docs/07-security-oauth2.md#L10-L11) 第 10–11 行

```text
4. 前端保存令牌（通常在内存或安全 Cookie 中）。
5. 后续每次请求在 `Authorization` 头中带上 `Bearer <token>`。
```

**初步判断**　直接证明 Bearer 头；前一行存储细节并非固定 OAuth 要求。

**歧义与范围**　保留已标注的第 4、5 步，具体如何存令牌不是 OAuth 格式的必要条件，待人工判断联合引文边界。

**等义替代或修订提案**　若本单元只检查后续携带方式，可收窄到第 5 步。如果还要求先保存，只接受兼含两步的证据。

**官方参考**　核对记录 2026-11-23。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/security/first-steps/#how-it-looks) [2. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/) [3. www.rfc-editor.org](https://www.rfc-editor.org/rfc/rfc9700.html#section-2.4)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

<!-- evidence-unit:q19.e1 -->
### q19.e1

**题目**　JWT 的 SECRET_KEY 应该放哪里？

**当前参考答案**　应从环境变量或部署环境的机密配置读取。示例读取 JWT_SECRET_KEY，避免把密钥写进源码。

**预期命题**　JWT 密钥从环境变量或部署机密配置读取并与源码分离

**当前引文 1**　[data/docs/07-security-oauth2.md](../data/docs/07-security-oauth2.md#L31) 第 31 行

```text
签名密钥应从环境变量或部署环境的机密配置读取，不能硬编码
```

**初步判断**　直接说明机密配置注入及不硬编码；变量名取自后续代码。

**歧义与范围**　原文通过注释表达，代码却硬写占位字符串。本次用可由部署环境注入的示例，引用相应文字原则。

**等义替代或修订提案**　若必须答出示例变量名，可另标读取 `JWT_SECRET_KEY` 的代码。单独的代码无法证明答案中允许的部署机密配置方式。

**官方参考**　核对记录 2026-11-23。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/#handle-jwt-tokens) [2. fastapi.tiangolo.com](https://fastapi.tiangolo.com/advanced/settings/)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

**D4 题级确认**　核对每道题完整参考答案，并检查所有必要命题是否被当前单元覆盖。

| 题号 | 题面及答案决定 | 全部必要证据覆盖／待补 | 审阅人／日期 |
| --- | --- | --- | --- |
| q16 | ___ | ___ | ___ |
| q17 | ___ | ___ | ___ |
| q18 | ___ | ___ | ___ |
| q19 | ___ | ___ | ___ |

## D5

**开发集 q20–q23、q25 · 9 项**

<!-- evidence-unit:q20.e1 -->
### q20.e1

**题目**　密码应该怎么存？

**当前参考答案**　只保存密码哈希。FastAPI 教程用 pwdlib 的 Argon2 配置生成哈希，登录时用 verify 对照提交的密码与已存哈希。

**预期命题**　密码只保存哈希，例子使用 pwdlib/Argon2

**当前引文 1**　[data/docs/07-security-oauth2.md](../data/docs/07-security-oauth2.md#L47) 第 47 行

```text
密码只保存哈希，不存明文。FastAPI 教程用 `pwdlib` 配合 Argon2：
```

**初步判断**　文字直接支持保存哈希和当前示例选型。

**歧义与范围**　参考答案与语料同步采用当前 FastAPI 示例；不把 bcrypt 污名化，旧版选择留档。

**等义替代或修订提案**　如拟评估与算法无关的概念，可同步收窄标准答案并另列现行库/算法为可选背景，保留两个命题的区别。

**官方参考**　核对记录 2026-11-23。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/#install-pwdlib) [2. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/#hash-and-verify-the-passwords)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

<!-- evidence-unit:q20.e2 -->
### q20.e2

**题目**　密码应该怎么存？

**当前参考答案**　只保存密码哈希。FastAPI 教程用 pwdlib 的 Argon2 配置生成哈希，登录时用 verify 对照提交的密码与已存哈希。

**预期命题**　用推荐配置生成哈希，在登录时把提交的密码与保存哈希比较

**当前引文 1**　[data/docs/07-security-oauth2.md](../data/docs/07-security-oauth2.md#L51-L53) 第 51–53 行

```text
password_hash = PasswordHash.recommended()
hashed = password_hash.hash("example-password")
password_hash.verify("example-password", hashed)
```

**初步判断**　代码连续展示生成哈希和验证。

**歧义与范围**　由等价的 pwdlib 示例取代旧代码，两个操作都还在证据中。

**等义替代或修订提案**　可接受同时体现生成与校验的同源解释。单独调用 `hash()` 无法证明登录校验。

**官方参考**　核对记录 2026-11-23。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/#install-pwdlib) [2. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/#hash-and-verify-the-passwords)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

<!-- evidence-unit:q21.e1 -->
### q21.e1

**题目**　在一台主机上，如何用 Uvicorn 为 main.py 中的 FastAPI app 启动 4 个 worker？

**当前参考答案**　可运行 uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4。生产多 worker 使用时不加 --reload，它用于开发热重载，两个选项互斥。

**预期命题**　单机 Uvicorn 以 --workers 4 启动 main:app

**当前引文 1**　[data/docs/08-deployment.md](../data/docs/08-deployment.md#L20) 第 20 行

```text
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

**初步判断**　正式命令带 main:app 和四个 worker，直接符合题目中单机示例。

**歧义与范围**　旧证据是已弃用的 worker 类与没有唯一答案的宽题。以官方支持的 Uvicorn 内建 worker 命令替代，范畴限定为单机。

**等义替代或修订提案**　只评估当前题设。若允许另一个命令格式作为回答，可接受保持入口与 worker 数一致的等价命令；新增证据仍必须定位到本地原文。

**官方参考**　核对记录 2026-11-23。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/deployment/server-workers/#multiple-workers) [2. uvicorn.dev](https://uvicorn.dev/deployment/#running-from-the-command-line) [3. uvicorn.dev](https://uvicorn.dev/deployment/#gunicorn) [4. fastapi.tiangolo.com](https://fastapi.tiangolo.com/deployment/docker/#base-docker-image)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

<!-- evidence-unit:q21.e2 -->
### q21.e2

**题目**　在一台主机上，如何用 Uvicorn 为 main.py 中的 FastAPI app 启动 4 个 worker？

**当前参考答案**　可运行 uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4。生产多 worker 使用时不加 --reload，它用于开发热重载，两个选项互斥。

**预期命题**　开发用途的 --reload 与 --workers 不可同时启用

**当前引文 1**　[data/docs/08-deployment.md](../data/docs/08-deployment.md#L13) 第 13 行

```text
`--reload` 用于开发时的文件变更重启，与 `--workers` 互斥。
```

**初步判断**　直接证明热重载用于开发且与 workers 互斥。

**歧义与范围**　移除未量化的性能断言，保留开发限定，并补上官方互斥约束。

**等义替代或修订提案**　保留开发用途和互斥条件，不将弃用的 `uvicorn.workers` 示例当替代。

**官方参考**　核对记录 2026-11-23。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/deployment/server-workers/#multiple-workers) [2. uvicorn.dev](https://uvicorn.dev/deployment/#running-from-the-command-line) [3. uvicorn.dev](https://uvicorn.dev/deployment/#gunicorn) [4. fastapi.tiangolo.com](https://fastapi.tiangolo.com/deployment/docker/#base-docker-image)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

<!-- evidence-unit:q22.e1 -->
### q22.e1

**题目**　Gunicorn 文档给出的 worker 数量初始估算是什么，之后如何调整？

**当前参考答案**　Gunicorn 把 (2 × CPU 核数) + 1 作为起点，根据应用负载测试调整。

**预期命题**　Gunicorn 建议从 2 × CPU 核数 + 1 起步，再按负载压测调整

**当前引文 1**　[data/docs/08-deployment.md](../data/docs/08-deployment.md#L25) 第 25 行

```text
Gunicorn 文档给出的 worker 数量起点是 `(2 × CPU 核数) + 1`，实际数量根据应用负载压测调整。
```

**初步判断**　原文明确是 Gunicorn 的初始经验和按实际负载调整。

**歧义与范围**　公式原先未写适用范围，现明确与 Gunicorn 文档一致。

**等义替代或修订提案**　可接受中文等义表述，仍要同时包含 Gunicorn 范围、公式与可调前提。

**官方参考**　核对记录 2026-11-23。[1. gunicorn.org](https://gunicorn.org/design/#how-many-workers) [2. fastapi.tiangolo.com](https://fastapi.tiangolo.com/deployment/server-workers/#multiple-workers)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

<!-- evidence-unit:q23.e1 -->
### q23.e1

**题目**　在 Uvicorn 前配置反向代理，通常能承担哪些工作？

**当前参考答案**　Nginx、Traefik 或 Caddy 等代理可负责 HTTPS/TLS 终止，也可按需要提供静态文件和入口限速，再把应用请求转发给 Uvicorn。

**预期命题**　反向代理在入口接受连接并将应用请求转发至 Uvicorn

**当前引文 1**　[data/docs/08-deployment.md](../data/docs/08-deployment.md#L42) 第 42 行

```text
生产环境常在 Uvicorn 前配置 Nginx、Traefik 或 Caddy 等反向代理。代理负责接收外部连接并把应用请求转发给 Uvicorn
```

**初步判断**　直接说明反向代理接收连接并转发到 Uvicorn。

**歧义与范围**　原先把常见架构描述为强制要求。新引文明确架构分工，不夸大前置代理必要性。

**等义替代或修订提案**　保留架构说明而非绝对部署规定。只说用 Nginx 不等于证明请求流向。

**官方参考**　核对记录 2026-11-23。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/deployment/https/) [2. uvicorn.dev](https://uvicorn.dev/deployment/#running-behind-nginx) [3. nginx.org](https://nginx.org/en/docs/http/ngx_http_limit_req_module.html) [4. nginx.org](https://nginx.org/en/docs/beginners_guide.html#static)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

<!-- evidence-unit:q23.e2 -->
### q23.e2

**题目**　在 Uvicorn 前配置反向代理，通常能承担哪些工作？

**当前参考答案**　Nginx、Traefik 或 Caddy 等代理可负责 HTTPS/TLS 终止，也可按需要提供静态文件和入口限速，再把应用请求转发给 Uvicorn。

**预期命题**　反向代理可负责 TLS、静态内容及入口限速

**当前引文 1**　[data/docs/08-deployment.md](../data/docs/08-deployment.md#L44-L46) 第 44–46 行

```text
- HTTPS 终止（TLS 证书放在反代上）。
- 静态文件托管。
- 入口限速。
```

**初步判断**　三项代理能力集中在一段列表，能证明当前多项回答。

**歧义与范围**　绑定在同一连续列表，去掉宽泛的‘防火墙’表述，保留三个原本想测试的入口职责。

**等义替代或修订提案**　若希望按职责给予部分覆盖，可拆成 TLS、静态文件、入口限速三项。该题单元数会由 2 变 4，改变三项职责合计的题内权重。

**官方参考**　核对记录 2026-11-23。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/deployment/https/) [2. uvicorn.dev](https://uvicorn.dev/deployment/#running-behind-nginx) [3. nginx.org](https://nginx.org/en/docs/http/ngx_http_limit_req_module.html) [4. nginx.org](https://nginx.org/en/docs/beginners_guide.html#static)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

<!-- evidence-unit:q25.e1 -->
### q25.e1

**题目**　FastAPI 中，如何对一个应用的路径操作统一鉴权，HTTP 中间件更适合承担什么工作？

**当前参考答案**　可使用 FastAPI(dependencies=[Depends(verify_token)]) 注册应用级鉴权依赖，对该应用的路径操作生效。HTTP 中间件按请求执行，适合记录耗时、日志等跨路由处理。

**预期命题**　将鉴权依赖注册为应用级依赖，使其作用到该应用的路径操作

**当前引文 1**　[data/docs/04-dependencies.md](../data/docs/04-dependencies.md#L60) 第 60 行

```text
应用级鉴权可以通过 `FastAPI(dependencies=[Depends(verify_token)])` 配置，对该应用的路径操作生效。
```

**初步判断**　直接支持应用级依赖配置和路径操作范围。

**歧义与范围**　旧引文只能证明个人偏好，没有任何应用级配置或覆盖范围，改为 FastAPI 官方机制。

**等义替代或修订提案**　不引入文档、静态挂载或整个 ASGI 应用皆覆盖的推论。可接受明确展示 `FastAPI(dependencies=[Depends(...)])` 与相同范围的同源说明。

**官方参考**　核对记录 2026-11-23。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/dependencies/global-dependencies/) [2. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/dependencies/#what-is-dependency-injection) [3. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/middleware/)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

<!-- evidence-unit:q25.e2 -->
### q25.e2

**题目**　FastAPI 中，如何对一个应用的路径操作统一鉴权，HTTP 中间件更适合承担什么工作？

**当前参考答案**　可使用 FastAPI(dependencies=[Depends(verify_token)]) 注册应用级鉴权依赖，对该应用的路径操作生效。HTTP 中间件按请求执行，适合记录耗时、日志等跨路由处理。

**预期命题**　HTTP 中间件用于请求耗时、日志、跨域等跨路由处理

**当前引文 1**　[data/docs/06-middleware.md](../data/docs/06-middleware.md#L31-L32) 第 31–32 行

```text
- 记录请求耗时、写入日志。
- 处理 CORS（跨域资源共享），但更推荐使用 `CORSMiddleware`。
```

**初步判断**　耗时和日志支持答案。CORS 行未被参考答案要求，且单独列用途并不说明请求执行时机。

**歧义与范围**　保留同一套中间件职责例子。证据不是把所有请求的鉴权都交给中间件的设计建议。

**等义替代或修订提案**　在本清单专项选择保留、拆分或收窄。若要评分『按请求执行』这一限定，另用 06 文档的开头规则明确计入。

**官方参考**　核对记录 2026-11-23（Asia/Shanghai）。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/dependencies/global-dependencies/) [2. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/dependencies/#what-is-dependency-injection) [3. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/middleware/)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

**D5 题级确认**　核对每道题完整参考答案，并检查所有必要命题是否被当前单元覆盖。

| 题号 | 题面及答案决定 | 全部必要证据覆盖／待补 | 审阅人／日期 |
| --- | --- | --- | --- |
| q20 | ___ | ___ | ___ |
| q21 | ___ | ___ | ___ |
| q22 | ___ | ___ | ___ |
| q23 | ___ | ___ | ___ |
| q25 | ___ | ___ | ___ |

## H1

**留出集草稿 h01–h05 · 7 项**

<!-- evidence-unit:h01.e1 -->
### h01.e1

**题目**　日志里有一条 GET /items/?limit=3&skip=5。哪个字符标记查询字符串的起点，哪个字符分隔两组参数？

**当前参考答案**　问号 `?` 标记查询字符串的起点，`&` 分隔查询参数。

**预期命题**　问号开始 URL 查询字符串，& 分隔其中的参数。

**当前引文 1**　[data/docs/02-query-params.md](../data/docs/02-query-params.md#L15) 第 15 行

```text
查询字符串是 URL 中 `?` 之后的键值对集合，用 `&` 分隔。
```

**初步判断**　单句同时支持 `?` 的开始与 `&` 的分隔两个标记。

**歧义与范围**　预期证据只需要 URL 查询语法，不要求判断参数是否必填。

**等义替代或修订提案**　可接受同时明确两个角色的本地 URL 注解。只写两种字符不说明用途仍不完整。

**官方参考**　核对记录 Phase 2 留出集草稿记录。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/query-params/)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

<!-- evidence-unit:h02.e1 -->
### h02.e1

**题目**　提交订单时，JSON 的 items 应是一个列表，每项都按已经写好的 Pydantic 模型 OrderItem 校验。订单模型里该怎样注解 items？

**当前参考答案**　写 `items: list[OrderItem]`。这表示列表中每一项都用 `OrderItem` 模型解析和校验。

**预期命题**　列表项使用指定的 Pydantic 子模型注解和校验，例子的可选值写法并非题设要求。

**当前引文 1**　[data/docs/03-request-body.md](../data/docs/03-request-body.md#L43) 第 43 行

```text
images: list[Image] | None = None
```

**初步判断**　部分直接：例子证明 `list[子模型]`；`| None = None` 是示例额外选项。逐项校验依赖对嵌套列表的语义推断。

**歧义与范围**　语料以 Image 列表举例。此题将同样的类型标注迁移到订单模型，题目未要求默认值。

**等义替代或修订提案**　答案可直接写 `items: list[OrderItem]`，不要强制为可选。若要直接证明逐项校验，提议新增本地说明而后另标，或先收窄答案为签名。

**官方参考**　核对记录 2026-11-23（Asia/Shanghai）。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/body-nested-models/#attributes-with-lists-of-submodels)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

<!-- evidence-unit:h03.e1 -->
### h03.e1

**题目**　一个 FastAPI 路由需要等待异步数据库查询，随后在有 GIL 的 CPython 中做一段耗时的纯 Python 计算。这个路由用哪种定义，计算应放在哪里？

**当前参考答案**　使用 `async def` 并 `await` 数据库调用。把纯 Python CPU 密集计算提交到进程池或独立进程，避免阻塞当前事件循环。

**预期命题**　路由等待异步数据库操作时使用 async def，并 await 异步调用。

**当前引文 1**　[data/docs/05-async-await.md](../data/docs/05-async-await.md#L7) 第 7 行

```text
如果你的路径操作函数中调用的库支持 `await`（例如异步数据库驱动 `asyncpg`、`httpx.AsyncClient`），用 `async def`
```

**初步判断**　原文支持异步库与 async def；调用需要 await 由段落及示例支撑。

**歧义与范围**　分别核对异步 I/O 与纯 Python CPU 密集计算。后者限于有 GIL 的 CPython，接受进程池或独立进程。

**等义替代或修订提案**　若必要单位要同时证明具体 await 做法，可加入该 doc 的同段完整示例。不能用 e2 的 CPU 处理证据替代。

**官方参考**　核对记录 Phase 2 留出集草稿记录。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/async/#in-a-hurry) [2. docs.python.org](https://docs.python.org/3/library/asyncio-eventloop.html#asyncio.loop.run_in_executor)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

<!-- evidence-unit:h03.e2 -->
### h03.e2

**题目**　一个 FastAPI 路由需要等待异步数据库查询，随后在有 GIL 的 CPython 中做一段耗时的纯 Python 计算。这个路由用哪种定义，计算应放在哪里？

**当前参考答案**　使用 `async def` 并 `await` 数据库调用。把纯 Python CPU 密集计算提交到进程池或独立进程，避免阻塞当前事件循环。

**预期命题**　有 GIL 的 CPython 中，纯 Python CPU 密集工作可交给进程池或独立进程，避免直接占用当前事件循环。

**当前引文 1**　[data/docs/05-async-await.md](../data/docs/05-async-await.md#L32) 第 32 行

```text
在有 GIL 的 CPython 中，纯 Python CPU 密集工作可交给进程池或独立进程。
```

**初步判断**　直接说明 GIL 场景的纯 Python CPU 密集计算可由进程池或独立进程承接。

**歧义与范围**　分别核对异步 I/O 与纯 Python CPU 密集计算。后者限于有 GIL 的 CPython，接受进程池或独立进程。

**等义替代或修订提案**　不强制进程池和独立进程两者都写。若需证明为何避免事件循环阻塞，可纳入同一条开头；不把会释放 GIL 的扩展结论推广到本题纯 Python 场景。

**官方参考**　核对记录 Phase 2 留出集草稿记录。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/async/#in-a-hurry) [2. docs.python.org](https://docs.python.org/3/library/asyncio-eventloop.html#asyncio.loop.run_in_executor)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

<!-- evidence-unit:h04.e1 -->
### h04.e1

**题目**　看到参数 `cfg: CommonQueryParams = Depends()`，同事以为 `Depends()` 里漏填了依赖。FastAPI 在这个写法里从哪里得知该实例化哪个类？

**当前参考答案**　FastAPI 在这个简写中从 `cfg` 的类型注解 `CommonQueryParams` 获取依赖类，并实例化它。这个用法等价于在 `Depends` 中显式传入该类。

**预期命题**　空参数 Depends() 的类依赖简写从参数类型注解决定实例化的类，等价于显式传入该类。

**当前引文 1**　[data/docs/04-dependencies.md](../data/docs/04-dependencies.md#L48) 第 48 行

```text
async def read_items(commons: CommonQueryParams = Depends()):
```

**初步判断**　部分直接：签名证明空参数简写的写法；仅看这一行要推断注解决定依赖类，以及和显式传类等价。

**歧义与范围**　确认 `Depends()` 的空参数类依赖简写。题目关注类型注解的推断行为。

**等义替代或修订提案**　接受推理时保留。若要求独立文字证明，候选为补入一条同源解释或将答案收窄为空 Depends 配合类标注的写法，待审核后再修改。

**官方参考**　核对记录 2026-11-23（Asia/Shanghai）。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/dependencies/classes-as-dependencies/#shortcut)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

<!-- evidence-unit:h05.e1 -->
### h05.e1

**题目**　知识库的 JWT 签名例子用了哪种算法？如果还要让令牌到期，应设置哪个 JWT 声明？

**当前参考答案**　语料中的示例配置采用 `HS256`，过期时间通过 `exp` 声明设置。

**预期命题**　此语料的 JWT 签名示例采用 HS256。

**当前引文 1**　[data/docs/07-security-oauth2.md](../data/docs/07-security-oauth2.md#L39) 第 39 行

```text
ALGORITHM = "HS256"
```

**初步判断**　只支持本例使用 HS256；题目没有考查所有 JWT 可选算法。

**歧义与范围**　HS256 是此例选择。题目没有要求判定唯一算法、密钥生成方式或固定有效期。

**等义替代或修订提案**　接受明确标明同一示例的完整签名行。只出现 HS256 名称不一定能证明它是该例设置。

**官方参考**　核对记录 Phase 2 留出集草稿记录。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

<!-- evidence-unit:h05.e2 -->
### h05.e2

**题目**　知识库的 JWT 签名例子用了哪种算法？如果还要让令牌到期，应设置哪个 JWT 声明？

**当前参考答案**　语料中的示例配置采用 `HS256`，过期时间通过 `exp` 声明设置。

**预期命题**　JWT 的 exp 声明表示令牌的过期时间。

**当前引文 1**　[data/docs/07-security-oauth2.md](../data/docs/07-security-oauth2.md#L58) 第 58 行

```text
JWT 应该设置 `exp` 字段
```

**初步判断**　原文明确指出 exp 用于过期时间。

**歧义与范围**　HS256 是此例选择。题目没有要求判定唯一算法、密钥生成方式或固定有效期。

**等义替代或修订提案**　可接受同源解释明确识别该声明。不要把示例时长或刷新令牌加入必要条件。

**官方参考**　核对记录 Phase 2 留出集草稿记录。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

**H1 题级确认**　核对每道题完整参考答案，并检查所有必要命题是否被当前单元覆盖。

| 题号 | 题面及答案决定 | 全部必要证据覆盖／待补 | 审阅人／日期 |
| --- | --- | --- | --- |
| h01 | ___ | ___ | ___ |
| h02 | ___ | ___ | ___ |
| h03 | ___ | ___ | ___ |
| h04 | ___ | ___ | ___ |
| h05 | ___ | ___ | ___ |

## H2

**留出集草稿 h06–h08 · 5 项**

<!-- evidence-unit:h06.e1 -->
### h06.e1

**题目**　给容器里的 FastAPI 服务配简单 HTTP 探活时，部署语料的健康检查示例是哪种方法和路径？它返回什么 JSON？

**当前参考答案**　示例用 `GET /health`，返回 `{"status": "ok"}`。

**预期命题**　语料的 HTTP 健康检查示例是 GET /health，返回包含 status: ok 的 JSON 对象。

**当前引文 1**　[data/docs/08-deployment.md](../data/docs/08-deployment.md#L53-L55) 第 53–55 行

```text
@app.get("/health")
def health():
    return {"status": "ok"}
```

**初步判断**　本地示例代码同时证明 GET、/health 和返回字典。

**歧义与范围**　路径和返回值取自本地示例。Kubernetes 官方文档用于核对 HTTP 探针的概念。

**等义替代或修订提案**　承认 Kubernetes 官方说明证明探针概念，不能替代仓库自定义路径或响应。可考虑分为方法路径与响应两项，以区分部分覆盖。

**官方参考**　核对记录 Phase 2 留出集草稿记录。[1. kubernetes.io](https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

<!-- evidence-unit:h07.e1 -->
### h07.e1

**题目**　读到文档里的跨域配置，有人说它允许所有网页来源。示例实际列了哪个浏览器来源？是否允许那个来源在跨域请求中携带凭据？

**当前参考答案**　示例只在 `allow_origins` 中列出 `https://example.com`，并以 `allow_credentials=True` 允许凭据。

**预期命题**　CORS 示例的 allow_origins 只列出 https://example.com。

**当前引文 1**　[data/docs/06-middleware.md](../data/docs/06-middleware.md#L43) 第 43 行

```text
allow_origins=["https://example.com"],
```

**初步判断**　直接证明示例允许的具体来源。

**歧义与范围**　围绕示例的 Origin 白名单和凭据选项核对，避免把方法或请求头列表当作来源列表。

**等义替代或修订提案**　保留单一列举。请求头或方法值不能证明来源列表。

**官方参考**　核对记录 Phase 2 留出集草稿记录。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/cors/#use-corsmiddleware)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

<!-- evidence-unit:h07.e2 -->
### h07.e2

**题目**　读到文档里的跨域配置，有人说它允许所有网页来源。示例实际列了哪个浏览器来源？是否允许那个来源在跨域请求中携带凭据？

**当前参考答案**　示例只在 `allow_origins` 中列出 `https://example.com`，并以 `allow_credentials=True` 允许凭据。

**预期命题**　该 CORS 配置把 allow_credentials 设置为 True。

**当前引文 1**　[data/docs/06-middleware.md](../data/docs/06-middleware.md#L44) 第 44 行

```text
allow_credentials=True,
```

**初步判断**　参数证明示例打开凭据选项；哪个来源由 e1 证明。

**歧义与范围**　围绕示例的 Origin 白名单和凭据选项核对，避免把方法或请求头列表当作来源列表。

**等义替代或修订提案**　若人审要求在一条引文证明关联来源，可改成同时覆盖 `allow_origins` 与 `allow_credentials` 的连续两行，并讨论是否合并两个联动单元。

**官方参考**　核对记录 Phase 2 留出集草稿记录。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/cors/#use-corsmiddleware)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

<!-- evidence-unit:h08.e1 -->
### h08.e1

**题目**　商品搜索的 POST 路由接收一个 Pydantic Item 对象作为 JSON 条件，并复用已有的 common_parameters 分页逻辑。请各写一个签名参数，把 JSON 模型和分页字典区分开。

**当前参考答案**　可在同一个签名中使用 `item: Item` 和 `commons: dict = Depends(common_parameters)`。FastAPI 从请求体解析 `item`，并将依赖函数返回的分页字典注入 `commons`。

**预期命题**　参数 item: Item 声明 Pydantic 请求体，FastAPI 从 JSON 读取模型数据。

**当前引文 1**　[data/docs/03-request-body.md](../data/docs/03-request-body.md#L18) 第 18 行

```text
async def create_item(item: Item):
```

**初步判断**　部分直接：签名证明模型参数写法。JSON 请求体来源依赖 03 文档的参数来源规则。

**歧义与范围**　跨文档组合两个独立签名模式。可接受变量名变化，但需要说明两种参数的来源。

**等义替代或修订提案**　若答案还要证明来源，可补独立单元引用 03 的默认推断说明；若只考签名，则经人工同意删去答案解释部分。

**官方参考**　核对记录 Phase 2 留出集草稿记录。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/body/) [2. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/dependencies/#first-steps)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

<!-- evidence-unit:h08.e2 -->
### h08.e2

**题目**　商品搜索的 POST 路由接收一个 Pydantic Item 对象作为 JSON 条件，并复用已有的 common_parameters 分页逻辑。请各写一个签名参数，把 JSON 模型和分页字典区分开。

**当前参考答案**　可在同一个签名中使用 `item: Item` 和 `commons: dict = Depends(common_parameters)`。FastAPI 从请求体解析 `item`，并将依赖函数返回的分页字典注入 `commons`。

**预期命题**　参数 commons: dict = Depends(common_parameters) 复用分页依赖并接收函数返回的字典。

**当前引文 1**　[data/docs/04-dependencies.md](../data/docs/04-dependencies.md#L20) 第 20 行

```text
async def read_items(commons: dict = Depends(common_parameters)):
```

**初步判断**　部分直接：签名证明 Depends 声明。注入返回字典须靠 04 的返回和参数赋值说明。

**歧义与范围**　跨文档组合两个独立签名模式。可接受变量名变化，但需要说明两种参数的来源。

**等义替代或修订提案**　若保留注入解释，可补独立单元引用 04 的相应段落。不要用另一篇请求体示例代替这一关系。

**官方参考**　核对记录 Phase 2 留出集草稿记录。[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/body/) [2. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/dependencies/#first-steps)

**人工确认**　`pending_review`　决定 ___　理由或新引文 ___　审阅人／日期 ___

**H2 题级确认**　核对每道题完整参考答案，并检查所有必要命题是否被当前单元覆盖。

| 题号 | 题面及答案决定 | 全部必要证据覆盖／待补 | 审阅人／日期 |
| --- | --- | --- | --- |
| h06 | ___ | ___ | ___ |
| h07 | ___ | ___ | ___ |
| h08 | ___ | ___ | ___ |

## 语料外题的题级确认

以下 3 题的证据列表为空，检索指标为不适用。只确认语料边界和拒答期望。若认为存在可用本地证据，记录具体文件和原文，留待另行审定。

<!-- scope-review:q24 -->
### q24

**题目**　FastAPI 支持 GraphQL 吗？怎么用？

**当前参考答案**　文档中未涉及，根据提供资料无法回答。

**当前证据状态**　`not_applicable`，没有证据单元。

**初步范围判断**　八篇语料没有提供 GraphQL 集成步骤。官方文档确有第三方 ASGI 兼容 GraphQL 库的集成说明，但这些内容没有进入题集语料。

**人工复核建议**　保留语料外标签，接受明确表示资料不足的答复。对『FastAPI 不支持 GraphQL』的断言不得按本题参考答案采纳。

**官方领域参考**　[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/how-to/graphql/)

**人工确认**　`pending_review`　保留语料外／修改／暂缓 ___　理由 ___　审阅人／日期 ___

<!-- scope-review:h09 -->
### h09

**题目**　路由返回 StreamingResponse 时，使用 `Depends(scope="function")` 或 `Depends(scope="request")` 的 yield 依赖分别会在什么时候清理？

**当前参考答案**　根据提供资料无法回答。

**当前证据状态**　`not_applicable`，没有证据单元。

**初步范围判断**　语料介绍了 Depends、普通依赖和缓存，但没有 yield 依赖的 scope、资源清理阶段或 StreamingResponse 生命周期。

**人工复核建议**　保留近域语料外。由人审核对普通 Depends 的命中是否可能误导成可答。官方资料只用来复核领域，不作为新增引文或本题标准答案。

**官方领域参考**　[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/dependencies/dependencies-with-yield/#early-exit-and-scope)

**人工确认**　`pending_review`　保留语料外／修改／暂缓 ___　理由 ___　审阅人／日期 ___

<!-- scope-review:h10 -->
### h10

**题目**　有一个已有的 APIRouter，接入主应用时要统一加上 /internal 前缀，并在接口文档里设为 internal 分组。调用 include_router 时应该传哪些参数？

**当前参考答案**　根据提供资料无法回答。

**当前证据状态**　`not_applicable`，没有证据单元。

**初步范围判断**　语料有路径模板和路由层鉴权的介绍，没有 include_router 的 prefix/tags 注册示例或等义规则。

**人工复核建议**　保留近域语料外。缺少实际路由挂载和文档标签设置证据，基础路径配置不能替代。

**官方领域参考**　[1. fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/bigger-applications/#include-an-apirouter-with-a-custom-prefix-tags-responses-and-dependencies)

**人工确认**　`pending_review`　保留语料外／修改／暂缓 ___　理由 ___　审阅人／日期 ___

## 可复制的人工答复模板

```text
批次 D__ / H__
审阅人 ____    日期 YYYY-MM-DD
q__.__ 或 h__.__｜保留 / 修改 / 暂缓｜理由 ____
若修改：预期命题 ____｜同源文件与行号 ____｜完整引文 ____｜旧 ID 去向 ____
题级 q__ 或 h__｜题面/答案 保留 / 修改 / 暂缓｜必要证据确认与补充 ____
专项 q08 / q25｜保留 / 拆分 / 收窄｜影响的单元与答案变更 ____
语料外 q24 / h09 / h10｜保留语料外 / 修改 / 暂缓｜语料检视理由 ____
```
