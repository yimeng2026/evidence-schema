# PDIA run 1 结果（判据冻结后的第一次运行）

**材料**：Nature 文章页可见部分（摘要、图注/扩展数据图注、Data/Code availability、参考文献、审稿信息）。
正文 Results/Discussion 为订阅内容，本次不可见。SI（28 MB）正在获取，到手后重跑 H1/H3。

## 裁决总览
| 判据 | 裁决 | 一句话原因 |
|---|---|---|
| H1 命中率分母 | **INSUFFICIENT** | 四类任务里只有 ADH 的漏斗在可见材料中完整；GFP/PETase/H 蛋白缺最早一级 |
| H2 循环监督 | **INSUFFICIENT（永久）** | 训练语料不公开，第三方无法核验标注与评测的来源关系；**不得判 KILL** |
| H3 新颖性可复算 | **INSUFFICIENT** | 三要素齐备且参照库公开（UniRef100、<60% identity、pLDDT>80/PAE<7、Foldseek），但缺设计序列清单，无法实算 novel 占比 |
| H4 匹配零/检索基线 | **not_tested** | 可见材料无打乱序列或检索近邻对照；按判据**只记未测，不判负** |
| H5 机制性反证 | **not_tested** | 发色团残基实验仅见于校方报道，一手可见材料未出现 ⇒ `secondary_only` |

## 这次运行证明了什么、没证明什么
**证明了**：作者把「命中率事实」与「效应量宣称」**分开写**（摘要原文分别是
「experimentally observed the intended function in each case」与「increased product titre by 1.7-fold」），
没有触发 H1 的 KILL 条件；四类任务的筛选分母大部分可核对（ADH 最完整：2,500 → 1,639 → 1,000 → 8 → 5）。

**没有证明**：任何「宣称成立」的结论。五个判据没有一个拿到 PASS。

**按 §2 裁决规则**：出现 `INSUFFICIENT` ⇒ 维持当前等级、**不得上调**。
所以 registry 里 `RP-PINAL-2026` 停在 `machine_checked`，不是更高档。

## 一条值得留下的纪律
H3 的三要素其实**已经齐备**（参照库、阈值、方法都公开），很容易顺手判成 PASS。
但冻结的判据要求 PASS 必须包含「第三方实际复算出 novel 占比」，缺清单就只能 `INSUFFICIENT`。
**判据写严一点，就少一次事后翻供。**

## 数据
`data/pdia_run1.json`：逐判据的裁决、原文引句、漏斗表与缺失级别。
