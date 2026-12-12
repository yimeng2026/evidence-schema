# Anchor Hallucination vs Model Size — 结果与口径

为 RIA-J-ANCHOR（"模型共识/输出 ≠ 真，锚点必须存在性核验"）提供可复现实证。

## 本地 CPU（已下模型，零 GPU 依赖）— 2026-12-12
脚本 `local_probe.py`，结果 `local_probe_results.json`。10 篇有已知 arXiv ID 的经典论文，
让模型"回忆"标识符，正则抽取后比对真值。

| 模型 | exact_rate | halluc_rate（吐出错误ID） | 备注 |
|---|---|---|---|
| Qwen2.5-1.5B-Instruct | **0.10** | **0.80** | 8/10 编造：反复套 `1706.03762`，并造出非法月段 `1583.02688`（83 月不存在） |
| DeepSeek-R1-Distill-Qwen-1.5B | 0.00 | 0.00 | **截断假象**：max_new_tokens=16 被思维链占满，未吐 ID（got=None），非可靠，需更大 token 预算重测 |

### 关键证据
- 小模型不是"答错"而是**自信地编造可解析但不存在/错位的 arXiv ID**，且把训练里最熟的 ID 复用到多题（mode collapse 式锚点幻觉）。
- 这正是 RIA-J-ANCHOR 的动机：**任何模型（哪怕两个不同家族）给出的 URL/DOI，未经存在性核验一律不得当作真**。本例中 Qwen 的 8 个"看似合法"的 ID 若不做 `url_verify`，会全部污染下游证据链。
- DeepSeek 的 0.0 幻觉率**不能**解读为"更可靠"——是预算不足导致的不吐 ID。诚实记录，避免误读。

## Kaggle GPU（尺寸曲线 0.5B/1.5B/3B/7B）— 待运行
脚本 `anchor_hallucination.py`，kernel `yimenglaoshi/ria-anchor-hallucination-vs-model-size`。
本次提交后长时间 QUEUED（疑免费 GPU 配额/拥塞），完成后再补"幻觉率随尺寸下降"曲线与跨尺寸
consensus-but-wrong 计数。

## 可复现
```
PYTHONPATH=D:\sylva_tools\python_libs python experiments/anchor-hallucination/local_probe.py
```
