# 11 · 断点登记表（Incompleteness Breakpoints Registry）

把「某条统一/推导断言在哪里悄悄断裂」登记为**可核对记录**，作为本仓继五级量表、第 8 号 SID 规范之后的第 11 项治理产物。数据实例见 [`../registry/incompleteness-breakpoints.json`](../registry/incompleteness-breakpoints.json)。

## 1. 一条断言的采纳判据
沿用 SID / 《Who, What, Where, When, Why》：**写不出"必然失败句"，就不许进入 Metric（推导）档**。每条记录字段：

| 字段 | 含义 |
|---|---|
| `claim` | 被登记的原话主张 |
| `claimed_class` → `correct_class` | 声称的本体类 vs 经核查应属类 |
| `file` + `ref_lines` | 可复核位置 |
| `free_parameters` | 该"推导"实际依赖的自由参数（拟合来源） |
| `must_fail_sentence` | 该主张若成立则必为真、但可被证伪的一句 |
| `verdict` | `Suspended` / `Circular-Pending` / `Overclaim` / `Misplaced` / `Reconciled` |
| `level` | 五级量表中的真实落点（**不得越级**） |

## 2. 三条硬规则（贡献者必须遵守）
1. **降档不删除**：核查发现某"推导"其实是带自由参数的拟合 → 改标 *Indicator*，显式列 `free_parameters`，**不删原结论**，只取消"第一性/定理/必然"的措辞。
2. **背景假设清单 / Circular‑Pending**：凡"从 A 推出 A 中已含之物"（如从含 $g$ 的定义推出 $g$），或"用预设连续背景的定理论证连续涌现"，一律判 `Circular-Pending`，直到给出不含结论对象的纯前置构造。
3. **去自相关**：凡称"独立验证/交叉验证"，所用参数必须来自**另一数据集**的确定过程；若复用了被验证命题自身的拟合参数，改标"同一拟合的复述"，不得计入证据强度。

## 3. `machine_checked` 边界（重申 SID 命题四）
登记为 `numerically_reproduced` 只说明**单点数值可重算**，不等于 `externally_validated`。升 `externally_validated` 必须有**外部收讫人 + 命名残差**，且永不自动跳级。

## 4. 首批已登记断点（TOE‑SYLVA framework/，2026‑12‑03 复核）
| id | 断言 | 应属类 | 判定 | 位置 |
|---|---|---|---|---|
| BP‑alpha‑137 | α=1/137 是第一性推导 | Indicator | Reconciled（463↔1258 已更正） | 16:463,490,1258 |
| BP‑g2‑not‑independent | g−2 是独立验证 | Indicator | Circular‑Pending（γ 复用） | 16:173,591,1224 |
| BP‑emergent‑metric‑circular | g 背景无关涌现 | Indicator(类比) | Circular‑Pending | 11:122,133,135,141 |
| BP‑lorentz‑necessity | 必然洛伦兹签名 | Indicator | Overclaim（至多共形类） | 11:208 |
| BP‑unity‑theorem‑is‑a‑table | 五维统一"定理" | Normative | Overclaim（词表非证明） | master:112 |
| BP‑A4‑duality‑unconstructed | 任意层三对偶 | Normative | Suspended（无构造） | master:105 |
| BP‑gut‑borrowed | SUSY 耦合交汇=本框架推论 | 外部引用 | Misplaced | master:189 |

> 本登记表遵循原文规矩：**Under Suspicion**。任何一条 `must_fail_sentence` 被反证，即从"断点"降级为"审计误读"，登记为 `Reconciled` 并留痕。裁决权交读者。
