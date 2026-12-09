# PDIA 预注册判据：运行前的数据可得性说明（不改判据）

**本文件不修改任何判据。** `docs/34-pdia-preregistration.md` 的 H1-H5 在写就时即冻结，
不得因后续发现而改动；本档案只记录"哪些判据在现有可得材料下能走到哪一步"。

## 一手材料已可见的内容（2026-12-09 抓取）
来源：Nature 文章页（订阅预览，可见摘要、图注/扩展数据图注、Data/Code availability、参考文献、审稿信息）。

## 对五条判据的可执行性影响
| 判据 | 现有材料下的位置 |
|---|---|
| H1 命中率分母 | **可评估**：四类任务的漏斗数字在图注中可见（GFP 29；PETase 2,416→94→1；ADH 2,500→1,639→1,000→8→5；H 蛋白 20→14→5）。效应量的重复数/误差仍缺。 |
| H2 文本配对循环监督 | **只能 `INSUFFICIENT`**：作者明确 "these full-scale training resources were provided only under confidential access ... will not be publicly released in full"。标注生成模型与评测器（ProTrek）的来源关系无法由第三方核验。按预注册规则，数据不可得 ⇒ 不得判 KILL。 |
| H3 结构新颖性可复算 | **可评估（偏正面）**：参照库 **UniRef100**（公开）、阈值 **< 60% sequence identity to known homologs**、结构置信 **ESMFold pLDDT > 80、PAE < 7**、对齐用 **Foldseek**。三要素齐备且原则上可由第三方复算。 |
| H4 匹配零 + 检索基线 | **待判**：可见材料中未见打乱序列对照或"检索天然近邻"对照；若正文/SI 亦无，记 `not_tested`（**不判负**）。 |
| H5 机制性反证 | **未定**：校方报道提到"改变发色团关键残基后荧光消失"，但该描述在可见一手材料中未出现（`chromophore` 仅见于参考文献标题）。降级为 `secondary_only`，待正文/SI 核对。 |

## 一个应当记入方法论的观察
「训练语料不公开」这件事**同时**是：
- **合规上的合理决定**（作者给出 dual-use 生物安全理由，且说明 AFDB 不含病毒蛋白组）；
- **审计上的硬边界**（它使 H2 类判据永久 `unmeasurable`）。
两者不矛盾。**审计不能因为"做不到"就把对方的安全取舍判为缺陷**；但必须把由此产生的结论上限写明——
这正是把 H2 记为 `INSUFFICIENT` 而不是 `KILL` 的理由。

## 另一个正面项
Nature 写明 **"Peer reviewer reports are available"** —— 审稿报告公开，属于第三方可核验的一手材料，
可作为 H2/H4 的补充证据来源（作者与审稿人关于评测口径的往来）。
