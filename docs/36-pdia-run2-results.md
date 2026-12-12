# PDIA run 2 结果（SI 到手后重跑；判据未改动）

**材料**：`41586_2026_11205_MOESM1_ESM.pdf`（36 页，抽取 108,199 字符，字节数校验 27,961,371）。
判据文件 `docs/34-pdia-preregistration.md` **未作任何修改**；本文件只是按它执行。

## 裁决
| 判据 | run 1 | run 2 | 变化原因 |
|---|---|---|---|
| H1 命中率分母 | INSUFFICIENT | **INSUFFICIENT** | 漏斗大幅补全，但 `N_prompt` 在 SI 全文检索中仍不存在（`per prompt`、`K = 50` 均 0 命中）。**没有因为数据变多就放宽判据。** |
| H2 循环监督 | INSUFFICIENT | **PASS**（带 `metric_entangled`） | SI p6 作者原文披露：训练多样性主要来自 **ProTrek-based retrieval**，而 alignment 子指标又用 **ProTrek score**；同时湿实验构成**独立通道且分开报告** ⇒ 满足 PASS 的字面要求，但匹配度指标属指标内部证据 |
| H3 新颖性可复算 | INSUFFICIENT | **PASS** | 给出可直跑命令与阈值：`mmseqs easy-search … uniref100`，**identity < 0.3 为 sequence-novel**；`foldseek easy-search … pdb`，**TM-score < 0.5 为 structurally novel**；Table 6 逐个列出已验证设计的同一性 |
| H4 匹配零/检索基线 | not_tested | **not_tested** | `shuffled / scrambled / random sequence` 全 0 命中；`baseline` 指竞品模型 ProDVa（作者自述其晚约九个月） |
| H5 机制性反证 | not_tested | **not_tested（并推翻我方旧记录）** | `loss of fluorescence / no fluorescence / without the TYG` 全 0 命中。一手材料给的是**反向操作**：TYG 用 PyMOL **人工嫁接**后才发光（pinalGFP-g），作者写明「complementing the autonomous design」 |

## 三条必须写下的更正
1. **registry 里「机制性反证」这条优点是我从校方报道继承的，一手不支持** → 已降级。
   这是本轮第三次栽在同一处（拿二手解读当一手证据）。
2. **「15 选 11」不是二手错误**：SI 里确有第二条路线（1,000 生成池 → 15 选 → 11 可溶 → 1 活性，人工嫁接）。
   我上一轮把它登记成"公开解读的错"，**那条断言本身是错的**，已撤回。
3. **两个阈值角色不同**：`< 60% identity` 是候选筛选的发散度门槛；`< 30% identity vs UniRef100` 才是新颖性定义。
   run 1 我把前者当成了后者。

## 新暴露的判据空白（建议 H6）
成功案例中最亮眼的 GFP 结果来自**人工嫁接**，而纯自主设计是 29 选 1。
现有五条判据都不覆盖「**人工干预成分在成功案例中的占比**」——引用方极易把嫁接结果读成模型能力。
建议新增 H6：要求按路线分别报告漏斗，并禁止跨路线合并命中率。

## 结论
无 KILL；H2/H3 达 PASS（H2 带旗标）；H1/H4/H5 为数据缺口。
按 §2，registry 中 `RP-PINAL-2026` **维持 `machine_checked`，不上调**。
