# VEA 现审 #4：指标层独立重算复现（升档 numerically_reproduced）

## 做了什么
下载 ProteinGym v1.3 **官方逐 assay 打分**（`zero_shot_substitutions_scores.zip` 1822.5 MB，217 文件、95 模型列）与**原始标签**（`DMS_ProteinGym_substitutions.zip` 41 MB），用本审计自行实现的 Spearman（含并列值秩处理）**重算逐 assay 指标**，与官方公布值对账。

## 复现保真度（50 组 = 10 assay × 5–6 模型）
| 统计 | 值 |
|---|---|
| \|Δ\| mean / median / p95 / max | **0.000236 / 0.000255 / 0.000450 / 0.000470** |
| \|Δ\|<1e-3 比例 | **1.000**（<1e-2 亦 1.000） |
| 按模型 \|Δ\| 中位 | Site_Independent 0.00032；GEMME 0.00027；EVE_single 0.00027；ESM2_650M 0.00018；TranceptEVE_L 0.00026 |

最大偏差 ≈ 官方三位小数舍入的半个单位 → **官方榜单的指标计算可被第三方独立重算复现**（判据 REPRODUCED_WITHIN_ROUNDING）。

## 端到端自算基线（不经任何模型推理）
以 NCBI **BLOSUM62** 替换矩阵作为简单基线，由本审计自行打分 24 个 assay：
- Spearman：等权 **0.1794**｜样本量加权 0.1903｜中位 0.1810；rho>0 比例 **100%**；解析 z≥1.96 比例 **96%**
- 同集合官方 Site-Independent mean = 0.3615 → 简单矩阵基线低 **−0.182**（为 SiteRM/RSALOR 谱系讨论提供定量下界参照）
- **实测 ROC**（非双正态近似）在 FPR≈5% 工作点：**PPV 中位 0.177｜NRR 中位 5.3**（队列内"有害"先验中位 0.440）

## 定档与不声称
- 指标层：**numerically_reproduced**；BLOSUM62 基线为端到端自算。
- **不声称**复现模型输出本身（未重跑 ESM/EVE/GEMME 等推理）。
- 引用官方聚合数字仍标 machine_checked。

## 复现
```bash
python vea_reproduce.py     # 自算 Spearman 与官方对账（VEA_RN/VEA_MAXN 可调）
python vea_recompute.py     # BLOSUM62 端到端 + 实测 ROC PPV/NRR
```
数据：ProteinGym v1.3 官方 zip（marks.hms.harvard.edu）；BLOSUM62（NCBI）。
