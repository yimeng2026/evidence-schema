# VEA 现审 #1：ProteinGym "榜首=最优" 是指标选择伪影

**对象**：ProteinGym v1.3 零样本替换基准（217 DMS assays / ~2.7M 错义变异 / 97 模型），官方逐 assay 性能表。
**方法**（RIA 核心四硬规则，零 GPU）：强制基线 / 匹配随机零(SD0=1/√(n−1)) / 指标权重敏感性 / 整数 KILL。工具 `vea_audit.py`（selftest PASS）。

## 发现
1. **榜首随指标翻转**：Spearman / AUC / MCC 榜首 = `AIDO Protein-RAG (16B)`；**NDCG 与 Top_recall 榜首 = `S3F-MSA`**。
2. **排名稳定性由指标决定**：Spearman↔NDCG Kendall τ=**0.663**，**43/97 模型位移≥10 名**；Spearman↔Top_recall τ=0.774（29 个）；而 Spearman↔AUC τ=0.969、↔MCC τ=0.961（0 位移）。
3. **超基线成立**：头部模型对 `Site-Independent` 平均超额 **+0.120~+0.173**，214–217/217 assay 稳健（z≥1.96）→ SURVIVES。
4. **聚合口径**：DMS↔UniProt τ=0.973，但均值口径 ≠ 官方分层聚合，引用须注明。

## 裁决
- "榜首=最优"：**OVERCLAIM**（换指标即换冠军）。
- "超越统计共进化基线"：**SUPPORTED（该轴）**，但须与 SiteRM/RSALOR 等"经典方法几乎够用"的反方证据并置，且不等于临床可用。
- 必然失败句已写入 registry。

## 局限（诚实）
- 解析零假设变异独立；DMS 内变异共享蛋白结构，可能轻度反保守 → 升 `numerically_reproduced` 需逐 assay 置换。
- 未重跑模型打分（用官方性能表）→ 封顶 `machine_checked`。
- 未做临床基率 PPV（下一步：ClinVar 按基因 prevalence 重算 PPV/NRR）。

## 复现
```bash
python vea_audit.py --selftest   # PASS
python vea_audit.py              # 97 模型×217 assays 全表 + 翻转诊断
```
数据：OpenProteinAI/ProteinGym `benchmarks/DMS_zero_shot/substitutions/*_DMS_level.csv` + `reference_files/DMS_substitutions.csv`。
