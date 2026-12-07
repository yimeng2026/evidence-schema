# SVA 现审 #4：深度内含子精选集上「DL vs 位置基线」的决定性对照

**数据**：Barbosa 等 PLoS ONE 补充材料 **s005**（CC-BY 4.0，作者发布的变体级分数）。
`splicing_pathogenic_manual_curation/pathogenic.vcf.gz`（人工 curated 深区剪接致病）vs `benign.vcf.gz`（gnomAD 常见对照）。
本审计解析 **240 致病 / 242 对照**（致病侧 2 条未能从 CSQ 提取 HGVS 偏移，已排除）。
**不运行任何模型权重**；基线与指标全部由本审计重算。

**关键解析口径**（已固定在脚本注释中）：SpliceAI 族 INFO 值为竖线复合字段（`A|GENE|AL|DL|AG|DG|pos…`），
本审计只取带小数点的分数 token 并取最大值，显式排除整数的「位移位置」字段——首轮误按逗号切分曾导致 SpliceAI/CI-SpliceAI/PDIVAS 被静默丢弃，已修正后重跑。

**分类与基线**：从 CSQ 的 HGVS `c.+/-N` 提取偏移（免坐标装配，规避 GRCh37/38 陷阱）；
位置基线 **B1 = −|offset|**（仅知道变异离最近剪接位点多远）。本集偏移范围 12–1402，按设计全部 >10，即不含经典位点。

## 一、主结果（AUC，含并列值秩；Δ 为配对 bootstrap 1000 次 vs B1）

| 预测器 | n | AUC | 相对位置基线 |
|---|---|---|---|
| PDIVAS | 455 | 0.9751 | 见 §二 |
| ConSpliceML | 450 | 0.9683 | 见 §二 |
| SpliceAI | 456 | 0.9609 | 见 §二 |
| CI-SpliceAI | 482 | 0.9355 | 见 §二 |
| SpliceAI_custom | 481 | 0.9227 | 见 §二 |
| AbSplice_DNA | 413 | 0.9119 | 见 §二 |
| SQUIRLS_SCORE | 482 | 0.8542 | 见 §二 |
| TraP | 456 | 0.7577 | 见 §二 |
| ConSplice | 476 | 0.6884 | 见 §二 |
| fathmmMKL | 456 | 0.6844 | 见 §二 |
| ReMM | 482 | 0.64 | 见 §二 |
| linsight_g | 478 | 0.6314 | 见 §二 |
| Eigen | 366 | 0.6296 | 见 §二 |
| phyloP | 479 | 0.6066 | 见 §二 |
| DANN | 456 | 0.5812 | 见 §二 |
| CAPICE | 456 | 0.5694 | 见 §二 |
| SiPhy | 375 | 0.5681 | 见 §二 |
| GERP | 482 | 0.565 | 见 §二 |
| SPiP | 482 | 0.5122 | 见 §二 |
| phastCons | 479 | 0.5203 | 见 §二 |
| **B1 位置基线** | 482 | **0.6021** | 参照 |

## 二、分层判定（本审计的核心结论）

- **专用剪接模型的真实增量成立（CONFIRMED）**：PDIVAS 0.975（Δ+0.373）、ConSpliceML 0.968、
  SpliceAI 0.961（Δ+0.359，95%CI 0.301–0.408，单侧 p=0.001）、CI-SpliceAI 0.935、AbSplice_DNA 0.912、
  SQUIRLS 0.854、TraP 0.758 —— 在**完全排除经典位点**的深区集上仍显著超越位置基线。
- **通用功能/保守性预测器无增益（NULL vs baseline）**：ReMM 0.640（p=0.127）、linsight_g 0.631（p=0.254）、
  phyloP 0.607（p=0.495）、DANN 0.581、CAPICE 0.569、SiPhy 0.568、GERP 0.565、SPiP 0.517；
  **phastCons 0.520 显著劣于位置基线**（Δ−0.082，95%CI −0.157~−0.013）。
- 可审计含义：任何「非编码/深度内含子变异功能效应」宣称，若未对照 **到最近剪接位点的距离**，其增益不可信；
  而 SpliceAI 类模型的优势并非位置富集的伪影（与本审计 #2 结论一致，且在更大、更干净的 curated 集上复现）。

## 三、与既往各案的关系
- #1（先验断崖）：深区 π≈0.004 → 本集的 curated 性质意味着阳性经过严格筛选，外推到未筛选深区需谨慎（见局限）。
- #2（剔除经典位点后 DL vs 位置）：n=1,316 的 CI-SpliceAI 对比集上 SpliceAI Δ+0.182；本案在独立数据、独立标注上给出同向且更大的 Δ+0.359。
- #3（星级敏感性）：本案不依赖 ClinVar 星级，作为交叉验证。

## 四、证据等级与可复现性
- evidence_tier：**numerically_reproduced** —— AUC/CI 全部由本审计从作者发布的变体级分数重算，非转述论文数字。
- 复现：`sva_case4_deep.py`（依赖 numpy；输入 s005 两个 .vcf.gz，来源见 `DATA_MANIFEST.md`）→ `results/sva_case4_deep_results.json`。
- 数据许可：PLoS ONE CC-BY 4.0 补充材料；ClinVar public domain；标签为作者人工 curated，非本审计标注。

## 五、局限（自陈）
1. 样本量有限（240+242），且阳性为人工 curated（富集了证据充分者），真实世界深区变异的可检出性更低。
2. 复合字段取值口径（取最大分数 token）对少数键可能不最优；已在脚本中固定并披露。
3. gnomAD AF 类键在本集呈 AUC<0.5（方向反转，致病侧罕见），符合集的设计，不作为预测器性能解读。

## 六、发布
本系列整体报告存档于 Zenodo：10.5281/zenodo.24940148（concept 10.5281/zenodo.24940147）。
