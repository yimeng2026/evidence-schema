# 五套现有格式的映射表

规范版本：1.0.0　·　机器可读：[`mappings/formats.json`](../mappings/formats.json)　·　Schema：[`schemas/format-mapping.schema.json`](../schemas/format-mapping.schema.json)

## 1. 映射原则

1. **不跨维映射**：来源层级不是证据等级；定性分评不是证明；快照哈希不是结论。
2. **保真度分级**：`exact`（名称与语义一致）、`approximate`（语义接近但需补字段）、`partial`（只覆盖一部分）、`orthogonal`（正交概念，不可互推）。
3. **不自动升级**：迁移只做字段对齐，不因为原格式写了 `verified` 就升级到 `externally_validated`。
4. **固定提交**：每个来源格式都登记完整 40 位提交；表格中的短提交只用于阅读。
5. **可复核**：每条映射都写 `note`，说明补了什么、没覆盖什么。

## 2. 总览

| 来源格式 | 仓库 | 固定提交 | 原生术语数 | 映射目标 | 保真度概览 |
|---|---|---|---|---|---|
| 五级科学证据量表 | `yimeng2026/garden-ecosystem` | `80aa4389c6f9ec0cf1eb8ad405dd168481baf7b0` | 5 | `evidence_level` | 5 条 `exact` |
| 证据分级（来源层级 + 证据类别） | `yimeng2026/frontier-breakthrough` | `c1b466efef8ef49abcd832d506606337c9237899` | 8 | `source_tier` / `evidence_level` / `attestation_kind` / `snapshot_field` | 4 `exact`、4 `approximate`、1 `partial` |
| 六维分评 | `yimeng2026/observer-method-gardener` | `08c9c83007cb189459a3598a68fa2069de22e803` | 8 | `dimension` | 8 `exact`、2 `partial` |
| SHA-256 证据快照 | `yimeng2026/garden-widgets` | `a90b162f9ac351e25f904a693c640f009fd4684f` | 7 | `snapshot_field` | 6 `exact`、2 `partial` |
| 八要素策略块 | `yimeng2026/PFE` | `eea60642e75a030326d67ecb93364b59907a8af5` | 8 | `policy_element` | 7 `exact`、1 `approximate` |

## 3. garden-ecosystem 五级量表

来源：`README.md`「科学证据的五个级别」；`src/garden_ecosystem/receipts.py` 的 `VerificationLevel` 与 `VerificationReceipt`。

| 原生术语 | 本规范对象 | 保真度 | 说明 |
|---|---|---|---|
| `generated` | `evidence_level = generated` | exact | 枚举名与顺序一致。 |
| `executed` | `evidence_level = executed` | exact | 枚举名与顺序一致。 |
| `machine_checked` | `evidence_level = machine_checked` | exact | 原实现要求 `attested` 或显式 `mock`；本规范写成 schema 门槛。 |
| `numerically_reproduced` | `evidence_level = numerically_reproduced` | exact | 本规范额外要求输入/输出哈希与容差。 |
| `externally_validated` | `evidence_level = externally_validated` | exact | 本规范额外要求独立方、来源与范围说明。 |
| `VerificationReceipt.attested` / `mock` | `attestation.kind = external_attestation` 或 `self_computed_example` | approximate | 布尔值合并为枚举；`mock` 最高只能支撑 `executed`。 |

**关键差异**：原实现允许 `mock=True` 的 `machine_checked` 回执用于演示；本规范规定 `mock` 或 `self_computed_example` 不得支撑真实结论，且 `synthetic=true` 必须显式标注。

## 4. frontier-breakthrough 证据分级

来源：`data/projects.json` 的 `evidenceTier`；`contracts/frontier-evidence.schema.json` 的 `evidenceClass` 与 `status`。

| 原生术语 | 本规范对象 | 保真度 | 说明 |
|---|---|---|---|
| `evidenceTier: official_artifact` | `source_tier = official_artifact` | exact | 来源层级，不是证据等级。 |
| `evidenceTier: peer_reviewed` | `source_tier = peer_reviewed` | exact | 同行评议存在不等于结果被独立复现。 |
| `evidenceTier: preprint` | `source_tier = preprint` | exact | 预印本不是负面标签，也不是验证。 |
| `evidenceTier: watch` | `source_tier = watch` | exact | 观察项，只登记来源。 |
| `evidenceClass: known_answer_reproduction` | `evidence_level = numerically_reproduced` | approximate | 仍需输入/输出哈希、环境与容差。 |
| `evidenceClass: cross_database_check` | `evidence_level = numerically_reproduced` | approximate | 需固定数据库版本、查询与结果哈希。 |
| `evidenceClass: local_recomputation` | `evidence_level = executed` | approximate | 本地重算首先是 `executed`。 |
| `status: verified` | `attestation.kind = machine_receipt` | approximate | 原契约的 `verified` 只指记录所述的指定复核。 |
| `snapshotFiles[]` | `sources[].locator` | partial | 原字段只有路径；本规范要求同时登记 `sha256`。 |

**关键差异**：`evidenceTier` 与 `evidenceClass` 是**两个维度**。前者描述来源类型，后者描述复核方式；都不能直接当作五级证据等级。迁移时先写 `sources[].tier`，再单独判定 `level`。

## 5. observer-method-gardener 六维分评

来源：`README.md`；`EMPIRICAL_CLAIM_AUDIT.md` 第四节。

| 原生术语 | 本规范对象 | 保真度 | 说明 |
|---|---|---|---|
| 数学 | `dimension = mathematics` | exact | 维度名一一对应。 |
| 物理建模 | `dimension = physicalModeling` | exact | 维度名一一对应。 |
| 数值与实验 | `dimension = numericsAndExperiment` | exact | 维度名一一对应。 |
| 跨学科 | `dimension = interdisciplinarity` | exact | 维度名一一对应。 |
| AI 使用 | `dimension = aiUse` | exact | 维度名一一对应。 |
| 交流与修订 | `dimension = communicationAndRevision` | exact | 维度名一一对应。 |
| 可肯定之处 | `strengths` | exact | 表格列直接对应。 |
| 主要缺口 | `gaps` | exact | 表格列直接对应。 |
| 仅定性表格、无 0–4 分数 | `score` | partial | 迁移时不得凭空补分。 |
| 复现立项 | `nextAction` | partial | 立项不等于已执行。 |

**关键差异**：observer 原表没有数值分数。本规范补上 0–4 锚点，但迁移时无法锚定的维度应标 `score: 1` 并用 `insufficient_evidence`，不能把「可肯定之处」直接换算成高分。

## 6. garden-widgets SHA-256 快照

来源：`snapshots/law-packages.json`；`snapshots/validation-records.json`；`schemas/law-package.schema.json`。

| 原生术语 | 本规范对象 | 保真度 | 说明 |
|---|---|---|---|
| `snapshot.generatedAt` | `generatedAt` | exact | 字段名与语义一致。 |
| `snapshot.source` | `source` | exact | 字段名与语义一致。 |
| `snapshot.payloadSha256` | `payloadSha256` | exact | 本规范明确 JCS；原实现未声明规范化算法，迁移必须重算。 |
| `snapshot.note` | `note` | exact | 字段名与语义一致。 |
| `sources[].sha256` | `sources[].sha256` | exact | 来源级哈希。 |
| `records[].sha256` | `records[].sha256` | exact | 文件级哈希；本规范要求 `bytes` 与 `mediaType`。 |
| `snapshots/history/` | `supersedes` | partial | 原实现靠目录约定；本规范要求显式替代链。 |
| `validations[].level`（自由字符串） | `validation.level` | partial | 原字段不是五级量表，只能作验证类型标签。 |

**关键差异**：原实现没有声明 `payloadSha256` 的规范化算法。迁移到本规范时必须按 JCS 重算，不能直接复制旧哈希。

## 7. PFE 八要素策略块

来源：`docs/qianjie-garden-pattern.md` 1.2；`scripts/internal_strategy_engine.py`。

| 原生术语 | 本规范对象 | 保真度 | 说明 |
|---|---|---|---|
| 问题 | `problem` | exact | 字段名一一对应。 |
| 策略 | `strategy` | exact | 字段名一一对应。 |
| 引理需求 | `lemmas` | exact | 字段名一一对应。 |
| 策略需求 | `tactics` | exact | 字段名一一对应。 |
| 置信度（1–10 或 ★/5） | `confidence`（0..1） | approximate | 十分制 ÷10，五星制 ÷5。 |
| 数值验证 | `numericalVerification` | exact | 未执行必须显式写 `未执行`。 |
| 已知结果 | `knownResults` | exact | 字段名一一对应。 |
| PFE PIPELINE | `pipelineTarget` | exact | 字段名一一对应。 |

**关键差异**：原实现允许 1–10 或 0–1 两种置信度；本规范统一为 0..1，并要求 `confidenceScale: "0..1"`。

## 8. 迁移检查清单

- [ ] 每个来源格式都登记了完整 40 位提交。
- [ ] `evidenceTier` 只写入 `sources[].tier`，没有写成 `level`。
- [ ] `status: verified` 没有被翻译成 `externally_validated`。
- [ ] 快照迁移时按 JCS 重算了 `payloadSha256`。
- [ ] 六维迁移时没有凭空补分。
- [ ] 策略块迁移时统一了置信度口径。
- [ ] 每条映射都有 `note`，说明补了什么、没覆盖什么。

## 9. 禁止映射

| 禁止 | 原因 |
|---|---|
| `evidenceTier = peer_reviewed` → `level = externally_validated` | 来源层级不是独立验证。 |
| `status = verified` → `level = externally_validated` | 原契约只覆盖指定复核。 |
| `validations[].level` → 五级量表 | 原字段是自由字符串。 |
| 六维「可肯定之处」→ `score = 4` | 没有锚定分数。 |
| `snapshot.payloadSha256` 直接复制 | 规范化算法可能不同。 |
| 策略块 `confidence` 直接当证据等级 | 计划不是结果。 |
