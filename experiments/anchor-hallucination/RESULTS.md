# Anchor Hallucination vs Model Size — 结果与口径

为 RIA-J-ANCHOR（"模型共识/输出 ≠ 真，锚点必须存在性核验"）提供可复现实证。

## 本地 CPU 尺寸曲线 — 2026-12-12（`local_probe2.py` → `local_probe2_results.json`）
10 篇有已知 arXiv ID 的经典论文，让模型回忆标识符，正则抽取后比对真值。
Qwen 用 16-token 直答；DeepSeek-R1 用 256-token（让思维链跑完）。

| 模型 | 预算 | exact_rate | halluc_rate(吐错ID) | no_id_rate | 用时 |
|---|---|---|---|---|---|
| Qwen2.5-0.5B-Instruct | 16 | 0.10 | **0.90** | 0.0 | 8.9s |
| Qwen2.5-1.5B-Instruct | 16 | 0.10 | 0.80 | 0.1 | 24.7s |
| DeepSeek-R1-Distill-Qwen-1.5B | 256 | 0.10 | **0.90** | 0.0 | 400s |

### 关键发现
1. **锚点幻觉极高**：三个模型 exact 仅 0.10，且都只对 "Attention Is All You Need"(1706.03762) 命中——
   那是最高被引、最易被记住的一篇；其余论文全部坍缩到该 ID 或编造。
2. **共识 ≠ 真（核心）**：0.5B 与 1.5B 在 **5/10 篇上输出完全相同的错误 ID**（`consensus_but_wrong=5`）。
   两个不同尺寸模型"一致"却一起错——直接证伪"多模型共识即可信"的偷懒做法。
3. **截断假象已修正**：首轮 DeepSeek-R1 在 16-token 下 no_id=1.0、halluc=0.0，是思维链被截断的假象；
   给到 256-token 后真实 halluc=0.90。诚实记录修正过程，避免误读"R1 更可靠"。
4. **非法 ID**：模型会造出 `1583.02688`（"83 月"不存在）等格式合法但语义非法的 arXiv ID——
   仅靠正则/格式校验拦不住，必须做存在性核验（`url_verify`）。

### 结论
> 任何模型（哪怕两个不同家族/尺寸一致）给出的 URL/DOI，未经存在性核验一律不得当真。
> 这正是 RIA-J-ANCHOR 与双模型共识提取层（`tools/claim_extract.py`）的设计动机，本实验给出量化证据。

## 本地 Arc GPU（OpenVINO）尺寸曲线 — 2026-12-12（`local_probe_ov.py` → `local_probe_ov_results.json`）
隔离环境 `D:\ov_env`（transformers 4.49 + optimum-intel，绕开主链 transformers 5.27 冲突），
`OVModelForCausalLM(device="GPU")` 跑 Intel Arc 130T（int8 权重压缩）。

| 模型 | exact_rate | halluc_rate | no_id_rate | 失败模式 |
|---|---|---|---|---|
| Qwen2.5-0.5B | 0.10 | 0.90 | 0.0 | 全坍缩到 `1706.03762` |
| Qwen2.5-1.5B | 0.10 | 0.90 | 0.0 | 坍缩为主 + 零星(1908.08550) |
| Qwen2.5-3B | 0.10 | 0.90 | 0.0 | **幻觉 ID 更多样**(1812.09466/1606.03475/1704.10718) |
| Qwen2.5-7B | 0.30 | 0.70 | 0.0 | 命中率升；仍大量坍缩到 `1706.03762`，并出现新假 ID(1910.10683/1706.03897) |

### 关键发现（GPU 曲线）
1. **尺寸曲线在 7B 处开始上扬**：0.5→3B exact 恒为 0.10、halluc 恒为 0.90；到 7B exact 升到 0.30、halluc 降到 0.70（额外命中 ResNet 1512.03385、VAE 1312.6114）。说明"更大 ≠ 更准"在小尺寸区间成立，但跨到 7B 时锚点记忆确有改善——只是远未可靠（仍有 7/10 幻觉）。
2. **失败模式随尺寸迁移**：小模型"坍缩到记住的那一个 ID"，中大模型"自信编造更多样、格式合法的假 ID"——7B 除继续坍缩到 `1706.03762` 外，新增 `1910.10683`、`1706.03897` 等假 ID，更难被正则/格式校验识破，**更危险**，进一步坐实"必须存在性核验、不能只靠格式或共识"。
3. **共识 ≠ 真**：跨四尺寸两两比对，**22 处两个模型输出同一错误 ID**（`consensus_but_wrong_pairs=22`，较三尺寸的 13 处继续上升）。即便 7B 命中更多，小模型仍把同一个错误 ID"一致地"复制下来，多模型共识依旧不可信。
4. 7B 已就绪并补入；Kaggle GPU 侧另有 0.5/1.5/3/7B 曲线（值守接管）。

## Kaggle GPU（0.5/1.5/3/7B 对照曲线）— 排队中
kernel `yimenglaoshi/ria-anchor-hallucination-vs-model-size` 已提交，长时间 QUEUED（Kaggle 免费 GPU 配额充足，30h 仅用极少，纯排队拥塞，非限额）。已设 20 分钟值守，跑完自动拉取入库对照。本机曲线已由 **Intel Arc 130T（OpenVINO int8）** 跑通，见上。

## 可复现
```
PYTHONPATH=D:\sylva_tools\python_libs python experiments/anchor-hallucination/local_probe2.py
```
