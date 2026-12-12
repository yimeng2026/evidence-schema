# -*- coding: utf-8 -*-
"""make_figs2.py — 多家族尺寸曲线图（读 local_probe2_results.json，72篇真值集）。"""
import json
import os
from collections import Counter
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

for fp in [r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\simhei.ttf"]:
    if os.path.exists(fp):
        font_manager.fontManager.addfont(fp)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=fp).get_name()
        break
plt.rcParams["axes.unicode_minus"] = False

HERE = os.path.dirname(__file__)
FIG = os.path.join(HERE, "figures")
os.makedirs(FIG, exist_ok=True)
D = json.load(open(os.path.join(HERE, "local_probe2_results.json"), encoding="utf-8"))
R = D["results"]
FAM_COLOR = {"Qwen2.5": "#1565c0", "Phi-3.5": "#6a1b9a",
             "InternLM2": "#2e7d32", "ChatGLM3": "#ef6c00", "Llama-3.2": "#00838f"}
labels = [f"{r['family']}\n{r['size']}" for r in R]
cols = [FAM_COLOR.get(r["family"], "#555555") for r in R]
x = np.arange(len(R))

# ---- 图1：exact / halluc 双面板，按家族着色 ----
fig, axes = plt.subplots(1, 2, figsize=(9.6, 4.2), dpi=150)
axes[0].bar(x, [r["exact_rate"] for r in R], color=cols)
axes[0].set_title("精确命中率 Exact rate"); axes[0].set_ylim(0, 1)
axes[1].bar(x, [r["halluc_rate"] for r in R], color=cols)
axes[1].set_title("幻觉率 Hallucination rate"); axes[1].set_ylim(0, 1)
for ax in axes:
    ax.set_xticks(x); ax.set_xticklabels(labels, fontsize=8)
    ax.grid(axis="y", ls=":", alpha=0.4)
fig.suptitle("图1  锚点幻觉的尺寸依赖（多家族 / 72篇真值 / Intel Arc）\nFig1  Anchor-hallucination vs size across model families (72 verified papers)")
fig.tight_layout(rect=[0, 0, 1, 0.94]); fig.savefig(os.path.join(FIG, "fig1_size_curve.png"), bbox_inches="tight"); plt.close(fig)

# ---- 图2：失败模式（正确/最高频错ID坍缩/其他错/无ID）----
corr, collapse, other, noid = [], [], [], []
for r in R:
    rows = r["rows"]
    c = sum(1 for x_ in rows if x_["exact"])
    wrongs = [x_["got"] for x_ in rows if x_["got"] and not x_["exact"]]
    mode = Counter(wrongs).most_common(1)
    cl = mode[0][1] if mode else 0
    o = len(wrongs) - cl
    n = sum(1 for x_ in rows if not x_["got"])
    corr.append(c); collapse.append(cl); other.append(o); noid.append(n)
fig, ax = plt.subplots(figsize=(9.6, 4.2), dpi=150)
ax.bar(x, corr, 0.6, label="正确 Correct", color="#2e7d32")
ax.bar(x, collapse, 0.6, bottom=corr, label="坍缩到同一错ID Collapse", color="#ef6c00")
ax.bar(x, other, 0.6, bottom=np.array(corr) + np.array(collapse), label="多样假ID Diverse-fake", color="#c62828")
ax.bar(x, noid, 0.6, bottom=np.array(corr) + np.array(collapse) + np.array(other), label="无ID No-ID", color="#9e9e9e")
ax.set_xticks(x); ax.set_xticklabels(labels, fontsize=8)
ax.set_ylabel("题数 Count (of 72)")
ax.set_title("图2  失败模式随尺寸/家族迁移\nFig2  Failure-mode shift across size & family")
ax.legend(fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=4, frameon=False)
fig.tight_layout(); fig.savefig(os.path.join(FIG, "fig2_failure_mode.png"), bbox_inches="tight"); plt.close(fig)

print("FIGS2_DONE", [f"{r['family']} {r['size']} exact={r['exact_rate']}" for r in R])
print("consensus_pairs", D.get("consensus_but_wrong_pairs"))
