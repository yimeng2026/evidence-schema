# SVA 现审 #2：剔除经典位点后，DL 剪接预测器的优势还剩多少

**数据**：CI-SpliceAI 官方对比仓 `predictions.csv`（1,316 变异，**CC-BY 4.0**，含 SpliceAI / CI-SpliceAI / SQUIRLS / MMSplice / MaxEntScan 的**变体级分数**）。分类直接解析 ID 中 HGVS `c.` 偏移（**规避 GRCh37 基准 vs GRCh38 注释的坐标陷阱**）。指标：本审计自行实现的秩相关 AUC（含并列值处理）、实测 ROC 工作点(FPR≈5%) PPV/NRR、配对 bootstrap 1000 次。

**类别构成**：canonical(±1–2) 290｜proximal(3–10) 254｜deep_intronic(>10) 148｜exonic/other 624

## 一、主检验：DL vs 位置基线（剔除经典位点）
| 预测器 | 非经典子集 AUC | ΔAUC vs B1（95%CI，单侧 p） |
|---|---|---|
| SpliceAI | 0.948 | **+0.182（0.136–0.229，p=0.001）** |
| CI-SpliceAI | 0.951 | **+0.181（0.133–0.229，p=0.001）** |
| B1 位置基线 | 0.768 | — |

→ **"DL 的优势只是位置富集"这一说法被本审计自身否证（REJECTED）**。诚实结论：位置单独已达 0.768，DL 在其上再加 0.18，**两者都应报告**，只报其一是误导。

## 二、分类别性能与 PPV（同一 FPR≈5% 工作点）
| 类别 | π(基准) | SpliceAI AUC | CI-SpliceAI | SQUIRLS | MMSplice | B1 | PPV(基准) |
|---|---|---|---|---|---|---|---|
| canonical | 0.986 | 0.754 | 0.806 | **0.358** | 0.680 | 0.434 | 0.994 |
| proximal | 0.655 | 0.931 | 0.922 | 0.824 | 0.906 | 0.662 | 0.959 |
| deep_intronic | 0.223 | 0.945 | 0.973 | 0.895 | 0.861 | 0.594 | 0.806 |
| 全部 | 0.518 | 0.964 | 0.968 | 0.912 | 0.932 | 0.892 | 0.947 |

## 三、基准先验 vs 真实先验（第二案↔第一案闭环）
真实 ClinVar 先验：全体内含子 **0.098**、近端 **0.023**、深度内含子 **0.004**。
把 SpliceAI 在深度内含子的实测工作点（TPR/FPR）搬到真实先验：
**PPV 由 0.806（基准 π=0.223）塌到 0.055（π=0.004），NRR ≈ 18**。
→ 基准（阳性率被人工配平至 0.518）上的 PPV/AUC **不可迁移**到真实筛查场景。

## 四、AUC 在高先验类内退化（BENCHMARK_LIMITATION）
canonical 类 π=0.986 时：SpliceAI 0.754、CI-SpliceAI 0.806，而 **SQUIRLS 0.358（低于随机）**、MES_VEP 0.415；但各类 PPV 均≈0.99。
→ **类内 AUC 在 π→1 时塌缩且不可跨类比较**；报告必须同时给出类别先验与工作点 PPV/NRR。

## 局限
- 经典二核苷酸仍以 HGVS 偏移 ±1–2 代理，序列级 GT/AG 校验需参考基因组（下一步）。
- 仅 CI-SpliceAI 基准（1,316）；SPiP(99,601)/Barbosa(53,600、242+242)/Riepe(213) 尚未纳入（其变体级分数需自行运行工具或取作者发布文件）。
- MES_Sliding 方向按原值使用（整体 AUC 0.530），其符号语义未由作者文档确认，已标注存疑。

## 复现
```bash
python sva_case2.py    # 官方变体级分数 → 自算 AUC/CI/PPV → sva_case2_results.json
python sva_audit.py    # 第一案：GENCODE × ClinVar 先验与位置基线
```
数据许可：CI-SpliceAI__Comparison = CC-BY 4.0；GENCODE/ClinVar 公开。本审计不运行任何模型权重。
