# docs/13 — 引用完整性审计（citation-integrity，SID R8 真数据节点）

## 目的
用**外部公开接口真数据**核验账号"承重引用"是否真实存在、字段是否对得上——挡住"看着像但其实不存在/张冠李戴"的引用。属 SID **R8 证据溯源**。

## 方法（可复跑）
`python tools/cite_verify.py`：对账号 framework/papers 里**最高频的 arXiv ID 与 DOI**，分别打
- arXiv API `export.arxiv.org/api/query?id_list=`（一次多条，取真实标题/年份）
- CrossRef `api.crossref.org/works/<doi>`（DOI 精确）
- OpenAlex `api.openalex.org/works/doi:<doi>`（兜底）

## 结论（真接口，非论断）
- 语料规模：2739 个去重 arXiv ID、1923 个去重 DOI（全量未逐条跑）。
- 采样 20 条承重 arXiv **全部解析为真实论文**；12 条 DOI 中 10 条解析。
- **头条：承重引用绝大多数是真的**（含 2510.01273 Semenok 室温超导、2409.00532 Eliashberg T_c 界、2604.16347 Lean Atlas、Fowler 10.1103/PhysRevA.86.032324）——"引用是幻觉编造"的假设被数据推翻。

## 发现的缺陷（带 file:line，可核）
1. 🔴 **硬错**：`arXiv:1810.01732` 在 4 个文件被引作"Witten (2018) Symmetry and emergence"，但该 ID 实为 "Low-Power Image Recognition Challenge"。应为 `1812.01625`（待作者复核）。
2. ⚠️ **标题错标**：`2308.02948`（Pardon）ID/作者/年份真，仓库标题写成"The MNOP Conjecture…"，实际"Universally counting curves in Calabi-Yau threefolds"。
3. ⚠️ **自留 DOI 未注册**：被引最多（约 50×）的 `10.5281/zenodo.1678923` 在 CrossRef/OpenAlex 均 404——但 `DOI_NOTES.md`/`DOI_SPLITTING_PLAN.md` 已自记为待注册的 parent/concept DOI，**非编造**，公开前需先解析。

## 自我纠错
本次审计 harness 里的 `hep-th/0301059`、`1208.1792` 是我**测试清单写错的 ID**，仓库并未如此引用，已从缺陷计数剔除——审计工具同样接受 R6 自我否证。

## 档位与边界
`machine_checked + externally_resolved`（真公共接口）；未达 `externally_validated`（无第三方收讫，命题四禁跳级）。仅采样，非全量。判定 *Under Suspicion*，每条可被反驳即改判。
