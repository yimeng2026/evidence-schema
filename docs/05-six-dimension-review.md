# 六维分评标准

规范版本：1.0.0　·　Schema：[`schemas/six-dimension-review.schema.json`](../schemas/six-dimension-review.schema.json)

## 1. 目的

六维分评用于**结构化批评一份材料**：它在六个固定维度上给出 0–4 分、可肯定的优点、主要缺口与证据引用，最后给出一个处置建议。它回答「这份材料在哪些维度站得住、在哪些维度站不住」，不回答「这个理论是否正确」。

六维分评不是认证，也不是同行评议的替代品。它的价值在于**把主观判断拆成可复核的子项**。

## 2. 六个维度

| # | 维度 | 字段名 | 关注点 |
|---|---|---|---|
| 1 | 数学 | `mathematics` | 定义、量纲、极限、唯一性、推导闭合、形式化程度。 |
| 2 | 物理建模 | `physicalModeling` | 协变性、守恒律、参数来源、与已知理论的恢复、常规约束。 |
| 3 | 数值与实验 | `numericsAndExperiment` | 原始数据、代码、不确定度、留出样本、复现路径、统计一致性。 |
| 4 | 跨学科 | `interdisciplinarity` | 共同词汇是否转成共同可观测量；类比与同构的边界。 |
| 5 | AI 使用 | `aiUse` | 是否把 AI 评价当成验证；是否披露模型、提示与人工复核。 |
| 6 | 交流与修订 | `communicationAndRevision` | 版本化、撤回范围、负面对照、对实质批评的回应。 |

## 3. 0–4 锚点

| 分数 | 含义 | 判据 |
|---|---|---|
| 0 | 缺失或错误 | 该维度没有可定位材料，或存在硬错误（量纲不闭合、量纲错误、循环定义、与基本约束冲突）。 |
| 1 | 提及但不可核验 | 有主张、无数据、无代码、无定义；或只有结论没有推导。 |
| 2 | 有可核验片段 | 至少一个子项可被第三方按给定路径复算；其余仍不完整。 |
| 3 | 多数子项可核验 | 关键定义、数据、代码与边界均可定位；仍有局部缺口。 |
| 4 | 完整可复算或可复现 | 输入、环境、代码、输出、不确定度与负结果齐全；独立第三方可重跑。 |

打分必须满足：**分数越高，可复核性越强**；不要因为「结论看起来合理」给高分。

## 4. 记录结构

```json
{
  "$schema": "https://github.com/yimeng2026/evidence-schema/blob/main/schemas/six-dimension-review.schema.json",
  "schemaVersion": "1.0.0",
  "reviewId": "RV-2026-0001",
  "subject": "被评材料或主张的标识",
  "reviewer": "评阅人或评阅组",
  "at": "2026-11-27T04:00:00Z",
  "dimensions": {
    "mathematics": {
      "score": 3,
      "strengths": ["公式可被对象化，量纲在主要推导中闭合"],
      "gaps": ["唯一性与统计定义不足"],
      "evidenceRefs": ["SRC-1"]
    },
    "physicalModeling": { "score": 2, "strengths": ["能恢复已知极限"], "gaps": ["协变性与参数来源未闭合"], "evidenceRefs": ["SRC-1"] },
    "numericsAndExperiment": { "score": 2, "strengths": ["列出可复算数字"], "gaps": ["无原始数据、代码与不确定度"], "evidenceRefs": ["SRC-2"] },
    "interdisciplinarity": { "score": 1, "strengths": ["尝试连接微观与天体尺度"], "gaps": ["共同词汇未转成可观测量"], "evidenceRefs": ["SRC-1"] },
    "aiUse": { "score": 1, "strengths": ["能生成结构化候选"], "gaps": ["把 AI 评价当成验证"], "evidenceRefs": ["SRC-3"] },
    "communicationAndRevision": { "score": 2, "strengths": ["公开回复并更正部分系数"], "gaps": ["缺少版本化修订与负面对照"], "evidenceRefs": ["SRC-3"] }
  },
  "overall": {
    "verdict": "major_revision",
    "summary": "公式可对象化，但数值与实验维度缺少原始数据与复现路径，暂不接受。"
  }
}
```

每个维度必须给出 `strengths`（至少一条）、`gaps`（至少一条）、`evidenceRefs`（指向 `SRC-*` 或 `RV-*`）。`evidenceRefs` 为空时，整体判定必须是 `insufficient_evidence`。

## 5. 判定规则

| `verdict` | 必要条件 |
|---|---|
| `accept` | 六维均 ≥ 3，且 `mathematics` ≥ 4。 |
| `minor_revision` | 无 0 分，缺口可在小修内补齐。 |
| `major_revision` | 存在 1 分，或关键维度缺少可复核证据。 |
| `reject` | 至少一个维度 ≤ 1，且硬错误无法通过修订修复。 |
| `insufficient_evidence` | 任一维度 `evidenceRefs` 为空，或材料不足以打分。 |

校验器会拒绝「accept 但数学 < 4」与「reject 但所有分数 > 1」的记录，防止判定与分数脱节。

## 6. 与 observer-method-gardener 的对应

observer 的 `EMPIRICAL_CLAIM_AUDIT.md` 第四节使用「维度 / 可肯定之处 / 主要缺口」三列表格，六维名称与本规范一一对应：

| observer 中文维度 | 本规范字段 |
|---|---|
| 数学 | `mathematics` |
| 物理建模 | `physicalModeling` |
| 数值与实验 | `numericsAndExperiment` |
| 跨学科 | `interdisciplinarity` |
| AI 使用 | `aiUse` |
| 交流与修订 | `communicationAndRevision` |
| 可肯定之处 | `strengths` |
| 主要缺口 | `gaps` |

observer 的原表只有定性描述，没有 0–4 分数。迁移时**不得凭空补分**：无法锚定分数的维度应写 `score: 1` 并在 `gaps` 说明「原表未给出可复核分数」，整体用 `insufficient_evidence`。

## 7. 使用流程

1. **先定位材料**：给每条批评配 `SRC-*` 或 `RV-*` 引用；没有引用的维度标 `evidenceRefs: []`。
2. **逐维打分**：按 0–4 锚点给分；每个分数写一条 `strengths` 与一条 `gaps`。
3. **交叉检查**：`accept` 是否满足分数门槛；`reject` 是否有 ≤ 1 的维度。
4. **给出处置**：`minor_revision` / `major_revision` / `reject` / `insufficient_evidence`。
5. **登记**：把分评写入审计文件，并在 `history` 记录时间与评阅人。

## 8. 边界

- 分评不是证据等级；一份 `accept` 的分评不能把材料提升为 `externally_validated`。
- 分评不是投票；六个维度不能简单平均成一个「总分」。
- 分评不是永久结论；材料修订后应重新分评，并保留旧版。
- 分评人必须披露与材料作者的关系。
